from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


def BnChar(label, n=255):
    return models.CharField(f"{label} (বাংলা)", max_length=n, blank=True)


def BnText(label):
    return models.TextField(f"{label} (বাংলা)", blank=True)


ICON_CHOICES = [(i, i) for i in [
    "child", "women", "access", "health", "hand", "vote", "sun", "leaf", "book", "home", "heart", "users",
    "shield", "globe", "handshake", "star", "flag", "chart", "fish", "drop", "bolt", "school", "gift", "file"]]


class ImageMixin(models.Model):
    image = models.ImageField(upload_to="uploads/%Y/%m/", blank=True)
    image_url = models.URLField("External image URL", max_length=500, blank=True,
                                help_text="Used only when no image is uploaded.")

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        from .images import optimize_field
        optimize_field(self.image)
        super().save(*args, **kwargs)

    @property
    def img_src(self):
        if self.image:
            try:
                return self.image.url
            except ValueError:
                pass
        return self.image_url or ""


class Ordered(models.Model):
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers show first.")
    is_active = models.BooleanField("Visible on site", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class SlugMixin(models.Model):
    slug = models.SlugField(max_length=220, unique=True, blank=True,
                            help_text="Leave empty to make it from the title.")

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(getattr(self, "title", "") or getattr(self, "name", ""))[:200] or "item"
            slug, n = base, 2
            while type(self).objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)


# ---------------------------------------------------------------- Site
class SiteSettings(models.Model):
    name = models.CharField(max_length=120, default="Bright Bangladesh Forum")
    name_bn = models.CharField("Name (বাংলা)", max_length=120, default="ব্রাইট বাংলাদেশ ফোরাম")
    short_name = models.CharField(max_length=20, default="BBF")
    tagline = models.CharField(max_length=255, default="Trust. Transparency. Transformation.")
    tagline_bn = BnChar("Tagline")
    hero_title = models.CharField(max_length=200, default="Together, we build a Bangladesh full of possibility.")
    hero_title_bn = BnChar("Hero title", 200)
    hero_text = models.TextField(default="See our work, know the change, and join in. Every taka is tracked and reported.")
    hero_text_bn = BnText("Hero text")
    hero_image = models.ImageField(upload_to="brand/", blank=True)
    hero_image_url = models.URLField(max_length=500, blank=True)
    founded_year = models.PositiveIntegerField(default=2001)
    about = models.TextField(blank=True)
    about_bn = BnText("About")
    vision = models.TextField(blank=True)
    vision_bn = BnText("Vision")
    mission = models.TextField(blank=True)
    mission_bn = BnText("Mission")
    address = models.TextField(blank=True)
    address_bn = BnText("Address")
    phone = models.CharField(max_length=60, blank=True)
    phone_alt = models.CharField(max_length=60, blank=True)
    whatsapp = models.CharField(max_length=30, blank=True, help_text="Number with country code, e.g. 8801XXXXXXXXX")
    email = models.EmailField(blank=True)
    office_hours = models.CharField(max_length=120, blank=True)
    office_hours_bn = BnChar("Office hours", 120)
    map_embed_url = models.URLField(max_length=1000, blank=True)
    facebook = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    bank_details = models.TextField(blank=True, help_text="Shown on the donate page as an alternative to online payment.")
    bank_details_bn = BnText("Bank details")
    donation_note = models.TextField(blank=True, help_text="Short promise shown next to the donate button.")
    donation_note_bn = BnText("Donation note")
    footer_text = models.CharField(max_length=255, blank=True)
    footer_text_bn = BnChar("Footer text")

    class Meta:
        verbose_name = verbose_name_plural = "Site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        from .images import optimize_field
        optimize_field(self.hero_image)
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def hero_src(self):
        return self.hero_image.url if self.hero_image else self.hero_image_url


