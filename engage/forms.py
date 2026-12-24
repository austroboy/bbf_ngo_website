from django import forms
from django.conf import settings

from core.i18n import t
from core.models import Voice

from .models import ContactMessage, DocumentRequest, Feedback, JobApplication, VolunteerApplication


class Honeypot(forms.Form):
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("spam")
        return ""


def check_file(f, kinds):
    if f and hasattr(f, "size"):
        if f.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
            raise forms.ValidationError(t("File is too large (max 10 MB)."))
        if not any(f.name.lower().endswith(k) for k in kinds):
            raise forms.ValidationError(t("This file type is not allowed."))
    return f


class ContactForm(forms.ModelForm, Honeypot):
    class Meta:
        model = ContactMessage
        fields = ["kind", "name", "organisation", "email", "phone", "country", "subject", "message", "budget", "attachment"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}

    def clean_attachment(self):
        return check_file(self.cleaned_data.get("attachment"), (".pdf", ".doc", ".docx", ".xls", ".xlsx", ".jpg", ".png"))


class VolunteerForm(forms.ModelForm, Honeypot):
    class Meta:
        model = VolunteerApplication
        fields = ["name", "email", "phone", "interest", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class JobApplicationForm(forms.ModelForm, Honeypot):
    class Meta:
        model = JobApplication
        fields = ["name", "email", "phone", "cv", "cover_letter"]
        widgets = {"cover_letter": forms.Textarea(attrs={"rows": 4})}

    def clean_cv(self):
        return check_file(self.cleaned_data.get("cv"), (".pdf", ".doc", ".docx"))


class FeedbackForm(forms.ModelForm, Honeypot):
    class Meta:
        model = Feedback
        fields = ["category", "message", "anonymous", "name", "contact"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}


class DocumentRequestForm(forms.ModelForm, Honeypot):
    class Meta:
        model = DocumentRequest
        fields = ["name", "organisation", "email", "purpose"]
        widgets = {"purpose": forms.Textarea(attrs={"rows": 3})}


class VoiceForm(forms.ModelForm, Honeypot):
    consent_given = forms.BooleanField(required=True)

    class Meta:
        model = Voice
        fields = ["group", "name", "age", "location", "quote", "story", "image", "contact"]
        widgets = {"quote": forms.Textarea(attrs={"rows": 3}), "story": forms.Textarea(attrs={"rows": 5})}

    def clean_image(self):
        return check_file(self.cleaned_data.get("image"), (".jpg", ".jpeg", ".png", ".webp"))


class SubscribeForm(Honeypot):
    email = forms.EmailField()
    name = forms.CharField(max_length=120, required=False)
