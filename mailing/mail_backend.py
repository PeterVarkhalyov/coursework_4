from collections.abc import Buffer
from contextvars import ContextVar
from smtplib import SMTP, SMTP_SSL

from django.core.mail import EmailMessage
from django.core.mail.backends.console import EmailBackend as ConsoleEmailBackend
from django.core.mail.backends.smtp import EmailBackend as SMTPEmailBackend

smtp_response: ContextVar[str | None] = ContextVar("smtp_response", default=None)


class PlainTextConsoleEmailBackend(ConsoleEmailBackend):
    def write_message(self, message: EmailMessage) -> None:
        self.stream.write(f"Subject: {message.subject}\n")
        self.stream.write(f"From: {message.from_email or ''}\n")
        self.stream.write(f"To: {', '.join(message.to)}\n")
        if message.cc:
            self.stream.write(f"Cc: {', '.join(message.cc)}\n")
        self.stream.write(f"\n{message.body}\n")
        self.stream.write("-" * 79 + "\n")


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


class ResponseRecordingSMTPBackend(SMTPEmailBackend):
    @property
    def connection_class(self) -> type[SMTP]:
        return ResponseRecordingSMTPSSL if self.use_ssl else ResponseRecordingSMTP