class Integration(models.Model):
    """Keys for outside services. Values in .env always win over these."""
    gemini_api_key = models.CharField("Gemini API key", max_length=200, blank=True,
                                      help_text="Free key from https://aistudio.google.com/apikey — powers ALOK.")
    gemini_model = models.CharField(max_length=60, blank=True, help_text="Leave empty for gemini-2.5-flash.")
    alok_enabled = models.BooleanField("Show ALOK on the website", default=True)
    sslcommerz_store_id = models.CharField("SSLCommerz store ID", max_length=120, blank=True)
    sslcommerz_store_password = models.CharField("SSLCommerz store password", max_length=200, blank=True)
    sslcommerz_sandbox = models.BooleanField("SSLCommerz sandbox (test) mode", default=True)
    smtp_host = models.CharField("SMTP host", max_length=200, blank=True, help_text="e.g. smtp.gmail.com")
    smtp_port = models.PositiveIntegerField("SMTP port", default=587)
    smtp_user = models.CharField("SMTP username", max_length=200, blank=True)
    smtp_password = models.CharField("SMTP password / app password", max_length=200, blank=True)
    smtp_use_tls = models.BooleanField("Use TLS", default=True)
    from_email = models.CharField("From address", max_length=200, blank=True,
                                  help_text='e.g. Bright Bangladesh Forum <info@brightbangladeshforum.org>')
    notify_email = models.EmailField("Send staff alerts to", blank=True,
                                     help_text="New donations, fundraisers, feedback and messages are reported here.")

    class Meta:
        verbose_name = verbose_name_plural = "Integrations (keys)"

    def __str__(self):
        return "Integrations"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    # resolved values (.env first)
    @property
    def gemini_key(self):
        return settings.GEMINI_API_KEY or self.gemini_api_key

    @property
    def model(self):
        return self.gemini_model or settings.GEMINI_MODEL or "gemini-2.5-flash"

    @property
    def ssl_store(self):
        return settings.SSLCOMMERZ_STORE_ID or self.sslcommerz_store_id

    @property
    def ssl_password(self):
        return settings.SSLCOMMERZ_STORE_PASSWORD or self.sslcommerz_store_password

    @property
    def ssl_sandbox(self):
        if settings.SSLCOMMERZ_STORE_ID:
            return settings.SSLCOMMERZ_SANDBOX
        return self.sslcommerz_sandbox

    @property
    def payments_live(self):
        return bool(self.ssl_store and self.ssl_password)


# ---------------------------------------------------------------- Programs & projects
class Program(SlugMixin, ImageMixin, Ordered):
    STATUS = [("active", "Active"), ("new", "New focus"), ("planned", "Planned — seeking partners")]
    title = models.CharField(max_length=160)
    title_bn = BnChar("Title", 160)
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="heart")
    color = models.CharField(max_length=20, default="green",
                             choices=[(c, c) for c in ["green", "sun", "sky", "coral", "lilac", "teal"]])
    status = models.CharField(max_length=10, choices=STATUS, default="active")
    summary = models.TextField()
    summary_bn = BnText("Summary")
    body = models.TextField(blank=True)
    body_bn = BnText("Body")
    who = models.CharField("Who it serves", max_length=200, blank=True)
    who_bn = BnChar("Who it serves", 200)

    class Meta(Ordered.Meta):
        verbose_name = "Program"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:program", args=[self.slug])


