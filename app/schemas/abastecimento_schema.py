from pydantic import BaseModel, FiniteFloat
from typing import Optional


class AbastecimentoCreate(BaseModel):
    placa: str
    data: str
    km: FiniteFloat
    combustivel: str
    valor_litro: FiniteFloat
    quantidade_litro: FiniteFloat


class AbastecimentoResponse(BaseModel):
    id: int
    veiculo_id: int
    data: str
    km: FiniteFloat
    combustivel: str
    valor_litro: FiniteFloat
    quantidade_litro: FiniteFloat
    valor_total: FiniteFloat
    media_consumo: Optional[FiniteFloat]
    custo_por_km: Optional[FiniteFloat]
    
    
    