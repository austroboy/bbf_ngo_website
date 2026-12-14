from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class ImageMixin(models.Model):
    """Uploaded image with an optional external URL as fallback."""

    image = models.ImageField(upload_to="uploads/%Y/%m/", blank=True)
    image_url = models.URLField(
        "External image URL", max_length=500, blank=True,
        help_text="Used only when no image is uploaded.",
    )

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
                            help_text="Leave empty to generate from the title.")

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


class SiteSettings(models.Model):
    name = models.CharField(max_length=120, default="Bright Bangladesh Forum")
    name_bn = models.CharField("Name in Bangla", max_length=120, default="ব্রাইট বাংলাদেশ ফোরাম")
    short_name = models.CharField(max_length=20, default="BBF")
    tagline = models.CharField(max_length=200, default="A peaceful, dignified Bangladesh — free from discrimination, violence and poverty.")
    logo = models.ImageField(upload_to="brand/", blank=True, help_text="Leave empty to use the built-in logo.")
    founded_year = models.PositiveIntegerField(default=2001)

    hero_title = models.CharField(max_length=200, default="A brighter Bangladesh, built one community at a time.")
    hero_text = models.TextField(default="Since 2001 we have worked beside women, children, fisher families, persons with disabilities and the urban poor of Chattogram — so they can claim their rights and shape their own futures.")
    hero_image = models.ImageField(upload_to="brand/", blank=True)
    hero_image_url = models.URLField(max_length=500, blank=True)

    about_short = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    mission = models.TextField(blank=True)

    address = models.TextField(blank=True)
    phone = models.CharField(max_length=120, blank=True)
    phone_alt = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True)
    email_alt = models.EmailField(blank=True)
    map_embed_url = models.URLField(max_length=1000, blank=True,
                                    help_text="Google Maps embed URL (src of the iframe).")
    office_hours = models.CharField(max_length=120, blank=True, default="Sunday – Thursday, 9:00 am – 5:00 pm")

    facebook = models.URLField(blank=True)
    youtube = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    twitter = models.URLField("X / Twitter", blank=True)

    donate_text = models.TextField(blank=True)
    bank_details = models.TextField(blank=True, help_text="Bank / mobile banking details shown on the Support page.")

    footer_text = models.CharField(max_length=255, blank=True)
    meta_description = models.CharField(max_length=300, blank=True)

    tagline_bn = models.CharField('Tagline (বাংলা)', max_length=300, blank=True)
    hero_title_bn = models.CharField('Hero title (বাংলা)', max_length=200, blank=True)
    hero_text_bn = models.TextField('Hero text (বাংলা)', blank=True)
    about_short_bn = models.TextField('About short (বাংলা)', blank=True)
    vision_bn = models.TextField('Vision (বাংলা)', blank=True)
    mission_bn = models.TextField('Mission (বাংলা)', blank=True)
    address_bn = models.TextField('Address (বাংলা)', blank=True)
    office_hours_bn = models.CharField('Office hours (বাংলা)', max_length=120, blank=True)
    donate_text_bn = models.TextField('Donate text (বাংলা)', blank=True)
    bank_details_bn = models.TextField('Bank details (বাংলা)', blank=True)
    footer_text_bn = models.CharField('Footer text (বাংলা)', max_length=255, blank=True)

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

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
        if self.hero_image:
            return self.hero_image.url
        return self.hero_image_url


