"""Remind monthly donors once a month (SSLCommerz has no card-on-file for most methods, so we send a one-tap link).

Cron (9 am on the 1st of each month):  0 9 1 * * cd /opt/bbfweb && .venv/bin/python manage.py send_monthly_reminders
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.notify import connection, send, site_url
from giving.models import Donation


class Command(BaseCommand):
    help = "Email a one-tap reminder to each monthly donor whose last gift was more than 25 days ago."

    def handle(self, *args, **opts):
        cutoff = timezone.now() - timedelta(days=25)
        latest = {}
        for d in Donation.objects.filter(status="paid", frequency="monthly").exclude(email="").order_by("paid_at"):
            latest[d.email.lower()] = d
        conn, _, _ = connection()
        sent = 0
        for email, d in latest.items():
            if d.paid_at and d.paid_at < cutoff:
                sent += int(send(email, "Your monthly gift to Bright Bangladesh Forum", "monthly_reminder",
                                 {"d": d, "base": site_url()}, conn=conn))
        self.stdout.write(f"Sent {sent} monthly reminders.")
