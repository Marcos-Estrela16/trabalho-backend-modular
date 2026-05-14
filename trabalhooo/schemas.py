from pydantic import BaseModel
from typing import Optional

# Entrada: criação de uma remessa
class RemessaCreate(BaseModel):
    titulo: str
    descricao: Optional[str] = None

# Saída: Remessa lida do banco
class RemessaResponse(BaseModel):
    id: int
    titulo: str
    descricao: Optional[str]
    concluida: bool

    class Config:
        from_attributes = True # lê do ORM