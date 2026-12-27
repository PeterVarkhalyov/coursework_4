from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from mailing.models import Message, Recipient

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
