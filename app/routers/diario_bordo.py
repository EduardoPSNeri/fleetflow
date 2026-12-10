from datetime import time

from fastapi import APIRouter, HTTPException

from app.schemas.diario_bordo_schema import (
    ChegadaCreate,
    DiarioBordoResponse,
    SaidaCreate,
)
from app.services.diario_bordo_service import (
    listar_diarios,
    registrar_chegada,
    registrar_saida,
)

router = APIRouter(
    prefix="/diario-bordo",
    tags=["Diário de Bordo"]
)


def formatar_horario(horario: time) -> str:
    precisao = "auto" if horario.second or horario.microsecond else "minutes"
    return horario.isoformat(timespec=precisao)


@router.get("/", response_model=list[DiarioBordoResponse])
def listar(veiculo_id: int | None = None, motorista_id: int | None = None):
    return listar_diarios(veiculo_id, motorista_id)


@router.post("/saida", status_code=201)
def saida(dados: SaidaCreate):
    resultado = registrar_saida(
        dados.placa.upper(),
        dados.cpf,
        dados.data.isoformat(),
        formatar_horario(dados.hora_saida),
        dados.km_saida
    )

    if resultado in [
        "Veículo não encontrado",
        "Motorista não encontrado"
    ]:
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    if resultado in [
        "Veículo já possui uma saída em aberto",
        "Motorista já possui uma saída em aberto",
        "KM de saída inválido",
        "Veículo e motorista devem estar ativos"
    ]:
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado}


@router.patch("/chegada")
def chegada(dados: ChegadaCreate):
    resultado = registrar_chegada(
        dados.placa.upper(),
        formatar_horario(dados.hora_chegada),
        dados.km_chegada
    )

    if resultado == "Veículo não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    if resultado in [
        "Nenhuma saída em aberto para este veículo",
        "KM de chegada inválido"
    ]:
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado} 
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    