class Project(SlugMixin, ImageMixin):
    STATUS = [("ongoing", "Ongoing"), ("completed", "Completed"), ("proposed", "Proposed — seeking funding")]
    GROUPS = [("children", "Children"), ("women", "Women"), ("youth", "Youth"), ("disability", "Persons with disabilities"),
              ("community", "Whole community")]
    program = models.ForeignKey(Program, null=True, blank=True, on_delete=models.SET_NULL, related_name="projects")
    title = models.CharField(max_length=255)
    title_bn = BnChar("Title")
    short_name = models.CharField(max_length=40, blank=True, help_text="Acronym, e.g. DIPASI")
    status = models.CharField(max_length=10, choices=STATUS, default="ongoing")
    main_group = models.CharField("Main group served", max_length=12, choices=GROUPS, default="community")
    summary = models.TextField()
    summary_bn = BnText("Summary")
    body = models.TextField("Background / problem", blank=True)
    body_bn = BnText("Background / problem")
    objectives = models.TextField(blank=True, help_text="One per line.")
    objectives_bn = BnText("Objectives")
    activities = models.TextField(blank=True, help_text="One per line.")
    activities_bn = BnText("Activities")
    results = models.TextField(blank=True, help_text="One per line. Only verified results.")
    results_bn = BnText("Results")
    funder = models.CharField("Donor / funded by", max_length=300, blank=True)
    funder_bn = BnChar("Donor", 300)
    location = models.CharField(max_length=300, blank=True)
    location_bn = BnChar("Location", 300)
    beneficiaries = models.CharField("Target group", max_length=200, blank=True)
    beneficiaries_bn = BnChar("Target group", 200)
    beneficiary_count = models.PositiveIntegerField(null=True, blank=True, help_text="Used in impact totals.")
    start_label = models.CharField("Start", max_length=40, blank=True)
    end_label = models.CharField("End", max_length=40, blank=True)
    start_year = models.PositiveIntegerField(null=True, blank=True)
    budget = models.DecimalField("Total budget (৳)", max_digits=14, decimal_places=0, null=True, blank=True)
    budget_is_indicative = models.BooleanField("Budget is indicative / not final", default=False)
    accepts_donations = models.BooleanField("Accept online donations for this project", default=False)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "-start_year", "title"]

    def __str__(self):
        return self.short_name or self.title

    def get_absolute_url(self):
        return reverse("core:project", args=[self.slug])

    @property
    def raised(self):
        from giving.models import Donation
        return Donation.objects.filter(project=self, status="paid").aggregate(t=models.Sum("amount"))["t"] or 0

    @property
    def percent(self):
        if not self.budget:
            return 0
        return min(100, round(float(self.raised) * 100 / float(self.budget)))

    @property
    def gap(self):
        if not self.budget:
            return None
        return max(0, self.budget - self.raised)


class ProjectUpdate(ImageMixin):
    """Project journey: what was done, when, and what it cost."""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="updates")
    date = models.DateField(default=timezone.localdate)
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    text = models.TextField(blank=True)
    text_bn = BnText("Text")
    amount_spent = models.DecimalField("Amount spent (৳)", max_digits=14, decimal_places=0, null=True, blank=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name = "Project update"

    def __str__(self):
        return f"{self.project} — {self.title}"


class ProjectPhoto(ImageMixin):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="photos")
    caption = models.CharField(max_length=200, blank=True)
    caption_bn = BnChar("Caption", 200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]


# ---------------------------------------------------------------- People & voices
class Voice(ImageMixin, Ordered):
    GROUPS = [("child", "Child"), ("women", "Women"), ("youth", "Youth"), ("disability", "Disability")]
    group = models.CharField(max_length=12, choices=GROUPS)
    name = models.CharField("Name (first name is enough)", max_length=80)
    name_bn = BnChar("Name", 80)
    age = models.PositiveIntegerField(null=True, blank=True)
    location = models.CharField(max_length=120, blank=True)
    location_bn = BnChar("Location", 120)
    quote = models.TextField()
    quote_bn = BnText("Quote")
    story = models.TextField(blank=True)
    story_bn = BnText("Story")
    video_url = models.URLField("YouTube link", blank=True)
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="voices")
    consent = models.BooleanField("Consent recorded (for children: guardian consent)", default=False)
    submitted_by_public = models.BooleanField(default=False, editable=False)
    contact = models.CharField(max_length=120, blank=True, help_text="Not shown publicly.")

    class Meta(Ordered.Meta):
        verbose_name = "Voice"

    def __str__(self):
        return f"{self.get_group_display()}: {self.name}"


class TeamMember(ImageMixin, Ordered):
    GROUPS = [("board", "Executive Council"), ("management", "Management"), ("staff", "Staff"), ("advisor", "Advisor")]
    name = models.CharField(max_length=120)
    name_bn = BnChar("Name", 120)
    designation = models.CharField(max_length=120)
    designation_bn = BnChar("Designation", 120)
    group = models.CharField(max_length=12, choices=GROUPS, default="board")
    bio = models.TextField(blank=True)
    bio_bn = BnText("Bio")

    class Meta(Ordered.Meta):
        verbose_name = "Team member"

    def __str__(self):
        return self.name


class Partner(ImageMixin, Ordered):
    KINDS = [("donor", "Donor"), ("partner", "Implementing partner"), ("network", "Network"), ("government", "Government")]
    name = models.CharField(max_length=160)
    name_bn = BnChar("Name", 160)
    website = models.URLField(blank=True)
    kind = models.CharField(max_length=12, choices=KINDS, default="donor")

    class Meta(Ordered.Meta):
        verbose_name = "Donor / partner"

    def __str__(self):
        return self.name