class HeroSlide(ImageMixin, Ordered):
    title = models.CharField(max_length=200)
    caption = models.TextField(blank=True)
    link = models.CharField(max_length=300, blank=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    caption_bn = models.TextField('Caption (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Featured highlight"

    def __str__(self):
        return self.title


class Stat(Ordered):
    value = models.PositiveIntegerField()
    suffix = models.CharField(max_length=10, blank=True, help_text="e.g. + or k")
    label = models.CharField(max_length=120)

    label_bn = models.CharField('Label (বাংলা)', max_length=120, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Impact number"

    def __str__(self):
        return f"{self.value}{self.suffix} {self.label}"


class Strategy(Ordered):
    ICONS = [(i, i) for i in ["women", "child", "vote", "access", "health", "fish", "book", "home", "hand"]]
    title = models.CharField(max_length=200)
    icon = models.CharField(max_length=20, choices=ICONS, default="hand")
    summary = models.TextField()
    objectives = models.TextField(blank=True, help_text="One objective per line.")
    related_projects = models.TextField(blank=True, help_text="One project name per line.")

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    summary_bn = models.TextField('Summary (বাংলা)', blank=True)
    objectives_bn = models.TextField('Objectives (বাংলা)', blank=True)
    related_projects_bn = models.TextField('Related projects (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Strategic area"

    def __str__(self):
        return self.title

    def objective_list(self):
        return [x.strip() for x in self.objectives.splitlines() if x.strip()]

    def project_list(self):
        return [x.strip() for x in self.related_projects.splitlines() if x.strip()]


class CoreValue(Ordered):
    title = models.CharField(max_length=120)
    text = models.TextField(blank=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=120, blank=True)
    text_bn = models.TextField('Text (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Core value"

    def __str__(self):
        return self.title


class Registration(Ordered):
    authority = models.CharField(max_length=160)
    number = models.CharField(max_length=80)
    date = models.CharField(max_length=40, blank=True)

    authority_bn = models.CharField('Authority (বাংলা)', max_length=160, blank=True)
    date_bn = models.CharField('Date (বাংলা)', max_length=40, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Legal registration"

    def __str__(self):
        return f"{self.authority} — {self.number}"


class Milestone(Ordered):
    year = models.CharField(max_length=10)
    title = models.CharField(max_length=200)
    text = models.TextField(blank=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    text_bn = models.TextField('Text (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "History milestone"

    def __str__(self):
        return f"{self.year} {self.title}"


class TeamMember(ImageMixin, Ordered):
    GROUPS = [
        ("executive", "Executive Council"),
        ("general", "General Council"),
        ("management", "Senior Management"),
        ("staff", "Staff"),
        ("advisor", "Advisor"),
    ]
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120)
    group = models.CharField(max_length=20, choices=GROUPS, default="executive")
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)

    name_bn = models.CharField('Name (বাংলা)', max_length=120, blank=True)
    designation_bn = models.CharField('Designation (বাংলা)', max_length=120, blank=True)
    bio_bn = models.TextField('Bio (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Team member"

    def __str__(self):
        return self.name

    @property
    def initials(self):
        return "".join(p[0] for p in self.name.split()[:2]).upper()


class Testimonial(ImageMixin, Ordered):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=160, blank=True)
    quote = models.TextField()

    name_bn = models.CharField('Name (বাংলা)', max_length=120, blank=True)
    role_bn = models.CharField('Role (বাংলা)', max_length=160, blank=True)
    quote_bn = models.TextField('Quote (বাংলা)', blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Voice / testimonial"

    def __str__(self):
        return self.name


class Partner(ImageMixin, Ordered):
    KINDS = [("donor", "Donor"), ("partner", "Partner"), ("network", "Network")]
    name = models.CharField(max_length=160)
    website = models.URLField(blank=True)
    kind = models.CharField(max_length=10, choices=KINDS, default="donor")

    name_bn = models.CharField('Name (বাংলা)', max_length=160, blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Donor / partner"

    def __str__(self):
        return self.name


class Page(SlugMixin, ImageMixin):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    body = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=False)
    MENUS = [
        ("", "Not in the main menu"),
        ("about", "About"),
        ("work", "Our work"),
        ("involve", "Get involved"),
        ("media", "Media"),
        ("resources", "Resources"),
    ]
    menu = models.CharField("Show in menu", max_length=12, choices=MENUS, blank=True, default="",
                            help_text="Pick a top menu and the page appears in its dropdown.")
    icon = models.CharField(max_length=20, default="file", choices=[(i, i) for i in [
        "file", "heart", "shield", "users", "book", "globe", "handshake", "star", "flag", "leaf", "mail", "chart"]])
    order = models.PositiveIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)

    title_bn = models.CharField('Title (বাংলা)', max_length=200, blank=True)
    subtitle_bn = models.CharField('Subtitle (বাংলা)', max_length=300, blank=True)
    body_bn = models.TextField('Body (বাংলা)', blank=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Custom page"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:page", args=[self.slug])


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Contact message"

    def __str__(self):
        return f"{self.name}: {self.subject}"


class VolunteerApplication(models.Model):
    INTERESTS = [
        ("field", "Field work with communities"),
        ("teaching", "Teaching & child programs"),
        ("research", "Research & documentation"),
        ("media", "Photography, video & media"),
        ("other", "Something else"),
    ]
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    interest = models.CharField(max_length=20, choices=INTERESTS, default="field")
    message = models.TextField(blank=True)
    is_reviewed = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Volunteer application"

    def __str__(self):
        return self.name


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.email


class FAQ(Ordered):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    question_bn = models.CharField("Question (বাংলা)", max_length=255, blank=True)
    answer_bn = models.TextField("Answer (বাংলা)", blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class WorkArea(ImageMixin, Ordered):
    name = models.CharField(max_length=160)
    district = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    projects = models.TextField(blank=True, help_text="One project name per line.")
    name_bn = models.CharField("Name (বাংলা)", max_length=160, blank=True)
    district_bn = models.CharField("District (বাংলা)", max_length=120, blank=True)
    description_bn = models.TextField("Description (বাংলা)", blank=True)
    projects_bn = models.TextField("Projects (বাংলা)", blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Working area"

    def __str__(self):
        return self.name


class Publication(ImageMixin, Ordered):
    KINDS = [
        ("annual", "Annual report"),
        ("audit", "Audit report"),
        ("research", "Research & study"),
        ("policy", "Policy"),
        ("newsletter", "Newsletter"),
        ("other", "Other document"),
    ]
    title = models.CharField(max_length=255)
    kind = models.CharField(max_length=12, choices=KINDS, default="annual")
    year = models.PositiveIntegerField(null=True, blank=True)
    summary = models.TextField(blank=True)
    file = models.FileField(upload_to="publications/", blank=True, help_text="PDF or document to download.")
    link = models.URLField(blank=True, help_text="Or an external link.")
    title_bn = models.CharField("Title (বাংলা)", max_length=255, blank=True)
    summary_bn = models.TextField("Summary (বাংলা)", blank=True)

    class Meta(Ordered.Meta):
        ordering = ["order", "-year", "id"]
        verbose_name = "Report / publication"

    def __str__(self):
        return self.title

    @property
    def url(self):
        if self.file:
            return self.file.url
        return self.link
