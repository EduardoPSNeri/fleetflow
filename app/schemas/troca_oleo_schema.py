from datetime import date

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class TrocaOleoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    placa: str
    data: date
    km: FiniteFloat = Field(ge=0)
    tipo_oleo: str = Field(min_length=1, max_length=80)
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
    
    
    
    
    