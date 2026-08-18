from pydantic import ConfigDict, Field
from src.main.api.models.base_model import BaseModel


class CreditResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    credit_id: int = Field(alias="creditId")
    amount: int
    balance: int
