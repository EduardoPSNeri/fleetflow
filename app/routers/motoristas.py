from fastapi import APIRouter, HTTPException

from app.repositories.motorista_repository import atualizar_identificacao_banco
from app.schemas.motorista_schema import (
    MotoristaCreate,
    MotoristaResponse,
    MotoristaUpdate,
)
from app.services.motorista_service import (
    ativar_motorista,
    buscar_motorista,
    cadastro_motorista,
    inativar_motorista,
    listar_motoristas,
)

router = APIRouter(
    prefix="/motoristas",
    tags=["Motoristas"]
)

@router.get("/", response_model=list[MotoristaResponse])
def listar():
    return listar_motoristas()


@router.post("/", status_code=201)
def cadastrar(motorista: MotoristaCreate):
    resultado = cadastro_motorista(
        motorista.nome,
        motorista.cpf,
        motorista.cnh,
        motorista.categoria_cnh
    )

    if resultado == "CPF já cadastrado":
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado}


@router.get("/{cpf}", response_model=MotoristaResponse)
def buscar(cpf: str):
    resultado = buscar_motorista(cpf)

    if resultado == "Motorista não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    return resultado


@router.patch("/{cpf}/cadastro")
def editar_cadastro(cpf: str, dados: MotoristaUpdate):
    if not atualizar_identificacao_banco(cpf.upper(), dados.nome, dados.cnh, dados.categoria_cnh):
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    return {"message": "Cadastro atualizado."}


@router.patch("/{cpf}/inativar")
def inativar(cpf: str):
    resultado = inativar_motorista(cpf)

    if resultado == "Motorista não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    if resultado == "Motorista já está inativo.":
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado}


@router.patch("/{cpf}/ativar")
def ativar(cpf: str):
    resultado = ativar_motorista(cpf)

    if resultado == "Motorista não encontrado":
        raise HTTPException(
            status_code=404,
            detail=resultado
        )

    if resultado == "Motorista já está ativo.":
        raise HTTPException(
            status_code=400,
            detail=resultado
        )

    return {"message": resultado}
    
    
    
    
    
    
    
    