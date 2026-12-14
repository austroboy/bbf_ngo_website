from django import forms

from .models import ContactMessage, Subscriber, VolunteerApplication


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # honeypot

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam detected.")
        return ""


class VolunteerForm(forms.ModelForm):
    class Meta:
        model = VolunteerApplication
        fields = ["name", "email", "phone", "interest", "message"]
        labels = {"message": "Tell us a little about yourself"}
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}


class SubscribeForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Your email address", "autocomplete": "email"}))

    def save(self):
        obj, _ = Subscriber.objects.get_or_create(email=self.cleaned_data["email"].lower())
        return obj
