from contextlib import closing
from datetime import date
from sqlite3 import Row
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.database.database import conectar, transacao

router = APIRouter(tags=["Documentação e inspeção"])
Item = Literal["Regular", "Irregular"]


class Documento(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    placa: str = Field(min_length=1, max_length=16)
    tipo: Literal["Licenciamento", "Seguro", "Outro"]
    referencia: str = Field(min_length=1, max_length=150)
    vencimento: date


class Checklist(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    placa: str = Field(min_length=1, max_length=16)
    data: date
    etapa: Literal["Antes da viagem", "Depois da viagem"]
    pneus: Item
    freios: Item
    iluminacao: Item
    oleo: Item
    equipamentos: Item
    observacoes: str = Field(default="", max_length=1000)


def init_inspections():
    with closing(conectar()) as db, db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS documentos (
                id INTEGER PRIMARY KEY, veiculo_id INTEGER NOT NULL REFERENCES veiculos(id),
                tipo TEXT NOT NULL, referencia TEXT NOT NULL, vencimento TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_documentos_vencimento ON documentos(vencimento);
            CREATE TABLE IF NOT EXISTS checklists (
                id INTEGER PRIMARY KEY, veiculo_id INTEGER NOT NULL REFERENCES veiculos(id),
                data TEXT NOT NULL, etapa TEXT NOT NULL, pneus TEXT NOT NULL, freios TEXT NOT NULL,
                iluminacao TEXT NOT NULL, oleo TEXT NOT NULL, equipamentos TEXT NOT NULL,
                observacoes TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_documentos_veiculo ON documentos(veiculo_id, vencimento);
            CREATE INDEX IF NOT EXISTS idx_checklists_veiculo ON checklists(veiculo_id, id);
        """)


def vehicle_id(db, plate):
    row = db.execute("SELECT id FROM veiculos WHERE placa = ?", (plate.strip().upper(),)).fetchone()
    if not row:
        raise HTTPException(404, "Veículo não encontrado.")
    return row[0]


@router.get("/documentos/")
def documents(veiculo_id: int | None = None):
    with closing(conectar()) as db:
        return list_documents(db, veiculo_id)



def list_documents(db, veiculo_id=None):
    db.row_factory = Row
    where = "WHERE veiculo_id = ?" if veiculo_id is not None else ""
    params = (veiculo_id,) if veiculo_id is not None else ()
    return [dict(row) for row in db.execute(f"""
        SELECT id, veiculo_id, tipo, referencia, vencimento,
        CASE WHEN vencimento < date('now') THEN 'Vencido'
             WHEN vencimento <= date('now', '+30 days') THEN 'Próximo'
             ELSE 'Vigente' END AS situacao
        FROM documentos {where} ORDER BY vencimento, id
    """, params)]


@router.post("/documentos/", status_code=201)
def create_document(data: Documento):
    with transacao() as db:
        db.execute("INSERT INTO documentos(veiculo_id, tipo, referencia, vencimento) VALUES (?, ?, ?, ?)",
                   (vehicle_id(db, data.placa), data.tipo, data.referencia.strip(), data.vencimento.isoformat()))
    return {"message": "Documento cadastrado."}


@router.get("/checklists/")
def checklists(veiculo_id: int | None = None):
    with closing(conectar()) as db:
        db.row_factory = Row
        query = "SELECT * FROM checklists"
        params = ()
        if veiculo_id is not None:
            query += " WHERE veiculo_id = ?"
            params = (veiculo_id,)
        return [dict(row) for row in db.execute(query + " ORDER BY id DESC", params)]


@router.post("/checklists/", status_code=201)
def create_checklist(data: Checklist):
    with transacao() as db:
        db.execute("""
            INSERT INTO checklists(veiculo_id, data, etapa, pneus, freios, iluminacao, oleo,
                                   equipamentos, observacoes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (vehicle_id(db, data.placa), data.data.isoformat(), data.etapa, data.pneus, data.freios,
              data.iluminacao, data.oleo, data.equipamentos, data.observacoes.strip()))
    return {"message": "Checklist cadastrado."}
