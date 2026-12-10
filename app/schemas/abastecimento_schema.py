from datetime import date

from pydantic import BaseModel, FiniteFloat


class AbastecimentoCreate(BaseModel):
    placa: str
    data: date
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
    media_consumo: FiniteFloat | None
    custo_por_km: FiniteFloat | None
    
    
    