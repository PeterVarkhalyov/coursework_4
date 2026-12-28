import logging
from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView
from django.core import signing
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods
from django.views.generic import FormView

from users.forms import RegistrationForm, ResendConfirmationForm
from users.models import User

logger = logging.getLogger(__name__)
# Keep confirmation links issued before the app rename valid.
CONFIRMATION_SALT = "accounts.user.email_confirmation"


def _pending_users() -> QuerySet[User]:
    return User.objects.filter(
        email_confirmed_at__isnull=True,
        email_confirmation_pending=True,
        is_active=False,
    )


def _send_confirmation(request: HttpRequest, user: User) -> bool:
    token = signing.dumps({"id": user.pk, "email": user.email}, salt=CONFIRMATION_SALT)
    url = request.build_absolute_uri(reverse("users:confirm_email", args=[token]))
    try:
        return bool(
            send_mail(
                subject="Подтверждение email в сервисе рассылок",
                message=f"Откройте ссылку и подтвердите свой email.\n\n{url}",
                from_email=None,
                recipient_list=[user.email],
                using="default",
            )
        )
    except Exception:
        logger.exception("Could not send registration confirmation.")
        return False


class RegistrationView(FormView):
    form_class = RegistrationForm
    template_name = "users/form.html"
    extra_context = {"page_title": "Регистрация", "submit_label": "Зарегистрироваться"}

    def form_valid(self, form: RegistrationForm) -> HttpResponse:
        try:
            with transaction.atomic():
                form.instance.is_active = False
                form.instance.email_confirmation_pending = True
                user = form.save()
        except IntegrityError:
            form.add_error("email", "Этот email уже зарегистрирован.")
            return self.form_invalid(form)

        if not _send_confirmation(self.request, user):
            messages.error(self.request, "Не удалось отправить письмо. Запросите ссылку повторно.")
            return redirect("users:resend_confirmation")

        messages.success(self.request, "Проверьте почту и подтвердите email. Затем войдите в свою учётную запись.")
        return redirect("users:login")


class ResendConfirmationView(FormView):
    form_class = ResendConfirmationForm
    template_name = "users/form.html"
    extra_context = {"page_title": "Повторное подтверждение email", "submit_label": "Запросить ссылку"}

    def form_valid(self, form: ResendConfirmationForm) -> HttpResponse:
        email = User.objects.normalize_email(form.cleaned_data["email"])
        user = _pending_users().filter(email=email).first()
        if user is not None:
            _send_confirmation(self.request, user)

        messages.info(self.request, "Если этот email ожидает подтверждения, проверьте почту.")
        return redirect("users:login")


@method_decorator(sensitive_post_parameters("password"), name="dispatch")
class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset_request.html"

    def get_form_kwargs(self) -> dict[str, Any]:
        kwargs = super().get_form_kwargs()
        if "data" in kwargs:
            user = self.request.user
            login_email = user.get_username() if user.is_authenticated else self.request.POST.get("username", "")
            kwargs["data"] = {"email": login_email}
        return kwargs

    def form_invalid(self, form: PasswordResetForm) -> HttpResponse:
        if self.request.user.is_authenticated:
            messages.error(self.request, "Не удалось использовать email учётной записи.")
            return super().form_invalid(form)
        messages.error(self.request, "Укажите email для входа и нажмите «Забыли пароль?».")
        return redirect("users:login")


@never_cache
@require_http_methods(["GET", "POST"])
def confirm_email(request: HttpRequest, token: str) -> HttpResponse:
    try:
        payload = signing.loads(token, salt=CONFIRMATION_SALT, max_age=settings.PASSWORD_RESET_TIMEOUT)
    except signing.BadSignature:
        return render(request, "users/confirm_email.html", {"validlink": False}, status=400)

    pending = _pending_users().filter(pk=payload["id"], email=payload["email"])
    if request.method == "POST":
        with transaction.atomic():
            user = pending.select_for_update().first()
            if user is not None:
                user.is_active = True
                user.email_confirmation_pending = False
                user.email_confirmed_at = timezone.now()
                user.save(update_fields=["is_active", "email_confirmation_pending", "email_confirmed_at"])
                messages.success(request, "Email подтверждён. Теперь можно войти.")
                return redirect("users:login")

    validlink = request.method == "GET" and pending.exists()
    return render(request, "users/confirm_email.html", {"validlink": validlink}, status=200 if validlink else 400)
