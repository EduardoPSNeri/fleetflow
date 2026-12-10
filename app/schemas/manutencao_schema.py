from datetime import date

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class ManutencaoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    placa: str
    tipo: str
    descricao: str = Field(min_length=1, max_length=500)
    data: date
    km: FiniteFloat = Field(ge=0)
    valor: FiniteFloat
    proximo_km: FiniteFloat | None = None


class ManutencaoResponse(BaseModel):
    id: int
    veiculo_id: int
    tipo: str
    descricao: str
    data: str
    km: FiniteFloat
    valor: FiniteFloat
    proximo_km: FiniteFloat | None = None
    
    
    