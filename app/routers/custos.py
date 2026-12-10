from contextlib import closing
from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException
from sqlite3 import Row

from app.database.database import conectar

router = APIRouter(tags=["Custos"])


@router.get("/custos/")
def costs(
    inicio: date | None = None,
    fim: date | None = None,
    placa: str | None = None,
    categoria: Literal["Combustível", "Manutenção", "Troca de óleo"] | None = None,
):
    if inicio and fim and inicio > fim:
        raise HTTPException(422, "A data inicial deve ser anterior ou igual à final.")
    filters = tuple(value.isoformat() if isinstance(value, date) else value
                    for value in (inicio, fim, placa, categoria))
    with closing(conectar()) as db:
        db.row_factory = Row
        return [dict(row) for row in db.execute("""
            WITH custos AS (
                SELECT veiculo_id, data, 'Combustível' AS categoria, valor_total AS valor FROM abastecimentos
                UNION ALL SELECT veiculo_id, data, 'Manutenção', valor FROM manutencoes
                UNION ALL SELECT veiculo_id, data, 'Troca de óleo', valor FROM trocas_oleo
            ), filtros AS (
                SELECT ? AS inicio, ? AS fim, ? AS placa, ? AS categoria
            )
            SELECT v.placa, c.data, c.categoria, c.valor
            FROM custos c
            JOIN veiculos v ON c.veiculo_id = v.id
            CROSS JOIN filtros f
            WHERE (f.inicio IS NULL OR c.data >= f.inicio)
              AND (f.fim IS NULL OR c.data <= f.fim)
              AND (f.placa IS NULL OR v.placa = f.placa)
              AND (f.categoria IS NULL OR c.categoria = f.categoria)
            ORDER BY c.data DESC, v.placa, c.categoria, c.valor
        """, filters)]
