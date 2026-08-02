import requests
from src.main.api.configs.config import Config


class CrudRequester:
    def __init__(self, request_spec: dict, endpoint, response_spec):
        self.headers = request_spec
        self.base_url = Config.fetch("BackendUrl", "http://localhost:4111/api")

        if hasattr(endpoint, "value") and hasattr(endpoint.value, "url"):
            self.endpoint = endpoint.value.url
        elif hasattr(endpoint, "url"):
            self.endpoint = endpoint.url
        elif hasattr(endpoint, "value"):
            self.endpoint = endpoint.value
        else:
            self.endpoint = endpoint

        self.response_spec = response_spec

    def post(self, model=None):
        # Если модель передана — дампаем её, если None — отправляем None в json
        json_body = model.model_dump() if model is not None else None

        url = f"{self.base_url}{self.endpoint}"
        response = requests.post(url, json=json_body, headers=self.headers)
        self.response_spec(response)
        return response

    def delete(self, item_id: int):
        url = f"{self.base_url}{self.endpoint}/{item_id}"
        response = requests.delete(url, headers=self.headers)
        self.response_spec(response)
        return response