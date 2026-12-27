from django.contrib import messages
from django.db.models import Count, Q, QuerySet
from django.db.models.deletion import ProtectedError
from django.forms import Form
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from mailing.forms import MailingForm
from mailing.models import Mailing, Message, Recipient
from mailing.services import MailingSendError, send_mailing

RECIPIENT_FIELDS = ("email", "full_name", "comment")
MESSAGE_FIELDS = ("subject", "body")


def home(request: HttpRequest) -> HttpResponse:
    now = timezone.now()
    mailing_counts = Mailing.objects.aggregate(
        total_mailings=Count("pk"),
        active_mailings=Count(
            "pk",
            filter=Q(start_time__lte=now, end_time__gte=now, status=Mailing.Status.RUNNING),
        ),
    )
    return render(
        request,
        "mailing/home.html",
        {**mailing_counts, "total_recipients": Recipient.objects.count()},
    )


class RecipientListView(ListView):
    model = Recipient


class RecipientDetailView(DetailView):
    model = Recipient


class RecipientCreateView(CreateView):
    model = Recipient
    fields = RECIPIENT_FIELDS


class RecipientUpdateView(UpdateView):
    model = Recipient
    fields = RECIPIENT_FIELDS


class RecipientDeleteView(DeleteView):
    model = Recipient
    success_url = reverse_lazy("mailing:recipient_list")


class MessageListView(ListView):
    model = Message


class MessageDetailView(DetailView):
    model = Message


class MessageCreateView(CreateView):
    model = Message
    fields = MESSAGE_FIELDS


class MessageUpdateView(UpdateView):
    model = Message
    fields = MESSAGE_FIELDS


class MessageDeleteView(DeleteView):
    model = Message
    success_url = reverse_lazy("mailing:message_list")

    def form_valid(self, form: Form) -> HttpResponse:
        try:
            return super().form_valid(form)
        except ProtectedError:
            form.add_error(
                None, "Сообщение используется в рассылке. Сначала замените его в рассылке или удалите рассылку."
            )
            return self.form_invalid(form)


class MailingListView(ListView):
    model = Mailing

    def get_queryset(self) -> QuerySet[Mailing]:
        mailings = Mailing.objects.select_related("message")
        now = timezone.now()
        for mailing in mailings:
            mailing.update_status(now)
        return mailings


class MailingDetailView(DetailView):
    queryset = Mailing.objects.select_related("message").prefetch_related("recipients")

    def get_object(self, queryset: QuerySet[Mailing] | None = None) -> Mailing:
        mailing: Mailing = super().get_object(queryset)
        mailing.update_status()
        return mailing


class MailingCreateView(CreateView):
    model = Mailing
    form_class = MailingForm


class MailingUpdateView(UpdateView):
    model = Mailing
    form_class = MailingForm


class MailingDeleteView(DeleteView):
    queryset = Mailing.objects.select_related("message")
    success_url = reverse_lazy("mailing:mailing_list")


@require_POST
def mailing_send(request: HttpRequest, pk: int) -> HttpResponse:
    mailing = get_object_or_404(Mailing.objects.select_related("message"), pk=pk)
    try:
        sent, failed = send_mailing(mailing)
    except MailingSendError as error:
        messages.error(request, str(error))
    else:
        level = messages.WARNING if failed else messages.SUCCESS
        messages.add_message(request, level, f"Отправлено писем — {sent}, ошибок — {failed}.")
    return redirect(mailing)
