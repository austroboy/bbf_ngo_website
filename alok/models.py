from django.db import models


class KnowledgeNote(models.Model):
    """Extra facts ALOK may use. Everything else ALOK knows comes from the website content."""
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="Write plain facts. ALOK only answers from what is written here and on the site.")
    content_bn = models.TextField("Content (বাংলা)", blank=True)
    is_active = models.BooleanField(default=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "ALOK knowledge note"

    def __str__(self):
        return self.title


class ChatLog(models.Model):
    session = models.CharField(max_length=40, blank=True)
    lang = models.CharField(max_length=2, default="en")
    question = models.TextField()
    answer = models.TextField(blank=True)
    source = models.CharField(max_length=12, default="gemini")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "ALOK conversation"

    def __str__(self):
        return self.question[:60]
