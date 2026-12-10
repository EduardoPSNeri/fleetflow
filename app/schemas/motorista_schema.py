from pydantic import BaseModel, ConfigDict, Field


class MotoristaCreate(BaseModel):
    nome: str
    cpf: str
    cnh: str
    categoria_cnh: str


class MotoristaResponse(BaseModel):
    id: int
    nome: str
    cpf: str
    cnh: str
    categoria_cnh: str
    ativo: bool




class MotoristaUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(min_length=1, max_length=150)
    cnh: str = Field(min_length=1, max_length=32)
    categoria_cnh: str = Field(min_length=1, max_length=4)
