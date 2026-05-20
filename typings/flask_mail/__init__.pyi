from flask import Flask

class Mail:
    def __init__(self, app: Flask | None = None) -> None: ...
    def init_app(self, app: Flask) -> None: ...
    def send(self, message: object) -> None: ...

class Message:
    subject: str
    recipients: list[str]
    sender: str | None
    reply_to: str | None
    html: str | None
    body: str

    def __init__(
        self,
        subject: str = '',
        *,
        recipients: list[str] | None = None,
        sender: str | None = None,
        reply_to: str | None = None,
        html: str | None = None,
        body: str = '',
    ) -> None: ...