# ---------------------------------------------------------------- Organisation facts
class CoreValue(Ordered):
    title = models.CharField(max_length=120)
    title_bn = BnChar("Title", 120)
    text = models.TextField(blank=True)
    text_bn = BnText("Text")

    def __str__(self):
        return self.title


class Registration(Ordered):
    authority = models.CharField(max_length=160)
    authority_bn = BnChar("Authority", 160)
    number = models.CharField(max_length=80)
    date = models.CharField(max_length=40, blank=True)
    date_bn = BnChar("Date", 40)
    certificate = models.FileField(upload_to="documents/", blank=True)

    def __str__(self):
        return f"{self.authority} — {self.number}"


class Milestone(Ordered):
    STATUS = [("done", "Done"), ("next", "Next / planned")]
    year = models.CharField(max_length=10)
    status = models.CharField(max_length=5, choices=STATUS, default="done")
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    text = models.TextField(blank=True)
    text_bn = BnText("Text")

    def __str__(self):
        return f"{self.year} {self.title}"


class WorkArea(ImageMixin, Ordered):
    name = models.CharField(max_length=160)
    name_bn = BnChar("Name", 160)
    district = models.CharField(max_length=120, blank=True)
    district_bn = BnChar("District", 120)
    description = models.TextField(blank=True)
    description_bn = BnText("Description")
    projects = models.TextField(blank=True, help_text="One project name per line.")
    projects_bn = BnText("Projects")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Working area"

    def __str__(self):
        return self.name


class FAQ(Ordered):
    question = models.CharField(max_length=255)
    question_bn = BnChar("Question")
    answer = models.TextField()
    answer_bn = BnText("Answer")

    class Meta(Ordered.Meta):
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class Publication(ImageMixin, Ordered):
    KINDS = [
        ("annual", "Annual report"), ("audit", "Audit report"), ("financial", "Financial statement"),
        ("registration", "Registration document"), ("profile", "Organisational profile"),
        ("strategy", "Strategic plan"), ("policy", "Policy"), ("research", "Research & case study"),
        ("training", "Training material"), ("brief", "Policy brief"), ("other", "Other"),
    ]
    ACCESS = [("public", "Public — anyone can download"), ("request", "On request — visitors ask, staff approve")]
    title = models.CharField(max_length=255)
    title_bn = BnChar("Title")
    kind = models.CharField(max_length=14, choices=KINDS, default="annual")
    year = models.PositiveIntegerField(null=True, blank=True)
    summary = models.TextField(blank=True)
    summary_bn = BnText("Summary")
    file = models.FileField(upload_to="documents/", blank=True)
    link = models.URLField(blank=True)
    access = models.CharField(max_length=8, choices=ACCESS, default="public")

    class Meta(Ordered.Meta):
        ordering = ["order", "-year", "id"]
        verbose_name = "Document / publication"

    def __str__(self):
        return self.title

    @property
    def url(self):
        if self.access != "public":
            return ""
        if self.file:
            return self.file.url
        return self.link


class FinancialYear(Ordered):
    label = models.CharField("Financial year", max_length=20, help_text="e.g. 2025-26")
    income = models.DecimalField("Total income (৳)", max_digits=14, decimal_places=0)
    expenditure = models.DecimalField("Total expenditure (৳)", max_digits=14, decimal_places=0)
    program_spend = models.DecimalField("Spent on programs (৳)", max_digits=14, decimal_places=0, null=True, blank=True)
    admin_spend = models.DecimalField("Management & admin (৳)", max_digits=14, decimal_places=0, null=True, blank=True)
    fundraising_spend = models.DecimalField("Fundraising (৳)", max_digits=14, decimal_places=0, null=True, blank=True)
    audited = models.BooleanField("Figures are from audited statements", default=False)
    source = models.ForeignKey(Publication, null=True, blank=True, on_delete=models.SET_NULL,
                               help_text="The audit or financial statement these numbers come from.")
    note = models.CharField(max_length=255, blank=True)

    class Meta(Ordered.Meta):
        ordering = ["-label"]
        verbose_name = "Financial year summary"

    def __str__(self):
        return self.label

    @property
    def balance(self):
        return self.income - self.expenditure

    def pct(self, field):
        v = getattr(self, field)
        if not v or not self.expenditure:
            return 0
        return round(float(v) * 100 / float(self.expenditure))

    @property
    def program_pct(self):
        return self.pct("program_spend")

    @property
    def admin_pct(self):
        return self.pct("admin_spend")

    @property
    def fundraising_pct(self):
        return self.pct("fundraising_spend")


