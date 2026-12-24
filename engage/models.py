import secrets

from django.db import models
from django.utils import timezone

from core.models import Opportunity, Publication


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=120, blank=True)
    lang = models.CharField(max_length=2, default="en", choices=[("en", "English"), ("bn", "বাংলা")])
    is_active = models.BooleanField(default=True)
    token = models.CharField(max_length=40, editable=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(16)
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    KINDS = [("general", "General question"), ("partnership", "Partnership inquiry"),
             ("proposal", "Project proposal"), ("csr", "Corporate CSR / sponsorship"), ("media", "Media")]
    kind = models.CharField(max_length=12, choices=KINDS, default="general")
    name = models.CharField(max_length=120)
    organisation = models.CharField(max_length=160, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    country = models.CharField(max_length=60, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    budget = models.CharField("Indicative budget", max_length=80, blank=True)
    attachment = models.FileField(upload_to="inbox/", blank=True)
    is_read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Message & inquiry"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.subject}"


class VolunteerApplication(models.Model):
    INTERESTS = [("field", "Field work with communities"), ("teaching", "Teaching & children"),
                 ("health", "Health & awareness"), ("media", "Photo, video & social media"),
                 ("research", "Research & documentation"), ("climate", "Climate & environment"),
                 ("other", "Something else")]
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    interest = models.CharField(max_length=12, choices=INTERESTS, default="field")
    message = models.TextField(blank=True)
    is_reviewed = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.name


class JobApplication(models.Model):
    opportunity = models.ForeignKey(Opportunity, null=True, blank=True, on_delete=models.SET_NULL, related_name="applications")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    cv = models.FileField("CV (PDF or Word)", upload_to="cv/%Y/")
    cover_letter = models.TextField(blank=True)
    is_reviewed = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Job / CV application"

    def __str__(self):
        return f"{self.name} — {self.opportunity or 'General CV'}"


def new_ref():
    return f"FB-{timezone.localtime().strftime('%y%m')}-{secrets.randbelow(9000) + 1000}"


class Feedback(models.Model):
    CATS = [("suggestion", "Suggestion"), ("praise", "Appreciation"), ("complaint", "Complaint"),
            ("safeguarding", "Safeguarding concern (child or adult safety)"), ("fraud", "Fraud or misuse of funds")]
    STATUS = [("new", "Received"), ("review", "Under review"), ("resolved", "Resolved")]
    reference = models.CharField(max_length=20, unique=True, editable=False)
    category = models.CharField(max_length=14, choices=CATS, default="suggestion")
    message = models.TextField()
    name = models.CharField(max_length=120, blank=True)
    contact = models.CharField("Phone or email", max_length=120, blank=True)
    anonymous = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS, default="new")
    response = models.TextField("Response shown to the person", blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Feedback & grievance"

    def __str__(self):
        return self.reference

    def save(self, *args, **kwargs):
        if not self.reference:
            ref = new_ref()
            while Feedback.objects.filter(reference=ref).exists():
                ref = new_ref()
            self.reference = ref
        super().save(*args, **kwargs)


class DocumentRequest(models.Model):
    document = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name="requests")
    name = models.CharField(max_length=120)
    organisation = models.CharField(max_length=160, blank=True)
    email = models.EmailField()
    purpose = models.TextField(blank=True)
    is_approved = models.BooleanField("Approved — email the document", default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Document request"

    def __str__(self):
        return f"{self.name} → {self.document}"
