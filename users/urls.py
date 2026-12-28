from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from users import views
from users.forms import EmailAuthenticationForm

app_name = "users"

urlpatterns = [
    path("register/", views.RegistrationView.as_view(), name="register"),
    path("confirm/resend/", views.ResendConfirmationView.as_view(), name="resend_confirmation"),
    path("confirm/<str:token>/", views.confirm_email, name="confirm_email"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            authentication_form=EmailAuthenticationForm,
            template_name="users/login.html",
            extra_context={"page_title": "Вход", "submit_label": "Войти"},
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path(
        "password-reset/",
        views.UserPasswordResetView.as_view(
            email_template_name="users/password_reset_email.txt",
            subject_template_name="users/password_reset_subject.txt",
            success_url=reverse_lazy("users:password_reset_done"),
        ),
        name="password_reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="users/result.html",
            extra_context={
                "page_title": "Проверьте почту",
                "message_text": (
                    "Для активной учётной записи письмо со ссылкой для восстановления пароля "
                    "отправлено на ваш адрес электронной почты. Если письма нет во «Входящих», "
                    "проверьте папку «Спам»."
                ),
            },
        ),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="users/password_reset_confirm.html",
            success_url=reverse_lazy("users:password_reset_complete"),
            extra_context={"page_title": "Новый пароль", "submit_label": "Сохранить пароль"},
        ),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="users/result.html",
            extra_context={"page_title": "Пароль изменён", "message_text": "Войдите с новым паролем."},
        ),
        name="password_reset_complete",
    ),
]
