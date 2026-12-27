from django.db.models import QuerySet
from django.db.models.deletion import ProtectedError
from django.forms import Form
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from mailing.forms import MailingForm
from mailing.models import Mailing, Message, Recipient

RECIPIENT_FIELDS = ("email", "full_name", "comment")
MESSAGE_FIELDS = ("subject", "body")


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
