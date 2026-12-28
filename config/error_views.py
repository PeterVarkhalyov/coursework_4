from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def _error_page(request: HttpRequest, status: int, title: str, description: str) -> HttpResponse:
    return render(
        request,
        "mailing/error.html",
        {"status_code": status, "title": title, "description": description},
        status=status,
    )


def bad_request(request: HttpRequest, exception: Exception) -> HttpResponse:
    return _error_page(request, 400, "Некорректный запрос", "Вернитесь на главную страницу и повторите действие.")


def permission_denied(request: HttpRequest, exception: Exception) -> HttpResponse:
    return _error_page(request, 403, "Доступ ограничен", "У вас нет доступа к этой странице или действию.")


def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    return _error_page(
        request,
        403,
        "Не удалось отправить форму",
        "Откройте форму заново через меню сайта и повторите действие.",
    )


def page_not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return _error_page(request, 404, "Страница не найдена", "Проверьте адрес или вернитесь на главную страницу.")


def server_error(request: HttpRequest) -> HttpResponse:
    return _error_page(request, 500, "Ошибка сервера", "Попробуйте открыть страницу позже.")
