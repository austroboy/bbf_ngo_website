from django.urls import reverse
from django.utils import timezone

from .models import Page, SiteSettings


def _i(url, label, desc, icon):
    return {"url": url, "label": label, "desc": desc, "icon": icon}


def nav_groups(menu):
    r = reverse
    return [
        {"key": "about", "label": "About", "desc": "Who we are and what drives us", "pages": menu["about"], "items": [
            _i(r("core:about"), "Who we are", "Our story, vision and values", "heart"),
            _i(r("core:what_we_do"), "What we do", "Five strategic areas of work", "compass"),
            _i(r("core:team"), "Team & committee", "The people behind BBF", "users"),
            _i(r("core:about") + "#journey", "Our journey", "Milestones since 2001", "clock"),
            _i(r("core:partners"), "Donors & partners", "Institutions that stand with us", "handshake"),
        ]},
        {"key": "work", "label": "Our work", "desc": "Projects, places and results", "pages": menu["work"], "items": [
            _i(r("projects:list"), "All projects", "Ongoing and completed work", "folder"),
            _i(r("projects:list") + "#completed", "Completed projects", "Two decades of track record", "check"),
            _i(r("core:where_we_work"), "Where we work", "Wards, districts and coasts", "pin"),
            _i(r("core:impact"), "Our impact", "Reach and results in numbers", "chart"),
        ]},
        {"key": "involve", "label": "Get involved", "desc": "Ways to stand with communities", "pages": menu["involve"], "items": [
            _i(r("core:get_involved"), "Donate", "Support a program directly", "heart"),
            _i(r("core:get_involved") + "#volunteer", "Volunteer", "Give your time and skills", "hand"),
            _i(r("careers:list") + "?kind=job", "Jobs", "Careers at BBF", "briefcase"),
            _i(r("careers:list") + "?kind=internship", "Internships", "Learn in the field", "book"),
            _i(r("careers:list") + "?kind=tender", "Tenders", "Procurement notices", "file"),
        ]},
        {"key": "media", "label": "Media", "desc": "News, stories, photos and films", "pages": menu["media"], "items": [
            _i(r("news:list"), "News", "Latest updates", "news"),
            _i(r("events"), "Events", "Workshops and campaigns", "calendar"),
            _i(r("stories"), "Field stories", "Stories of change", "quote"),
            _i(r("press"), "Press releases", "Media statements", "mail"),
            _i(r("gallery:index"), "Photo gallery", "Albums from the field", "image"),
            _i(r("gallery:videos"), "Videos", "Films about our work", "play"),
        ]},
        {"key": "resources", "label": "Resources", "desc": "Reports, policies and answers", "pages": menu["resources"], "items": [
            _i(r("core:publications"), "Reports & publications", "Annual reports, audits, research", "book"),
            _i(r("core:faq"), "FAQ", "Common questions answered", "quote"),
            _i(r("core:search"), "Search", "Find anything on the site", "search"),
        ]},
    ]


def _with_wide(groups):
    for g in groups:
        g["wide"] = len(g["items"]) + len(g["pages"]) > 4
    return groups


def site(request):
    if request.path.startswith("/admin/"):
        return {}
    try:
        settings_obj = SiteSettings.load()
        pages = list(Page.objects.filter(is_published=True).only("title", "title_bn", "subtitle", "subtitle_bn", "slug", "show_in_footer", "menu", "icon"))
    except Exception:  # database not migrated yet
        settings_obj, pages = None, []
    from .i18n import is_bn
    menu = {k: [p for p in pages if p.menu == k] for k in ("about", "work", "involve", "media", "resources")}
    return {
        "nav_groups": _with_wide(nav_groups(menu)),
        "lang": "bn" if is_bn() else "en",
        "is_bn": is_bn(),
        "site": settings_obj,
        "footer_pages": [p for p in pages if p.show_in_footer],
        "now_year": timezone.localdate().year,
    }
