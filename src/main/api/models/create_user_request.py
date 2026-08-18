from typing import Annotated
from pydantic import BaseModel
from src.main.api.generators.creation_rule import CreationRule

class CreateUserRequest(BaseModel):
    username: Annotated[str, CreationRule(regex=r'^[A-Za-z0-9]{3,15}$')]
    password: Annotated[str, CreationRule(regex=r'^[A-Z]{2}[a-z]{2}[0-9]{2}[!@#\$%]{3}$')]
    role: Annotated[str, CreationRule(regex=r'^(ROLE_USER|ROLE_CREDIT_SECRET)$')]