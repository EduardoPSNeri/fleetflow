from typing import Optional
from pydantic import BaseModel, FiniteFloat


class ManutencaoCreate(BaseModel):
    placa: str
    tipo: str
    descricao: str
    data: str
    km: FiniteFloat
    valor: FiniteFloat
    proximo_km: Optional[FiniteFloat] = None


class ManutencaoResponse(BaseModel):
    id: int
    veiculo_id: int
    tipo: str
    descricao: str
    data: str
    km: FiniteFloat
    valor: FiniteFloat
    proximo_km: Optional[FiniteFloat] = None
    
    
    