import allure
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
        json_body = model.model_dump(by_alias=True) if model is not None else None

        url = f"{self.base_url}{self.endpoint}"
        with allure.step(f"POST {url}"):
            if json_body is not None:
                allure.attach(str(json_body), "Request body", allure.attachment_type.JSON)
            response = requests.post(url, json=json_body, headers=self.headers)
            allure.attach(response.text, "Response body", allure.attachment_type.JSON)

        self.response_spec(response)
        return response

    def delete(self, item_id: int):
        url = f"{self.base_url}{self.endpoint}/{item_id}"
        with allure.step(f"DELETE {url}"):
            response = requests.delete(url, headers=self.headers)
            allure.attach(response.text, "Response body", allure.attachment_type.JSON)

        self.response_spec(response)
        return response

    def get(self, item_id=None):
        url = f"{self.base_url}{self.endpoint}"
        if item_id is not None:
            url = f"{url}/{item_id}"

        with allure.step(f"GET {url}"):
            response = requests.get(url, headers=self.headers)
            allure.attach(response.text, "Response body", allure.attachment_type.JSON)

        self.response_spec(response)
        return response
