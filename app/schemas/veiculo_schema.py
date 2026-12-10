from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

Combustivel = Literal["Gasolina", "Etanol", "DIESEL S10", "DIESEL S500"]


class VeiculoIdentificacao(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    marca: str = Field(min_length=1, max_length=80)
    modelo: str = Field(min_length=1, max_length=100)


class VeiculoCreate(VeiculoIdentificacao):
    placa: str
    km: FiniteFloat
    combustiveis: list[Combustivel] = Field(max_length=4)


class VeiculoResponse(BaseModel):
    id: int
    numero_frota: int
    placa: str
    marca: str
    modelo: str
    km: FiniteFloat
    ativo: bool
    combustiveis: list[Combustivel]


class VeiculoUpdate(VeiculoIdentificacao):
    combustiveis: list[Combustivel] | None = Field(default=None, max_length=4)
