"""Gestão inicial de contas e leitura da trilha de auditoria."""
import sqlite3
from contextlib import closing
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from app.auth import AuthenticatedUser, create_user
from app.database.database import conectar, transacao


def require_admin(user: AuthenticatedUser):
    if user["perfil"] != "administrador":
        raise HTTPException(403, "Esta operação exige o perfil de administrador.")


router = APIRouter(prefix="/administracao", tags=["Administração"],
                   dependencies=[Depends(require_admin)])


class ContaCreate(BaseModel):
    login: str = Field(min_length=1, max_length=100)
    senha: str = Field(min_length=6, max_length=128)
    perfil: Literal["administrador", "gestor", "operador", "motorista", "visualizador"]


@router.get("/usuarios")
def users(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    with closing(conectar()) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(
            "SELECT id, login, perfil, ativo FROM usuarios ORDER BY id LIMIT ? OFFSET ?", (limit, offset),
        )]


@router.post("/usuarios", status_code=201)
def add_user(data: ContaCreate):
    try:
        create_user(data.login, data.senha, data.perfil)
    except sqlite3.IntegrityError as error:
        raise HTTPException(409, "Já existe uma conta com esse login.") from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    return {"message": "Conta criada."}


@router.get("/auditoria")
def audit_log(limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0)):
    with closing(conectar()) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute("""
            SELECT a.id, u.login, a.metodo, a.rota, a.status, a.instante
            FROM auditoria a JOIN usuarios u ON u.id = a.usuario_id
            ORDER BY a.id DESC LIMIT ? OFFSET ?
        """, (limit, offset))]


class ContaStatus(BaseModel):
    ativo: bool


@router.patch("/usuarios/{usuario_id}/status", status_code=204)
def alterar_status(usuario_id: int, data: ContaStatus, request: Request):
    if usuario_id == request.state.user_id and not data.ativo:
        raise HTTPException(409, "Sua própria conta não pode ser inativada.")
    with transacao() as db:
        ator = db.execute(
            "SELECT 1 FROM usuarios WHERE id = ? AND ativo = 1 AND perfil = 'administrador'",
            (request.state.user_id,),
        ).fetchone()
        if not ator:
            raise HTTPException(403, "Esta operação exige uma conta administrativa ativa.")
        resultado = db.execute("UPDATE usuarios SET ativo = ? WHERE id = ?", (data.ativo, usuario_id))
        if resultado.rowcount == 0:
            raise HTTPException(404, "Conta não encontrada.")
        if not data.ativo:
            db.execute("DELETE FROM sessoes WHERE usuario_id = ?", (usuario_id,))
