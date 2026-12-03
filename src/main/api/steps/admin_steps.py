import allure

from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.configs.config import Config

class AdminSteps(BaseSteps):
    @allure.step("Admin создаёт пользователя")
    def create_user(self, create_user_request: CreateUserRequest) -> CreateUserResponse:
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=Config.fetch("AdminUsername"), password=Config.fetch("AdminPassword")),
            Endpoint.ADMIN_CREATE_USER,
            ResponseSpecs.request_ok()
        ).post(create_user_request)

        self.created_obj.append(response)
        return response

    @allure.step("Admin удаляет пользователя id={user_id}")
    def delete_user(self, user_id: int):
        return CrudRequester(
            RequestSpecs.auth_headers(username=Config.fetch("AdminUsername"), password=Config.fetch("AdminPassword")),
            Endpoint.ADMIN_DELETE_USER,
            ResponseSpecs.request_ok()
        ).delete(user_id)

    @allure.step("Admin пытается создать невалидного пользователя")
    def create_invalid_user(self, create_user_request: CreateUserRequest):
        return CrudRequester(
            RequestSpecs.auth_headers(username=Config.fetch("AdminUsername"), password=Config.fetch("AdminPassword")),
            Endpoint.ADMIN_CREATE_USER,
            ResponseSpecs.request_bad()
        ).post(create_user_request)

    @allure.step("Логин пользователя")
    def login_user(self, login_user_request: LoginUserRequest, expected_status=None):
        headers = RequestSpecs.unauth_headers()

        if expected_status is None:
            return ValidateCrudRequester(
                headers, Endpoint.LOGIN_USER, ResponseSpecs.request_ok()
            ).post(login_user_request)

        return CrudRequester(headers, Endpoint.LOGIN_USER, expected_status).post(login_user_request)

    @allure.step("Admin получает список всех пользователей")
    def get_all_users(self):
        response = ValidateCrudRequester(
            request_spec=RequestSpecs.auth_headers(username=Config.fetch("AdminUsername"), password=Config.fetch("AdminPassword")),
            endpoint=Endpoint.ADMIN_GET_USERS,
            response_spec=ResponseSpecs.request_ok()
        ).get()
        return response
