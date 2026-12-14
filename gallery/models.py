import re

from django.db import models
from django.urls import reverse

from core.models import ImageMixin, SlugMixin


class Album(SlugMixin, ImageMixin):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    description_bn = models.TextField('Description (বাংলা)', blank=True)

    class Meta:
        ordering = ["order", "-date", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("gallery:album", args=[self.slug])

    @property
    def cover(self):
        if self.img_src:
            return self.img_src
        first = self.photos.first()
        return first.img_src if first else ""


class Photo(ImageMixin):
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name="photos")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    caption_bn = models.CharField('Caption (বাংলা)', max_length=200, blank=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk}"


class Video(models.Model):
    title = models.CharField(max_length=200)
    url = models.URLField("YouTube link")
    description = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    description_bn = models.TextField('Description (বাংলা)', blank=True)

    class Meta:
        ordering = ["order", "-created"]

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", self.url or "")
        return m.group(1) if m else ""
