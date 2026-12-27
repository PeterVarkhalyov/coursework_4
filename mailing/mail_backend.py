from collections.abc import Buffer
from contextvars import ContextVar
from smtplib import SMTP, SMTP_SSL

from django.core.mail.backends.smtp import EmailBackend

smtp_response: ContextVar[str | None] = ContextVar("smtp_response", default=None)


def format_smtp_response(code: int, response: bytes | str) -> str:
    text = response.decode("utf-8", errors="replace") if isinstance(response, bytes) else response
    return f"{code} {text}"


class ResponseRecordingSMTP(SMTP):
    def data(self, msg: Buffer | str) -> tuple[int, bytes]:
        code, reply = super().data(msg)
        smtp_response.set(format_smtp_response(code, reply))
        return code, reply


class ResponseRecordingSMTPSSL(ResponseRecordingSMTP, SMTP_SSL):
    pass


class ResponseRecordingSMTPBackend(EmailBackend):
    @property
    def connection_class(self) -> type[SMTP]:
        return ResponseRecordingSMTPSSL if self.use_ssl else ResponseRecordingSMTP
