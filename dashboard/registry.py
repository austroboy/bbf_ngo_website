"""Every content type the dashboard manages is declared here.

To manage a new model from the dashboard, add one Section to SECTIONS.
Access: superusers see everything; other staff see a section when their role (Django group)
has the model's "change" permission. Roles are created by `python manage.py seed_bbf`.
"""
from alok.models import ChatLog, KnowledgeNote
from core.models import (FAQ, Album, CoreValue, FinancialYear, Integration, Milestone, Opportunity, Page, Partner,
                         Photo, Post, Program, Project, ProjectPhoto, ProjectUpdate, Publication, Registration,
                         SiteSettings, TeamMember, Video, Voice, WorkArea)
from dashboard.models import ActivityLog
from engage.models import ContactMessage, DocumentRequest, Feedback, JobApplication, Subscriber, VolunteerApplication
from giving.models import Campaign, Donation, DonationOption


class Section:
    def __init__(self, key, model, label, group, icon, list_display, search=(), filters=(), exclude=(), rich=(),
                 photos=None, inbox=False, flag=None, singleton=False, can_add=True, export=False, help="",
                 fields=None, readonly=(), superuser_only=False, can_delete=True, label_bn=""):
        self.key, self.model, self.label, self.group, self.icon = key, model, label, group, icon
        self.list_display, self.search, self.filters = list_display, search, filters
        self.exclude, self.rich, self.photos = exclude, rich, photos
        self.inbox, self.flag, self.singleton = inbox, flag, singleton
        self.can_add = can_add and not inbox and not singleton
        self.export, self.help, self.fields, self.readonly = export, help, fields, readonly
        self.superuser_only, self.can_delete, self.label_bn = superuser_only, can_delete and not singleton, label_bn

    @property
    def singular(self):
        return self.model._meta.verbose_name

    @property
    def perm(self):
        m = self.model._meta
        return f"{m.app_label}.change_{m.model_name}"

    def allowed(self, user):
        if user.is_superuser:
            return True
        if self.superuser_only:
            return False
        return user.has_perm(self.perm)

    def field_label(self, name):
        try:
            return self.model._meta.get_field(name).verbose_name
        except Exception:
            return name.replace("_", " ")


