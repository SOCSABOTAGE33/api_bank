from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.http_requester import HttpRequester
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.models.base_model import BaseModel
from typing import Optional


class ValidateCrudRequester(HttpRequester):
    def __init__(self, request_spec, endpoint: Endpoint, response_spec):
        super().__init__(request_spec, endpoint, response_spec)
        self.crud_requester = CrudRequester(
            request_spec=request_spec,
            endpoint=endpoint,
            response_spec=response_spec
        )

    def post(self, model: Optional[BaseModel] = None) -> Optional[BaseModel]:
        response = self.crud_requester.post(model)
        self.response_spec(response)
        return self._parse(response)

    def delete(self, user_id: int):
        response = self.crud_requester.delete(user_id)
        self.response_spec(response)
        return self._parse(response)

    def _parse(self, response):
        if self.endpoint.value.response_model is None:
            try:
                return response.json()
            except ValueError:
                return None
        return self.endpoint.value.response_model.model_validate(response.json())

    def get(self, item_id=None) -> Optional[BaseModel | list | dict]:
        response = self.crud_requester.get(item_id)
        self.response_spec(response)
        return self._parse(response)

