import secrets

from django.db import models
from django.db.models import Count, Sum
from django.urls import reverse
from django.utils import timezone

from core.models import BnChar, BnText, ICON_CHOICES, ImageMixin, Ordered, Program, Project, SlugMixin


class DonationOption(Ordered):
    """A ready-made giving tile on the donate page (like 'Bidyanondo' style options)."""
    amount = models.DecimalField("Amount (৳)", max_digits=10, decimal_places=0)
    title = models.CharField(max_length=160, help_text="What this gift goes towards.")
    title_bn = BnChar("Title", 160)
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.SET_NULL, related_name="options")
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="options")
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="heart")

    class Meta(Ordered.Meta):
        verbose_name = "Donation option"

    def __str__(self):
        return f"৳{self.amount} — {self.title}"


class Campaign(SlugMixin, ImageMixin):
    """Crowdfunding: anyone can start a fundraiser; staff verify before it goes live."""
    CATEGORIES = [
        ("medical", "Medical treatment"), ("education", "Education"), ("disaster", "Flood & disaster relief"),
        ("disability", "Disability support"), ("livelihood", "Livelihood"), ("climate", "Climate & environment"),
        ("community", "Community project"), ("other", "Other"),
    ]
    STATUS = [("pending", "Waiting for verification"), ("live", "Live"), ("completed", "Goal reached / closed"),
              ("rejected", "Not approved")]
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    category = models.CharField(max_length=12, choices=CATEGORIES, default="other")
    story = models.TextField()
    story_bn = BnText("Story")
    goal = models.DecimalField("Goal (৳)", max_digits=12, decimal_places=0)
    deadline = models.DateField(null=True, blank=True)
    beneficiary = models.CharField("Who will receive the money", max_length=200)
    organizer_name = models.CharField(max_length=120)
    organizer_phone = models.CharField(max_length=30)
    organizer_email = models.EmailField(blank=True)
    organizer_relation = models.CharField("Relation to beneficiary", max_length=120, blank=True)
    proof = models.FileField("Supporting document", upload_to="campaign_proof/", blank=True,
                             help_text="Prescription, estimate, certificate… only staff can see it.")
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    is_bbf = models.BooleanField("Run by BBF itself", default=False)
    is_featured = models.BooleanField(default=False)
    verification_note = models.TextField("Staff verification note", blank=True,
                                         help_text="Shown publicly under 'Verified by BBF' when live.")
    verification_note_bn = BnText("Verification note")
    created = models.DateTimeField(auto_now_add=True)
    token = models.CharField(max_length=40, default="", editable=False)

    class Meta:
        ordering = ["-is_featured", "-created"]
        verbose_name = "Fundraiser"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(16)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("giving:campaign", args=[self.slug])

    def _paid(self):
        return self.donations.filter(status="paid")

    @property
    def raised(self):
        return self._paid().aggregate(t=Sum("amount"))["t"] or 0

    @property
    def supporters(self):
        return self._paid().count()

    @property
    def percent(self):
        return min(100, round(float(self.raised) * 100 / float(self.goal))) if self.goal else 0

    @property
    def days_left(self):
        if not self.deadline:
            return None
        return max(0, (self.deadline - timezone.localdate()).days)

    @property
    def is_open(self):
        return self.status == "live" and (self.deadline is None or self.deadline >= timezone.localdate())


def new_donation_id():
    stamp = timezone.localtime().strftime("%y%m")
    while True:
        code = f"BBF-{stamp}-{secrets.randbelow(900000) + 100000}"
        if not Donation.objects.filter(donation_id=code).exists():
            return code


class Donation(models.Model):
    STATUS = [("pending", "Waiting for payment"), ("paid", "Paid"), ("failed", "Failed"), ("cancelled", "Cancelled")]
    STAGES = [
        ("received", "Donation received"),
        ("allocated", "Allocated to a project"),
        ("in_use", "Activity under way"),
        ("reported", "Spending reported"),
        ("completed", "Project completed"),
    ]
    FREQ = [("once", "One-time"), ("monthly", "Monthly")]
    donation_id = models.CharField(max_length=24, unique=True, editable=False)
    tran_id = models.CharField(max_length=40, unique=True, editable=False)
    receipt_token = models.CharField(max_length=40, editable=False)
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    currency = models.CharField(max_length=3, default="BDT")
    frequency = models.CharField(max_length=8, choices=FREQ, default="once")
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.SET_NULL, related_name="donations")
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="donations")
    campaign = models.ForeignKey(Campaign, null=True, blank=True, on_delete=models.SET_NULL, related_name="donations")
    option = models.ForeignKey(DonationOption, null=True, blank=True, on_delete=models.SET_NULL)
    purpose = models.CharField(max_length=200, blank=True)
    name = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=60, default="Bangladesh")
    is_anonymous = models.BooleanField(default=True)
    show_on_wall = models.BooleanField("Show name on donor wall", default=False)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    stage = models.CharField("Tracking stage", max_length=10, choices=STAGES, default="received")
    stage_note = models.TextField("Note shown on the tracking page", blank=True)
    allocated_to = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL,
                                     related_name="allocated_donations", help_text="Project the money went to.")
    gateway = models.CharField(max_length=12, default="sslcommerz")
    val_id = models.CharField(max_length=80, blank=True)
    bank_tran_id = models.CharField(max_length=80, blank=True)
    card_type = models.CharField(max_length=60, blank=True)
    gateway_data = models.JSONField(default=dict, blank=True)
    created = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.donation_id} ৳{self.amount}"

    def save(self, *args, **kwargs):
        if not self.donation_id:
            self.donation_id = new_donation_id()
        if not self.tran_id:
            self.tran_id = f"{self.donation_id}-{secrets.token_hex(3)}".upper()
        if not self.receipt_token:
            self.receipt_token = secrets.token_urlsafe(16)
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        return "Anonymous" if self.is_anonymous or not self.name else self.name

    @property
    def target_label(self):
        if self.campaign:
            return self.campaign.title
        if self.project:
            return self.project.title
        if self.program:
            return self.program.title
        return self.purpose or "Where it is needed most"

    def get_receipt_url(self):
        return reverse("giving:receipt", args=[self.donation_id, self.receipt_token])

    @property
    def stage_index(self):
        keys = [k for k, _ in self.STAGES]
        return keys.index(self.stage) if self.stage in keys else 0


def giving_totals():
    paid = Donation.objects.filter(status="paid")
    agg = paid.aggregate(total=Sum("amount"), n=Count("id"))
    return {
        "total": agg["total"] or 0,
        "count": agg["n"] or 0,
        "allocated": paid.exclude(stage="received").aggregate(t=Sum("amount"))["t"] or 0,
        "reported": paid.filter(stage__in=["reported", "completed"]).aggregate(t=Sum("amount"))["t"] or 0,
    }
