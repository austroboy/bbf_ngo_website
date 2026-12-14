from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models import ImageMixin, SlugMixin


class Category(SlugMixin):
    name = models.CharField(max_length=80)

    name_bn = models.CharField('Name (বাংলা)', max_length=80, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Post(SlugMixin, ImageMixin):
    KINDS = [("news", "News"), ("event", "Event"), ("story", "Field story"), ("press", "Press release")]
    title = models.CharField(max_length=255)
    kind = models.CharField(max_length=10, choices=KINDS, default="news")
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL, related_name="posts")
    excerpt = models.TextField(blank=True)
    body = models.TextField(blank=True)
    author = models.CharField(max_length=120, blank=True)
    event_date = models.DateField(null=True, blank=True, help_text="For events only.")
    event_place = models.CharField(max_length=200, blank=True)
    published = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    title_bn = models.CharField('Title (বাংলা)', max_length=255, blank=True)
    excerpt_bn = models.TextField('Excerpt (বাংলা)', blank=True)
    body_bn = models.TextField('Body (বাংলা)', blank=True)
    author_bn = models.CharField('Author (বাংলা)', max_length=120, blank=True)
    event_place_bn = models.CharField('Event place (বাংলা)', max_length=200, blank=True)

    class Meta:
        ordering = ["-published"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("news:detail", args=[self.slug])

    @property
    def reading_minutes(self):
        words = len((self.body or "").split())
        return max(1, round(words / 200))
