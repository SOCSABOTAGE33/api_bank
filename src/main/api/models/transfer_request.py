from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field
from src.main.api.generators.creation_rule import CreationRule

class TransferRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_account_id: Annotated[int, Field(alias="fromAccountId")]
    to_account_id: Annotated[int, Field(alias="toAccountId")]
    amount: Annotated[int, CreationRule(regex=r'^([5-9][0-9]{2}|[1-9][0-9]{3})$')]
