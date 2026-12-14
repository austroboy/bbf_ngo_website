from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models import SlugMixin


class Opportunity(SlugMixin):
    KINDS = [("job", "Job"), ("internship", "Internship"), ("tender", "Tender"), ("consultancy", "Consultancy")]
    title = models.CharField(max_length=255)
    kind = models.CharField(max_length=15, choices=KINDS, default="job")
    location = models.CharField(max_length=160, blank=True, default="Chattogram")
    summary = models.TextField(blank=True)
    body = models.TextField("Full details", blank=True)
    how_to_apply = models.TextField(blank=True)
    attachment = models.FileField(upload_to="opportunities/", blank=True, help_text="ToR, circular or tender document (PDF).")
    deadline = models.DateField(null=True, blank=True)
    published = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=255, blank=True)
    location_bn = models.CharField('Location (বাংলা)', max_length=160, blank=True)
    summary_bn = models.TextField('Summary (বাংলা)', blank=True)
    body_bn = models.TextField('Body (বাংলা)', blank=True)
    how_to_apply_bn = models.TextField('How to apply (বাংলা)', blank=True)

    class Meta:
        ordering = ["-published"]
        verbose_name_plural = "Opportunities"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("careers:detail", args=[self.slug])

    @property
    def is_open(self):
        return self.deadline is None or self.deadline >= timezone.localdate()
