from decimal import Decimal

from django import forms
from django.conf import settings

from core.i18n import t
from core.models import Program, Project

from .models import Campaign

MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("5000000")


class DonateForm(forms.Form):
    amount = forms.DecimalField(min_value=MIN_AMOUNT, max_value=MAX_AMOUNT, decimal_places=0)
    option = forms.IntegerField(required=False)
    program = forms.IntegerField(required=False)
    project = forms.IntegerField(required=False)
    campaign = forms.IntegerField(required=False)
    frequency = forms.ChoiceField(choices=[("once", "once"), ("monthly", "monthly")], initial="once")
    give_info = forms.BooleanField(required=False)
    name = forms.CharField(max_length=120, required=False)
    email = forms.EmailField(required=False)
    phone = forms.CharField(max_length=30, required=False)
    country = forms.CharField(max_length=60, required=False, initial="Bangladesh")
    show_on_wall = forms.BooleanField(required=False)
    message = forms.CharField(max_length=500, required=False, widget=forms.Textarea)
    website = forms.CharField(required=False)  # honeypot

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("spam")
        return ""

    def clean(self):
        c = super().clean()
        if c.get("give_info"):
            if not c.get("name"):
                self.add_error("name", t("Please write your name, or untick 'I want to give my details'."))
            if not (c.get("email") or c.get("phone")):
                self.add_error("email", t("An email or phone number helps us send your receipt."))
        if c.get("frequency") == "monthly" and not c.get("email"):
            self.add_error("email", t("Monthly giving needs an email so we can remind you each month."))
        return c


class CampaignForm(forms.ModelForm):
    agree = forms.BooleanField(required=True)
    website = forms.CharField(required=False)  # honeypot

    class Meta:
        model = Campaign
        fields = ["title", "category", "story", "goal", "deadline", "beneficiary", "organizer_name",
                  "organizer_phone", "organizer_email", "organizer_relation", "image", "proof"]
        widgets = {
            "story": forms.Textarea(attrs={"rows": 7}),
            "deadline": forms.DateInput(attrs={"type": "date"}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("spam")
        return ""

    def clean_goal(self):
        g = self.cleaned_data["goal"]
        if g < 1000 or g > 50_000_000:
            raise forms.ValidationError(t("Goal must be between ৳1,000 and ৳5 crore."))
        return g

    def _check_file(self, name, kinds):
        f = self.cleaned_data.get(name)
        if f and hasattr(f, "size"):
            if f.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
                raise forms.ValidationError(t("File is too large (max 10 MB)."))
            if not any(f.name.lower().endswith(k) for k in kinds):
                raise forms.ValidationError(t("This file type is not allowed."))
        return f

    def clean_image(self):
        return self._check_file("image", (".jpg", ".jpeg", ".png", ".webp"))

    def clean_proof(self):
        return self._check_file("proof", (".jpg", ".jpeg", ".png", ".pdf"))


def resolve_target(cleaned):
    """Look up the option / program / project / campaign a donation is for."""
    from .models import Campaign, DonationOption
    out = {"option": None, "program": None, "project": None, "campaign": None}
    if cleaned.get("option"):
        out["option"] = DonationOption.objects.filter(pk=cleaned["option"], is_active=True).first()
        if out["option"]:
            out["program"] = out["option"].program
            out["project"] = out["option"].project
    if cleaned.get("program"):
        out["program"] = Program.objects.filter(pk=cleaned["program"], is_active=True).first() or out["program"]
    if cleaned.get("project"):
        out["project"] = Project.objects.filter(pk=cleaned["project"], is_published=True).first() or out["project"]
    if cleaned.get("campaign"):
        out["campaign"] = Campaign.objects.filter(pk=cleaned["campaign"], status="live").first()
    return out
