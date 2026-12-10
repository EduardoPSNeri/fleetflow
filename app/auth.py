"""Sessões revogáveis armazenadas no banco, com tokens opacos."""
import hashlib
import hmac
import logging
import secrets
import sqlite3
import time
from contextlib import closing
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.database.database import conectar, transacao

router = APIRouter(prefix="/auth", tags=["Autenticação"])
bearer = HTTPBearer(auto_error=False)
ROLES = ("administrador", "gestor", "operador", "motorista", "visualizador")
DURATION = 8 * 3600


def init_auth():
    with closing(conectar()) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY, login TEXT UNIQUE NOT NULL,
                senha TEXT NOT NULL, perfil TEXT NOT NULL,
                ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))
            );
            CREATE TABLE IF NOT EXISTS sessoes (
                token TEXT PRIMARY KEY, usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
                expira INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_sessoes_usuario ON sessoes(usuario_id);
            CREATE INDEX IF NOT EXISTS idx_sessoes_expira ON sessoes(expira);
            CREATE TABLE IF NOT EXISTS tentativas_login (
                origem TEXT NOT NULL, instante INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_tentativas_origem ON tentativas_login(origem, instante);
            CREATE TABLE IF NOT EXISTS auditoria (
                id INTEGER PRIMARY KEY, usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
                metodo TEXT NOT NULL, rota TEXT NOT NULL, status INTEGER NOT NULL,
                instante INTEGER NOT NULL
            );
        """)
    with transacao() as db:
        if "ativo" not in {coluna[1] for coluna in db.execute("PRAGMA table_info(usuarios)")}:
            db.execute("ALTER TABLE usuarios ADD COLUMN ativo INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0, 1))")


def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**15,
                            r=8, p=1, maxmem=64 * 1024**2)
    return f"{salt}:{digest.hex()}"


def create_user(login, password, role):
    if role not in ROLES or not 6 <= len(password) <= 128 or not 1 <= len(login.strip()) <= 100:
        raise ValueError("Informe um login, um perfil válido e uma senha de 6 a 128 caracteres.")
    with closing(conectar()) as db, db:
        db.execute("INSERT INTO usuarios(login, senha, perfil) VALUES (?, ?, ?)",
                   (login.strip().casefold(), password_hash(password), role))


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Credentials(BaseModel):
    login: str = Field(min_length=1, max_length=100)
    senha: str = Field(min_length=1, max_length=128)


@router.post("/login")
def login(data: Credentials, request: Request):
    now = int(time.time())
    origin = request.client.host if request.client else "local"
    with closing(conectar()) as db, db:
        db.execute("DELETE FROM tentativas_login WHERE instante <= ?", (now - 300,))
        count = db.execute("SELECT COUNT(*) FROM tentativas_login WHERE origem = ?", (origin,)).fetchone()[0]
        if count >= 10:
            raise HTTPException(429, "Muitas tentativas. Tente novamente em alguns minutos.")
        db.execute("INSERT INTO tentativas_login VALUES (?, ?)", (origin, now))
        user = db.execute("SELECT id, senha, perfil, login FROM usuarios WHERE login = ? AND ativo = 1",
                          (data.login.strip().casefold(),)).fetchone()

    stored = user[1] if user else "0" * 32 + ":" + "0" * 64
    valid = hmac.compare_digest(password_hash(data.senha, stored.split(":")[0]), stored)
    if not user or not valid:
        raise HTTPException(401, "Usuário ou senha inválidos.")

    token = secrets.token_urlsafe(32)
    with transacao() as db:
        if not db.execute("SELECT 1 FROM usuarios WHERE id = ? AND ativo = 1", (user[0],)).fetchone():
            raise HTTPException(401, "Usuário ou senha inválidos.")
        db.execute("DELETE FROM sessoes WHERE expira <= ?", (now,))
        db.execute("INSERT INTO sessoes VALUES (?, ?, ?)", (token_hash(token), user[0], now + DURATION))
    return {"token": token, "perfil": user[2], "login": user[3]}


def current_user(request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if credentials:
        with closing(conectar()) as db:
            user = db.execute("""
                SELECT u.id, u.login, u.perfil FROM sessoes s JOIN usuarios u ON u.id = s.usuario_id
                WHERE s.token = ? AND s.expira > ? AND u.ativo = 1
            """, (token_hash(credentials.credentials), int(time.time()))).fetchone()
        if user:
            request.state.user_id = user[0]
            return {"login": user[1], "perfil": user[2]}
    raise HTTPException(401, "Entre para continuar.", headers={"WWW-Authenticate": "Bearer"})


AuthenticatedUser = Annotated[dict[str, str], Depends(current_user)]


def authorize(request: Request, user: AuthenticatedUser):
    role = user["perfil"]
    router_path = request.scope["route"].path
    read = request.method in {"GET", "HEAD"}
    # Os cadastros de motoristas retornam CPF e CNH.
    if role in {"administrador", "gestor"}:
        return
    if role == "operador" and not router_path.endswith(("/ativar", "/inativar")):
        return
    if role == "visualizador" and read and not router_path.startswith("/motoristas"):
        return
    raise HTTPException(403, "Seu perfil não possui acesso a esta operação.")


@router.get("/me")
def me(user: AuthenticatedUser):
    return user


@router.delete("/session", status_code=204, dependencies=[Depends(current_user)])
def logout(credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]):
    with closing(conectar()) as db, db:
        db.execute("DELETE FROM sessoes WHERE token = ?", (token_hash(credentials.credentials),))


def record_audit(user_id, method, route, status):
    try:
        with closing(conectar()) as db, db:
            db.execute("INSERT INTO auditoria(usuario_id, metodo, rota, status, instante) VALUES (?, ?, ?, ?, ?)",
                       (user_id, method, route, status, int(time.time())))
    except sqlite3.Error:
        logging.getLogger(__name__).exception("Falha ao gravar auditoria")
