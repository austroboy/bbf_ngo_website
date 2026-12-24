"""Run with:  python manage.py test"""
import json
from decimal import Decimal
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from core.models import Integration, Post, Project
from engage.models import Feedback, Subscriber
from giving import sslcommerz
from giving.models import Campaign, Donation


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", ALLOWED_HOSTS=["*"],
                   GEMINI_API_KEY="", SSLCOMMERZ_STORE_ID="", SSLCOMMERZ_STORE_PASSWORD="")
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_bbf", "--no-download", verbosity=0)

    def run_bg(self):
        """Run background email jobs inline so tests can see them."""
        inline = lambda fn, *a, **k: fn(*a, **k)  # noqa: E731
        from contextlib import ExitStack

        class Both(ExitStack):
            def __enter__(self):
                super().__enter__()
                for target in ("core.notify.in_background", "giving.views.in_background", "core.signals.in_background",
                               "engage.views.in_background", "dashboard.views.in_background"):
                    self.enter_context(mock.patch(target, side_effect=inline))
                return self
        return Both()

    # -------------------------------------------------------------- pages
    def test_pages_en_and_bn(self):
        urls = ["/", "/about/", "/programs/", "/projects/", "/impact/", "/journey/", "/transparency/", "/partners/",
                "/get-involved/", "/voices/", "/news/", "/gallery/", "/knowledge/", "/careers/", "/faq/", "/donate/",
                "/track/", "/fundraisers/", "/fundraisers/start/", "/contact/", "/feedback/", "/present/",
                Project.objects.first().get_absolute_url()]
        for lang in ("en", "bn"):
            self.client.cookies["bbf_lang"] = lang
            for u in urls:
                r = self.client.get(u)
                self.assertEqual(r.status_code, 200, f"{lang} {u}")
        self.assertContains(self.client.get("/"), "আলোক")

    def test_proposed_projects_are_labelled(self):
        p = Project.objects.filter(status="proposed").first()
        self.assertTrue(p.budget_is_indicative)
        r = self.client.get(p.get_absolute_url())
        self.assertContains(r, "Proposed")

    # -------------------------------------------------------------- giving
    def _donate(self, **extra):
        data = {"amount": "1000", "frequency": "once", "give_info": "on", "name": "Rahim", "email": "rahim@example.com",
                "show_on_wall": "on"}
        data.update(extra)
        return self.client.post("/donate/", data)

    def test_demo_donation_flow(self):
        r = self._donate()
        d = Donation.objects.latest("created")
        self.assertRedirects(r, reverse("giving:demo", args=[d.tran_id]), fetch_redirect_response=False)
        with self.run_bg():
            r = self.client.post(reverse("giving:demo", args=[d.tran_id]), {"action": "pay", "method": "bkash"})
        d.refresh_from_db()
        self.assertEqual(d.status, "paid")
        self.assertTrue(d.donation_id.startswith("BBF-"))
        self.assertEqual(len([m for m in mail.outbox if "rahim@example.com" in m.to]), 1)
        r = self.client.get(f"/track/?id={d.donation_id}")
        self.assertContains(r, d.donation_id)

    def test_anonymous_donation_needs_no_details(self):
        self.client.post("/donate/", {"amount": "500", "frequency": "once"})
        d = Donation.objects.latest("created")
        self.assertTrue(d.is_anonymous)
        self.assertEqual(d.name, "")

    def test_sslcommerz_success_and_ipn_are_idempotent(self):
        cfg = Integration.load()
        cfg.sslcommerz_store_id, cfg.sslcommerz_store_password = "test", "test"
        cfg.save()
        with mock.patch("giving.sslcommerz.init_payment", return_value="https://sandbox.sslcommerz.com/pay"):
            r = self._donate(amount="2500")
        self.assertEqual(r["Location"], "https://sandbox.sslcommerz.com/pay")
        d = Donation.objects.latest("created")
        good = {"status": "VALID", "tran_id": d.tran_id, "amount": "2500.00", "card_type": "BKASH-BKash"}
        with mock.patch("giving.sslcommerz.validate", return_value=good), self.run_bg():
            r1 = self.client.post("/donate/ipn/", {"tran_id": d.tran_id, "val_id": "V1"})
            r2 = self.client.post("/donate/success/", {"tran_id": d.tran_id, "val_id": "V1"})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 302)
        d.refresh_from_db()
        self.assertEqual(d.status, "paid")
        self.assertEqual(len([m for m in mail.outbox if "rahim@example.com" in m.to]), 1)  # receipt once

    def test_tampered_amount_is_rejected(self):
        d = Donation.objects.create(amount=5000, gateway="sslcommerz")
        bad = {"status": "VALID", "tran_id": d.tran_id, "amount": "50.00"}
        self.assertFalse(sslcommerz.confirm(d, "V2", validator=lambda v: bad))
        d.refresh_from_db()
        self.assertEqual(d.status, "pending")

    def test_fail_and_cancel(self):
        self._donate()
        d = Donation.objects.latest("created")
        self.client.post("/donate/fail/", {"tran_id": d.tran_id})
        d.refresh_from_db()
        self.assertEqual(d.status, "failed")

    # -------------------------------------------------------------- fundraisers
    def test_fundraiser_is_pending_until_approved(self):
        r = self.client.post("/fundraisers/start/", {
            "title": "Treatment for Karim", "category": "medical", "story": "Karim needs surgery.", "goal": "50000",
            "beneficiary": "Karim", "organizer_name": "Salma", "organizer_phone": "01711111111",
            "organizer_relation": "Sister", "agree": "on"})
        self.assertEqual(r.status_code, 200)
        c = Campaign.objects.get(title="Treatment for Karim")
        self.assertEqual(c.status, "pending")
        self.assertEqual(self.client.get(c.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.get(c.get_absolute_url() + f"?t={c.token}").status_code, 200)
        self.assertNotContains(self.client.get("/fundraisers/"), "Treatment for Karim")

    # -------------------------------------------------------------- news email
    def test_publishing_news_emails_subscribers_once(self):
        Subscriber.objects.create(email="a@example.com")
        Subscriber.objects.create(email="b@example.com", lang="bn")
        Subscriber.objects.create(email="off@example.com", is_active=False)
        with self.run_bg():
            with self.captureOnCommitCallbacks(execute=True):
                p = Post.objects.create(title="New learning centre opens", body="<p>Hello</p>",
                                        published=timezone.now(), is_published=True, email_subscribers=True)
            with self.captureOnCommitCallbacks(execute=True):
                p.title = "New learning centre opens!"
                p.save()
        to = sorted(m.to[0] for m in mail.outbox)
        self.assertEqual(to, ["a@example.com", "b@example.com"])
        p.refresh_from_db()
        self.assertEqual(p.emailed_count, 2)
        self.assertIn("/unsubscribe/", mail.outbox[0].body)

    def test_subscribe_and_unsubscribe(self):
        with self.run_bg():
            self.client.post("/subscribe/", {"email": "New@Example.com"})
        self.assertEqual(mail.outbox[-1].to, ["new@example.com"])  # welcome email
        s = Subscriber.objects.get(email="new@example.com")
        self.client.post(f"/unsubscribe/{s.token}/")
        s.refresh_from_db()
        self.assertFalse(s.is_active)

    # -------------------------------------------------------------- feedback
    def test_feedback_reference(self):
        r = self.client.post("/feedback/", {"category": "complaint", "message": "Something was wrong.", "anonymous": "on",
                                            "name": "hidden"})
        fb = Feedback.objects.get()
        self.assertTrue(fb.reference.startswith("FB-"))
        self.assertEqual(fb.name, "")
        self.assertContains(r, fb.reference)
        self.assertContains(self.client.get(f"/feedback/status/?ref={fb.reference}"), fb.reference)

    # -------------------------------------------------------------- ALOK
    def test_alok_falls_back_without_key(self):
        r = self.client.post("/alok/ask/", json.dumps({"message": "How can I donate?", "lang": "en"}),
                             content_type="application/json")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data["source"], "faq")
        self.assertTrue(data["answer"])

    def test_alok_uses_gemini_when_configured(self):
        fake = mock.Mock()
        fake.read.return_value = json.dumps({"candidates": [{"content": {"parts": [{"text": "BBF is a Chattogram NGO."}]}}]}).encode()
        fake.__enter__ = lambda s: s
        fake.__exit__ = lambda *a: False
        cfg = Integration.load()
        cfg.gemini_api_key = "k"
        cfg.save()
        with mock.patch("urllib.request.urlopen", return_value=fake):
            r = self.client.post("/alok/ask/", json.dumps({"message": "What is BBF?"}), content_type="application/json")
        self.assertEqual(r.json()["source"], "gemini")

    # -------------------------------------------------------------- dashboard
    def test_dashboard_requires_login_and_roles(self):
        from django.contrib.auth.models import Group, User
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)
        u = User.objects.create_user("finance", password="x", is_staff=True)
        u.groups.add(Group.objects.get(name="Finance"))
        self.client.force_login(u)
        self.assertEqual(self.client.get("/dashboard/donations/").status_code, 200)
        self.assertEqual(self.client.get("/dashboard/posts/").status_code, 403)
        self.assertEqual(self.client.get("/dashboard/integrations/").status_code, 403)