# ---------------------------------------------------------------- News & media
class Post(SlugMixin, ImageMixin):
    KINDS = [("news", "News"), ("update", "Project update"), ("story", "Community story"),
             ("event", "Event & training"), ("press", "Media coverage")]
    title = models.CharField(max_length=255)
    title_bn = BnChar("Title")
    kind = models.CharField(max_length=10, choices=KINDS, default="news")
    project = models.ForeignKey(Project, null=True, blank=True, on_delete=models.SET_NULL, related_name="posts")
    excerpt = models.TextField(blank=True)
    excerpt_bn = BnText("Excerpt")
    body = models.TextField(blank=True)
    body_bn = BnText("Body")
    place = models.CharField(max_length=160, blank=True)
    place_bn = BnChar("Place", 160)
    published = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)
    email_subscribers = models.BooleanField("Email this to newsletter subscribers when published", default=True)
    emailed_at = models.DateTimeField(null=True, blank=True, editable=False)
    emailed_count = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        ordering = ["-published"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:post", args=[self.slug])

    def save(self, *args, **kwargs):
        # A stale copy must never clear the "already emailed" mark (that would email subscribers twice).
        if self.pk and not self.emailed_at and not kwargs.get("update_fields"):
            sent = type(self).objects.filter(pk=self.pk).values_list("emailed_at", "emailed_count").first()
            if sent and sent[0]:
                self.emailed_at, self.emailed_count = sent
        super().save(*args, **kwargs)


class Album(SlugMixin, ImageMixin):
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    description = models.TextField(blank=True)
    description_bn = BnText("Description")
    date = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-date"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:album", args=[self.slug])

    @property
    def cover(self):
        if self.img_src:
            return self.img_src
        first = self.photos.first()
        return first.img_src if first else ""


class Photo(ImageMixin):
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name="photos")
    caption = models.CharField(max_length=200, blank=True)
    caption_bn = BnChar("Caption", 200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]


class Video(Ordered):
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    url = models.URLField("YouTube link")

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        import re
        m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", self.url or "")
        return m.group(1) if m else ""


class Opportunity(SlugMixin):
    KINDS = [("job", "Job"), ("internship", "Internship"), ("volunteer", "Volunteer role"), ("tender", "Tender")]
    title = models.CharField(max_length=255)
    title_bn = BnChar("Title")
    kind = models.CharField(max_length=12, choices=KINDS, default="job")
    location = models.CharField(max_length=160, default="Chattogram")
    summary = models.TextField(blank=True)
    summary_bn = BnText("Summary")
    body = models.TextField(blank=True)
    body_bn = BnText("Body")
    attachment = models.FileField(upload_to="documents/", blank=True)
    deadline = models.DateField(null=True, blank=True)
    accept_online = models.BooleanField("Accept online applications (CV upload)", default=True)
    published = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["-published"]
        verbose_name_plural = "Opportunities"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:opportunity", args=[self.slug])

    @property
    def is_open(self):
        return self.deadline is None or self.deadline >= timezone.localdate()


class Page(SlugMixin, ImageMixin):
    MENUS = [("", "Not in a menu"), ("about", "About"), ("work", "Our work"), ("trust", "Transparency"),
             ("involve", "Get involved"), ("media", "News & media")]
    title = models.CharField(max_length=200)
    title_bn = BnChar("Title", 200)
    subtitle = models.CharField(max_length=300, blank=True)
    subtitle_bn = BnChar("Subtitle", 300)
    body = models.TextField(blank=True)
    body_bn = BnText("Body")
    menu = models.CharField("Show in menu", max_length=10, choices=MENUS, blank=True, default="")
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="file")
    show_in_footer = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Custom page"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:page", args=[self.slug])
