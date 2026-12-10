from typing import Optional
from pydantic import BaseModel, FiniteFloat


class SaidaCreate(BaseModel):
    placa: str
    cpf: str
    data: str
    hora_saida: str
    km_saida: FiniteFloat


class ChegadaCreate(BaseModel):
    placa: str
    hora_chegada: str
    km_chegada: FiniteFloat
    
    
class DiarioBordoResponse(BaseModel):
    id: int
    veiculo_id: int
    motorista_id: int
    data: str
    hora_saida: str
    km_saida: FiniteFloat
    hora_chegada: Optional[str]
    km_chegada: Optional[FiniteFloat]
    
    