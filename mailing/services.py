from smtplib import SMTPRecipientsRefused, SMTPResponseException

from django.core.mail import send_mail

from mailing.mail_backend import format_smtp_response, smtp_response
from mailing.models import Mailing, MailingAttempt, Message


class MailingSendError(Exception):
    pass


def _send_to_recipient(message: Message, recipient_email: str) -> tuple[bool, str]:
    token = smtp_response.set(None)
    try:
        sent = send_mail(
            subject=message.subject,
            message=message.body,
            from_email=None,
            recipient_list=[recipient_email],
            using="default",
        )
        if sent:
            return True, smtp_response.get() or "Почтовый бэкенд подтвердил обработку письма."
        return False, smtp_response.get() or "Почтовый бэкенд не подтвердил отправку письма."
    except SMTPRecipientsRefused as exc:
        if exc.recipients:
            return False, format_smtp_response(*next(iter(exc.recipients.values())))
        return False, str(exc)
    except SMTPResponseException as exc:
        return False, format_smtp_response(exc.smtp_code, exc.smtp_error)
    except Exception as exc:
        return False, str(exc) or type(exc).__name__
    finally:
        smtp_response.reset(token)


def send_mailing(mailing: Mailing) -> tuple[int, int]:
    mailing.update_status()
    if not mailing.is_running:
        raise MailingSendError("Запуск рассылки доступен только в период между началом и окончанием отправки.")

    recipients = list(mailing.recipients.values_list("email", flat=True))
    if not recipients:
        raise MailingSendError("Добавьте получателей перед запуском рассылки.")

    message = mailing.message
    sent_count = 0
    for recipient_email in recipients:
        sent, response = _send_to_recipient(message, recipient_email)
        if sent:
            sent_count += 1
        MailingAttempt.objects.create(
            mailing=mailing,
            recipient_email=recipient_email,
            status=MailingAttempt.Status.SUCCESS if sent else MailingAttempt.Status.FAILURE,
            server_response=response.replace("\x00", "\\x00"),
        )

    return sent_count, len(recipients) - sent_count
