from datetime import datetime

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Recipient(models.Model):
    email = models.EmailField("Email", unique=True)
    full_name = models.CharField("Ф. И. О.", max_length=255)
    comment = models.TextField("Комментарий", blank=True)

    class Meta:
        ordering = ("full_name", "pk")
        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"

    def __str__(self) -> str:
        return self.full_name

    def get_absolute_url(self) -> str:
        return reverse("mailing:recipient_detail", kwargs={"pk": self.pk})


class Message(models.Model):
    subject = models.CharField("Тема письма", max_length=255)
    body = models.TextField("Тело письма")

    class Meta:
        ordering = ("subject", "pk")
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self) -> str:
        return self.subject

    def get_absolute_url(self) -> str:
        return reverse("mailing:message_detail", kwargs={"pk": self.pk})


class Mailing(models.Model):
    class Status(models.TextChoices):
        CREATED = "Создана", "Создана"
        RUNNING = "Запущена", "Запущена"
        COMPLETED = "Завершена", "Завершена"

    start_time = models.DateTimeField("Дата и время начала отправки")
    end_time = models.DateTimeField("Дата и время окончания отправки")
    status = models.CharField("Статус", max_length=20, choices=Status.choices, default=Status.CREATED, editable=False)
    message = models.ForeignKey(Message, on_delete=models.PROTECT, related_name="mailings", verbose_name="Сообщение")
    recipients = models.ManyToManyField(Recipient, related_name="mailings", verbose_name="Получатели")

    class Meta:
        ordering = ("-start_time", "-pk")
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_time__gt=models.F("start_time")),
                name="mailing_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        return f"Рассылка №{self.pk}" if self.pk is not None else "Новая рассылка"

    def get_absolute_url(self) -> str:
        return reverse("mailing:mailing_detail", kwargs={"pk": self.pk})

    @property
    def is_running(self) -> bool:
        return self.status == self.Status.RUNNING

    def clean(self) -> None:
        super().clean()
        errors = {}
        if self.start_time is not None and self.start_time < timezone.now():
            if self._state.adding or not Mailing.objects.filter(pk=self.pk, start_time=self.start_time).exists():
                errors["start_time"] = "Дата и время начала не могут быть в прошлом."

        if self.start_time is not None and self.end_time is not None and self.start_time >= self.end_time:
            errors["end_time"] = "Дата и время окончания должны быть позже начала отправки."

        if errors:
            raise ValidationError(errors)

    def update_status(self, now: datetime | None = None) -> None:
        now = timezone.now() if now is None else now
        if now < self.start_time:
            new_status = self.Status.CREATED
        elif now <= self.end_time:
            new_status = self.Status.RUNNING
        else:
            new_status = self.Status.COMPLETED

        if new_status == self.status:
            return

        if not self._state.adding:
            Mailing.objects.filter(
                pk=self.pk,
                start_time=self.start_time,
                end_time=self.end_time,
                status=self.status,
            ).update(status=new_status)
        self.status = new_status


class MailingAttempt(models.Model):
    class Status(models.TextChoices):
        SUCCESS = "Успешно", "Успешно"
        FAILURE = "Не успешно", "Не успешно"

    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE, related_name="attempts", verbose_name="Рассылка")
    recipient_email = models.EmailField("Email получателя")
    attempt_time = models.DateTimeField("Дата и время попытки", auto_now_add=True)
    status = models.CharField("Статус", max_length=20, choices=Status.choices)
    server_response = models.TextField("Ответ почтового сервера", blank=True)

    class Meta:
        ordering = ("-attempt_time", "-pk")
        verbose_name = "Попытка отправки"
        verbose_name_plural = "Попытки отправки"
