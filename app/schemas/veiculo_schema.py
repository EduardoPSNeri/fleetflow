from pydantic import BaseModel, Field, ConfigDict, FiniteFloat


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






class VeiculoUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    marca: str = Field(min_length=1, max_length=80)
    modelo: str = Field(min_length=1, max_length=100)
