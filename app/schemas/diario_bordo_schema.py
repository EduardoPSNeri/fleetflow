from datetime import date, time

from pydantic import BaseModel, FiniteFloat


class SaidaCreate(BaseModel):
    placa: str
    cpf: str
    data: date
    hora_saida: time
    km_saida: FiniteFloat


class ChegadaCreate(BaseModel):
    placa: str
    hora_chegada: time
    km_chegada: FiniteFloat
    
    
class DiarioBordoResponse(BaseModel):
    id: int
    veiculo_id: int
    motorista_id: int
    data: str
    hora_saida: str
    km_saida: FiniteFloat
    hora_chegada: str | None
    km_chegada: FiniteFloat | None
    
    