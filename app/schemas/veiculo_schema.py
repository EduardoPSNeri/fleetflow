from pydantic import BaseModel, FiniteFloat


class VeiculoCreate(BaseModel):
    placa: str
    marca: str
    modelo: str
    km: FiniteFloat
    combustiveis: list[str]
    
    
class VeiculoResponse(BaseModel):
    id: int
    numero_frota: int
    placa: str
    marca: str
    modelo: str
    km: FiniteFloat
    ativo: bool
    
    
    
    
    