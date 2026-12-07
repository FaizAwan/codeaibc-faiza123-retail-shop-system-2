from django import forms


class BankProofForm(forms.Form):
    reference = forms.CharField(max_length=120, label="Bank reference / transaction ID")
    proof = forms.FileField(label="Receipt (JPG, PNG, WEBP or PDF, max 5 MB)")

    def clean_proof(self):
        from django.conf import settings
        f = self.cleaned_data["proof"]
        if f.size > settings.PROOF_MAX_BYTES:
            raise forms.ValidationError("File is larger than 5 MB.")
        ctype = getattr(f, "content_type", "")
        if ctype not in settings.PROOF_ALLOWED_TYPES:
            raise forms.ValidationError("Only JPG, PNG, WEBP or PDF files are allowed.")
        return f