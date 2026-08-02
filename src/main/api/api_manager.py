from src.main.api.steps.user_steps import UserSteps
from src.main.api.steps.admin_steps import AdminSteps


class ApiManager:
    def __init__(self):
        self.user_steps = UserSteps()
        self.admin_steps = AdminSteps()