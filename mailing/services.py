from django.core.mail import send_mail

from mailing.models import Mailing, MailingAttempt


class MailingSendError(Exception):
    pass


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
        error = ""
        try:
            sent = send_mail(
                subject=message.subject,
                message=message.body,
                from_email=None,
                recipient_list=[recipient_email],
                using="default",
            )
        except Exception as exc:
            error = str(exc) or type(exc).__name__
        else:
            if not sent:
                error = "Почтовый бэкенд не подтвердил отправку письма."

        if error:
            status = MailingAttempt.Status.FAILURE
        else:
            status = MailingAttempt.Status.SUCCESS
            sent_count += 1
        MailingAttempt.objects.create(
            mailing=mailing,
            recipient_email=recipient_email,
            status=status,
            error_message=error,
        )

    return sent_count, len(recipients) - sent_count
