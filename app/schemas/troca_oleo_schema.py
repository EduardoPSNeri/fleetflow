from pydantic import BaseModel, FiniteFloat


class TrocaOleoCreate(BaseModel):
    placa: str
    data: str
    km: FiniteFloat
    tipo_oleo: str
    proxima_troca_km: FiniteFloat
    valor: FiniteFloat


class TrocaOleoResponse(BaseModel):
    id: int
    veiculo_id: int
    data: str
    km: FiniteFloat
    tipo_oleo: str
    proxima_troca_km: FiniteFloat
    valor: FiniteFloat
    
    
    
    
    