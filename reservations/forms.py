from django import forms

from .models import Reservation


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
