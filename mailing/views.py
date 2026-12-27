from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from mailing.models import Recipient

RECIPIENT_FIELDS = ("email", "full_name", "comment")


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
