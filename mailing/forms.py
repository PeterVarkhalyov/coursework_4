from django import forms
from django.db import transaction

from mailing.models import Mailing

DATETIME_INPUT_FORMAT = "%Y-%m-%dT%H:%M:%S"


class MailingForm(forms.ModelForm):
    class Meta:
        model = Mailing
        fields = ("start_time", "end_time", "message", "recipients")
        widgets = {
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local", "step": "1"}, format=DATETIME_INPUT_FORMAT
            ),
            "end_time": forms.DateTimeInput(
                attrs={"type": "datetime-local", "step": "1"}, format=DATETIME_INPUT_FORMAT
            ),
            "recipients": forms.CheckboxSelectMultiple(),
        }

    @transaction.atomic
    def save(self, commit: bool = True) -> Mailing:
        mailing: Mailing = super().save(commit=commit)
        if commit:
            mailing.update_status()
        return mailing
