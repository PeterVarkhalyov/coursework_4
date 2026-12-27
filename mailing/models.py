from django.db import models
from django.urls import reverse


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
