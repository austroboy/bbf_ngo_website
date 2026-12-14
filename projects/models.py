from django.db import models
from django.urls import reverse

from core.models import ImageMixin, SlugMixin


class Project(SlugMixin, ImageMixin):
    STATUS = [("current", "Ongoing"), ("previous", "Completed")]
    THEMES = [
        ("women", "Women's rights & livelihoods"),
        ("children", "Children & education"),
        ("disability", "Disability inclusion"),
        ("health", "Health & HIV/AIDS"),
        ("governance", "Governance & civil society"),
        ("livelihood", "Livelihoods & urban poor"),
    ]
    title = models.CharField(max_length=255)
    short_name = models.CharField(max_length=40, blank=True, help_text="Acronym, e.g. DIPASI")
    status = models.CharField(max_length=10, choices=STATUS, default="current")
    theme = models.CharField(max_length=20, choices=THEMES, default="children")
    summary = models.TextField(help_text="One or two sentences shown on cards.")
    body = models.TextField("Full description", blank=True)
    objectives = models.TextField(blank=True, help_text="One objective per line.")
    start_label = models.CharField("Start", max_length=40, blank=True, help_text="e.g. April 2023")
    end_label = models.CharField("End", max_length=40, blank=True, help_text="e.g. March 2028")
    start_year = models.PositiveIntegerField(null=True, blank=True)
    funder = models.CharField("Funded by", max_length=300, blank=True)
    location = models.CharField(max_length=300, blank=True)
    beneficiaries = models.CharField(max_length=200, blank=True)
    beneficiary_count = models.PositiveIntegerField(null=True, blank=True,
                                                    help_text="Number used in impact totals.")
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=255, blank=True)
    summary_bn = models.TextField('Summary (বাংলা)', blank=True)
    body_bn = models.TextField('Body (বাংলা)', blank=True)
    objectives_bn = models.TextField('Objectives (বাংলা)', blank=True)
    start_label_bn = models.CharField('Start label (বাংলা)', max_length=40, blank=True)
    end_label_bn = models.CharField('End label (বাংলা)', max_length=40, blank=True)
    funder_bn = models.CharField('Funder (বাংলা)', max_length=300, blank=True)
    location_bn = models.CharField('Location (বাংলা)', max_length=300, blank=True)
    beneficiaries_bn = models.CharField('Beneficiaries (বাংলা)', max_length=200, blank=True)

    class Meta:
        ordering = ["order", "-start_year", "title"]

    def __str__(self):
        return self.short_name or self.title

    def get_absolute_url(self):
        return reverse("projects:detail", args=[self.slug])

    @property
    def duration(self):
        if self.start_label and self.end_label:
            return f"{self.start_label} – {self.end_label}"
        return self.start_label or self.end_label

    def objective_list(self):
        return [x.strip() for x in self.objectives.splitlines() if x.strip()]


class ProjectPhoto(ImageMixin):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="photos")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    caption_bn = models.CharField('Caption (বাংলা)', max_length=200, blank=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Project photo"

    def __str__(self):
        return self.caption or f"Photo of {self.project}"
