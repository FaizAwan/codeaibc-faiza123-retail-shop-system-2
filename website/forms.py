from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    # Honeypot: real users never fill this in; bots usually do.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1",
                                                                            "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]

    def clean_name(self):
        return self.cleaned_data["name"].strip()

    def clean_message(self):
        msg = self.cleaned_data["message"].strip()
        if len(msg) < 10:
            raise forms.ValidationError("Please write at least 10 characters.")
        return msg