from fastapi import APIRouter, HTTPException

from app.schemas.manutencao_schema import ManutencaoCreate, ManutencaoResponse
from app.services.manutencao_service import (
    cadastrar_manutencao,
    historico_manutencoes_veiculo,
    listar_alertas_manutencao,
    listar_manutencoes,
)

router = APIRouter(
    prefix="/manutencoes",
    tags=["Manutenções"]
)


@router.get(
    "/",
    response_model=list[ManutencaoResponse]
)
def listar():
    return listar_manutencoes()

@router.get("/alertas")
def alertas():
    return listar_alertas_manutencao()

@router.get(
    "/{placa}/historico",
    response_model=list[ManutencaoResponse]
)
def historico(placa: str):
    resultado = historico_manutencoes_veiculo(
        placa.upper()
    )

    if resultado == "Veículo não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    return resultado 
    
@router.post("/", status_code=201)
def cadastrar(manutencao: ManutencaoCreate):
    resultado = cadastrar_manutencao(
        manutencao.placa.upper(),
        manutencao.tipo,
        manutencao.descricao,
        manutencao.data.isoformat(),
        manutencao.km,
        manutencao.valor,
        manutencao.proximo_km
    )

    if resultado == "Veículo não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    if resultado in [
        "Tipo de manutenção inválido",
        "Valor de manutenção inválido",
        "KM da manutenção inválido",
        "Próximo KM inválido"
    ]:
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado}

    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    