from django import forms
from django.utils import timezone

from .models import Reservation, Slot


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ["first_name", "last_name", "email", "phone", "party_size"]
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "party_size": forms.NumberInput(attrs={"min": 1}),
        }


class SlotForm(forms.ModelForm):
    class Meta:
        model = Slot
        fields = ["date", "start_time", "end_time"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
        }

    def clean_date(self):
        slot_date = self.cleaned_data["date"]
        if slot_date < timezone.localdate():
            raise forms.ValidationError("La date ne peut pas être passée.")
        return slot_date


class ReferenceLookupForm(forms.Form):
    reference = forms.CharField(
        label="Référence",
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "off",
                "placeholder": "RZV-XXXXXXXXXXXX",
            },
        ),
    )

    def clean_reference(self):
        return self.cleaned_data["reference"].strip().upper()
