from collections.abc import Callable
from typing import Any, TypeVar

from flask import Flask

T = TypeVar('T')

current_user: Any


class UserMixin:
    is_authenticated: bool
    is_anonymous: bool

    def get_id(self) -> str: ...


class LoginManager:
    login_view: str | None
    login_message: str
    login_message_category: str

    def init_app(self, app: Flask, add_context_processor: bool = True) -> None: ...
    def user_loader(
        self, callback: Callable[[str], T | None]
    ) -> Callable[[str], T | None]: ...

def login_required(func: T) -> T: ...
def login_user(user: Any, remember: bool = False) -> bool: ...
def logout_user() -> None: ...