S = Section
SECTIONS = [
    # Giving
    S("donations", Donation, "Donations", "Giving", "heart",
      ["donation_id", "amount", "display_name", "target_label", "status", "stage", "created"],
      search=["donation_id", "tran_id", "name", "email", "phone"], filters=["status", "stage", "frequency", "program", "project"],
      fields=["stage", "stage_note", "allocated_to", "show_on_wall"],
      readonly=["donation_id", "amount", "currency", "frequency", "status", "target_label", "purpose", "name", "email",
                "phone", "country", "is_anonymous", "message", "gateway", "card_type", "tran_id", "val_id",
                "bank_tran_id", "created", "paid_at"],
      can_add=False, can_delete=False, export=True, label_bn="অনুদান",
      help="Online donations. Payment details come from SSLCommerz and cannot be edited. Update the stage so donors can track how their gift is used."),
    S("fundraisers", Campaign, "Fundraisers", "Giving", "gift",
      ["title", "goal", "status", "organizer_name", "organizer_phone", "created"],
      search=["title", "organizer_name", "organizer_phone", "beneficiary"], filters=["status", "category", "is_bbf"],
      exclude=["token", "created"], rich=["story"], label_bn="ফান্ডরেইজার",
      help="Public fundraisers. New ones arrive as Pending — check the proof, call the organiser, then set Status to Live."),
    S("options", DonationOption, "Donation amounts", "Giving", "wallet", ["amount", "title", "program", "order", "is_active"],
      help="The amount tiles on the Donate page. Write honestly: 'Towards…' when an amount is a contribution."),
    S("finance", FinancialYear, "Financial summaries", "Giving", "chart",
      ["label", "income", "expenditure", "audited", "is_active"],
      help="Yearly income and spending, shown on the Transparency page. Link the audit report from Documents."),
    # Work
    S("programs", Program, "Programs", "Our work", "compass", ["title", "status", "order", "is_active"], search=["title"],
      rich=["body"], exclude=["slug"]),
    S("projects", Project, "Projects", "Our work", "folder",
      ["title", "program", "status", "main_group", "start_year", "is_published"],
      search=["title", "short_name", "summary", "funder"], filters=["status", "program", "main_group", "is_published"],
      rich=["body"], photos=(ProjectPhoto, "project"), exclude=["created", "slug"], label_bn="প্রকল্প",
      help="Ongoing, completed and proposed projects. Add photos after saving."),
    S("updates", ProjectUpdate, "Project updates", "Our work", "track", ["date", "title", "project", "amount_spent"],
      search=["title", "text"], filters=["project"], label_bn="প্রকল্পের আপডেট",
      help="Short progress notes on the project's journey timeline: what was done, and money spent."),
    S("voices", Voice, "Voices", "Our work", "quote", ["name", "group", "location", "submitted_by_public", "is_active"],
      search=["name", "quote"], filters=["group", "is_active", "submitted_by_public"], label_bn="কণ্ঠস্বর",
      help="Real words from children, women, youth and persons with disabilities — only with consent. Public submissions arrive hidden."),
    S("areas", WorkArea, "Working areas (map)", "Our work", "map", ["name", "district", "latitude", "longitude", "is_active"],
      search=["name"], help="Each area with latitude/longitude appears on the impact map."),
    S("milestones", Milestone, "Journey: done & next", "Our work", "flag", ["year", "title", "status", "order", "is_active"],
      filters=["status"]),
    # Content
    S("posts", Post, "News & stories", "Content", "news", ["title", "kind", "published", "is_published", "emailed_count"],
      search=["title", "excerpt", "body"], filters=["kind", "is_published"], rich=["body"],
      exclude=["slug", "emailed_at", "emailed_count"], label_bn="খবর",
      help="When a post is published with 'Email subscribers' ticked, it is emailed to every subscriber once."),
    S("albums", Album, "Photo albums", "Content", "image", ["title", "date", "is_published"], search=["title"],
      photos=(Photo, "album"), exclude=["slug"], label_bn="ছবি", help="Create the album, then drop many photos at once."),
    S("videos", Video, "Videos", "Content", "play", ["title", "url", "is_active"], search=["title"]),
    S("pages", Page, "Custom pages", "Content", "file", ["title", "slug", "menu", "show_in_footer", "is_published"],
      search=["title", "body"], rich=["body"], exclude=["updated"], filters=["menu", "is_published"],
      help="Any new page (policy, campaign, programme). Choose which top menu shows it. URL: /p/<slug>/."),
    S("documents", Publication, "Documents & reports", "Content", "book", ["title", "kind", "year", "access", "is_active"],
      search=["title"], filters=["kind", "access"],
      help="Annual reports, audits, policies, research. 'On request' documents are emailed after you approve a request."),
    S("faqs", FAQ, "Questions & answers", "Content", "info", ["question", "order", "is_active"], search=["question", "answer"],
      help="Also used by ALOK to answer visitors."),
    # About
    S("partners", Partner, "Donors & partners", "About", "handshake", ["name", "kind", "order", "is_active"],
      search=["name"], filters=["kind"]),
    S("team", TeamMember, "Team & board", "About", "users", ["name", "designation", "group", "order", "is_active"],
      search=["name", "designation"], filters=["group"]),
    S("values", CoreValue, "Core values", "About", "heart", ["title", "order", "is_active"]),
    S("registrations", Registration, "Legal registrations", "About", "verified", ["authority", "number", "date", "is_active"]),
    S("careers", Opportunity, "Jobs & internships", "About", "briefcase", ["title", "kind", "deadline", "is_published"],
      search=["title"], filters=["kind", "is_published"], rich=["body"], exclude=["slug"]),
    # Inbox
    S("messages", ContactMessage, "Messages & proposals", "Inbox", "mail",
      ["name", "kind", "subject", "email", "created", "is_read"], search=["name", "email", "subject", "message", "organisation"],
      filters=["kind", "is_read"], inbox=True, flag="is_read", export=True, label_bn="বার্তা"),
    S("feedback", Feedback, "Feedback & complaints", "Inbox", "shield",
      ["reference", "category", "status", "created"], search=["reference", "message"], filters=["category", "status"],
      fields=["status", "response"], readonly=["reference", "category", "message", "anonymous", "name", "contact", "created"],
      can_add=False, export=True, label_bn="অভিযোগ",
      help="Write a response — the person sees it when they check their reference number."),
    S("docrequests", DocumentRequest, "Document requests", "Inbox", "lock", ["name", "organisation", "document", "is_approved", "created"],
      search=["name", "email", "organisation"], filters=["is_approved"], fields=["is_approved"],
      readonly=["document", "name", "organisation", "email", "purpose", "created"], can_add=False,
      help="Tick Approved and save: the document link is emailed to the person."),
    S("volunteers", VolunteerApplication, "Volunteers", "Inbox", "hand", ["name", "interest", "phone", "created", "is_reviewed"],
      search=["name", "email", "phone"], filters=["interest", "is_reviewed"], inbox=True, flag="is_reviewed", export=True),
    S("applications", JobApplication, "CVs & applications", "Inbox", "file", ["name", "opportunity", "email", "created", "is_reviewed"],
      search=["name", "email"], filters=["opportunity", "is_reviewed"], inbox=True, flag="is_reviewed", export=True),
    S("subscribers", Subscriber, "Email subscribers", "Inbox", "at", ["email", "name", "lang", "is_active", "created"],
      search=["email", "name"], filters=["is_active", "lang"], exclude=["token"], export=True),
    # ALOK
    S("alok", KnowledgeNote, "ALOK knowledge", "ALOK assistant", "sparkle", ["title", "is_active", "updated"],
      search=["title", "content"],
      help="Extra facts ALOK should know (beyond what is already on the site). Keep each note short and factual."),
    S("chats", ChatLog, "ALOK conversations", "ALOK assistant", "eye", ["question", "source", "lang", "created"],
      search=["question", "answer"], filters=["source", "lang"], inbox=True, export=True,
      help="What visitors asked ALOK. Use it to add missing answers to Q&A or knowledge notes."),
    # Settings
    S("settings", SiteSettings, "Site settings", "Settings", "settings", ["name"], singleton=True, superuser_only=False),
    S("integrations", Integration, "Integrations & keys", "Settings", "lock", ["gemini_model"], singleton=True,
      superuser_only=True, help="Gemini (ALOK), SSLCommerz (payments) and SMTP (email). Values in the server .env file take priority."),
    S("activity", ActivityLog, "Activity log", "Settings", "clock", ["created", "user", "action", "section", "object_repr"],
      search=["object_repr", "section"], filters=["action"], inbox=True, superuser_only=True, can_delete=False),
]

BY_KEY = {s.key: s for s in SECTIONS}


def grouped(user):
    groups = []
    for s in SECTIONS:
        if not s.allowed(user):
            continue
        if not groups or groups[-1][0] != s.group:
            groups.append((s.group, []))
        groups[-1][1].append(s)
    return groups


# Roles → sections they can manage (used by seed_bbf to build Django groups)
ROLES = {
    "Communication": ["posts", "albums", "videos", "pages", "faqs", "voices", "subscribers", "partners", "alok", "chats", "messages"],
    "Program": ["programs", "projects", "updates", "voices", "areas", "milestones", "posts", "albums"],
    "Finance": ["donations", "fundraisers", "options", "finance", "documents", "docrequests"],
    "HR": ["careers", "applications", "volunteers", "team"],
    "Safeguarding": ["feedback"],
}
