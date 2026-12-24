"""Email news posts whose publish time has arrived (for posts scheduled in the future).

Run every 15 minutes from cron:  */15 * * * * cd /opt/bbfweb && .venv/bin/python manage.py send_scheduled_news
"""
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import Post
from core.notify import broadcast_post, site_url


class Command(BaseCommand):
    help = "Email scheduled news posts to subscribers once their publish time arrives."

    def handle(self, *args, **opts):
        due = Post.objects.filter(is_published=True, email_subscribers=True, emailed_at__isnull=True,
                                  published__lte=timezone.now())
        for post in due:
            n = broadcast_post(post.pk, site_url())
            self.stdout.write(f"Emailed “{post.title[:60]}” to {n} subscribers.")
