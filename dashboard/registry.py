"""Every content type the dashboard manages is declared here.

To manage a new model from the dashboard, add one Section to SECTIONS.
"""
from careers.models import Opportunity
from core.models import (FAQ, ContactMessage, CoreValue, Publication, WorkArea, HeroSlide, Milestone, Page,
                         Partner, Registration, SiteSettings, Stat, Strategy,
                         Subscriber, TeamMember, Testimonial, VolunteerApplication)
from gallery.models import Album, Photo, Video
from news.models import Category, Post
from projects.models import Project, ProjectPhoto


class Section:
    def __init__(self, key, model, label, group, icon, list_display, search=(), filters=(),
                 exclude=(), rich=(), photos=None, inbox=False, flag=None, singleton=False,
                 can_add=True, export=False, help=""):
        self.key = key
        self.model = model
        self.label = label
        self.group = group
        self.icon = icon
        self.list_display = list_display
        self.search = search
        self.filters = filters
        self.exclude = exclude
        self.rich = rich
        self.photos = photos  # (PhotoModel, fk_name)
        self.inbox = inbox
        self.flag = flag
        self.singleton = singleton
        self.can_add = can_add and not inbox
        self.export = export
        self.help = help

    @property
    def singular(self):
        return self.model._meta.verbose_name

    def field_label(self, name):
        try:
            return self.model._meta.get_field(name).verbose_name
        except Exception:
            return name.replace("_", " ")


SECTIONS = [
    # Content
    Section("projects", Project, "Projects", "Content", "folder",
            ["title", "status", "theme", "start_year", "is_published"],
            search=["title", "short_name", "summary"], filters=["status", "theme", "is_published"],
            rich=["body"], photos=(ProjectPhoto, "project"), exclude=["created"],
            help="Ongoing and completed projects. Add a photo set after saving."),
    Section("posts", Post, "News & stories", "Content", "news",
            ["title", "kind", "category", "published", "is_published"],
            search=["title", "excerpt", "body"], filters=["kind", "category", "is_published"],
            rich=["body"], help="News, events, field stories and press releases."),
    Section("categories", Category, "News categories", "Content", "tag", ["name", "slug"], search=["name"]),
    Section("opportunities", Opportunity, "Jobs, internships & tenders", "Content", "briefcase",
            ["title", "kind", "deadline", "is_published"], search=["title", "summary"],
            filters=["kind", "is_published"], rich=["body", "how_to_apply"]),
    Section("pages", Page, "Custom pages", "Content", "file",
            ["title", "slug", "menu", "show_in_footer", "is_published"], search=["title", "body"],
            rich=["body"], exclude=["updated"],
            filters=["menu", "is_published"],
            help="Create any new page (policies, campaigns, programmes) and choose which top menu shows it. URL: /p/<slug>/."),
    Section("publications", Publication, "Reports & publications", "Content", "book",
            ["title", "kind", "year", "is_active"], search=["title"], filters=["kind"],
            help="Annual reports, audits, research and policies. Upload the PDF or paste a link."),
    Section("faqs", FAQ, "FAQs", "Content", "quote", ["question", "order", "is_active"], search=["question", "answer"]),
    # Media
    Section("albums", Album, "Photo albums", "Media", "image",
            ["title", "date", "is_published"], search=["title"], photos=(Photo, "album"),
            help="Create the album, then drop many photos at once on its edit screen."),
    Section("videos", Video, "Videos", "Media", "play", ["title", "url", "is_published"], search=["title"]),
    # Homepage & about
    Section("highlights", HeroSlide, "Homepage highlights", "Homepage & About", "star",
            ["title", "order", "is_active"], search=["title"]),
    Section("stats", Stat, "Impact numbers", "Homepage & About", "chart", ["value", "suffix", "label", "order", "is_active"]),
    Section("strategies", Strategy, "Strategic areas", "Homepage & About", "compass",
            ["title", "icon", "order", "is_active"], search=["title"]),
    Section("testimonials", Testimonial, "Voices", "Homepage & About", "quote", ["name", "role", "is_active"]),
    Section("partners", Partner, "Donors & partners", "Homepage & About", "handshake",
            ["name", "kind", "order", "is_active"], search=["name"], filters=["kind"]),
    Section("team", TeamMember, "Team & committee", "Homepage & About", "users",
            ["name", "designation", "group", "order", "is_active"], search=["name", "designation"], filters=["group"]),
    Section("values", CoreValue, "Core values", "Homepage & About", "heart", ["title", "order", "is_active"]),
    Section("areas", WorkArea, "Working areas", "Homepage & About", "pin",
            ["name", "district", "order", "is_active"], search=["name"]),
    Section("milestones", Milestone, "History timeline", "Homepage & About", "clock", ["year", "title", "order", "is_active"]),
    Section("registrations", Registration, "Legal registrations", "Homepage & About", "shield", ["authority", "number", "date"]),
    # Inbox
    Section("messages", ContactMessage, "Contact messages", "Inbox", "mail",
            ["name", "subject", "email", "created", "is_read"], search=["name", "email", "subject", "message"],
            filters=["is_read"], inbox=True, flag="is_read", export=True),
    Section("volunteers", VolunteerApplication, "Volunteer applications", "Inbox", "hand",
            ["name", "interest", "phone", "created", "is_reviewed"], search=["name", "email"],
            filters=["interest", "is_reviewed"], inbox=True, flag="is_reviewed", export=True),
    Section("subscribers", Subscriber, "Newsletter subscribers", "Inbox", "at", ["email", "created"],
            search=["email"], export=True),
    # Settings
    Section("settings", SiteSettings, "Site settings", "Settings", "settings", ["name"], singleton=True, can_add=False),
]

BY_KEY = {s.key: s for s in SECTIONS}


def grouped():
    groups = []
    for s in SECTIONS:
        if not groups or groups[-1][0] != s.group:
            groups.append((s.group, []))
        groups[-1][1].append(s)
    return groups
