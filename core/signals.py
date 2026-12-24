from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Post
from .notify import broadcast_post, in_background, site_url


@receiver(post_save, sender=Post)
def email_new_post(sender, instance, **kwargs):
    """When a post is published (and not yet emailed), send it to newsletter subscribers."""
    if instance.is_published and instance.email_subscribers and not instance.emailed_at:
        from django.utils import timezone
        if instance.published and instance.published > timezone.now():
            return  # scheduled for later: the send_scheduled_news command picks it up
        base = site_url()
        transaction.on_commit(lambda: in_background(broadcast_post, instance.pk, base))
