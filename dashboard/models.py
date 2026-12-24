from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=20)
    section = models.CharField(max_length=60)
    object_repr = models.CharField(max_length=200)
    object_id = models.CharField(max_length=40, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Activity log"
        permissions = [("can_publish", "Can publish content on the website")]

    def __str__(self):
        return f"{self.user} {self.action} {self.object_repr}"
