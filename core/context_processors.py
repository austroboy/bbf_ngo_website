from django.urls import reverse
from django.utils import timezone

from .i18n import is_bn


def _i(url, label, desc, icon):
    return {"url": url, "label": label, "desc": desc, "icon": icon}


def nav(pages):
    r = reverse
    by = lambda k: [p for p in pages if p.menu == k]  # noqa: E731
    return [
        {"label": "About", "pages": by("about"), "items": [
            _i(r("core:about"), "Who we are", "Story, vision, values, legal status", "heart"),
            _i(r("core:about") + "#governance", "Leadership & governance", "Who runs BBF and how", "users"),
            _i(r("core:journey"), "What we did & what's next", "25 years and the road ahead", "flag"),
            _i(r("core:faq"), "Questions & answers", "Quick, simple answers", "quote"),
        ]},
        {"label": "Focus Area", "pages": by("work"), "items": [
            _i(r("core:programs"), "Programs", "Seven areas we work in", "compass"),
            _i(r("core:projects"), "Projects", "Ongoing, completed and proposed", "folder"),
            _i(r("core:impact"), "Impact", "Reach, results and the live map", "chart"),
            _i(r("core:voices"), "Voices", "Children, women, youth, disability", "quote"),
        ]},
        {"label": "Transparency", "pages": by("trust"), "items": [
            _i(r("core:transparency"), "Transparency centre", "Money in, money out, documents", "shield"),
            _i(r("giving:track"), "Track my donation", "Follow your gift with its ID", "track"),
            _i(r("core:knowledge"), "Knowledge hub", "Reports, research, policies", "book"),
            _i(r("engage:feedback"), "Feedback & complaints", "Safe and confidential", "mail"),
        ]},
        {"label": "Get involved", "pages": by("involve"), "items": [
            _i(r("giving:donate"), "Donate", "bKash, Nagad, card, bank", "heart"),
            _i(r("giving:campaigns"), "Fundraisers", "Support one, or start your own", "gift"),
            _i(r("core:partners"), "Partner with us", "Foundations, CSR, institutions", "handshake"),
            _i(r("engage:volunteer"), "Volunteer", "Give your time and skills", "hand"),
            _i(r("core:careers"), "Careers", "Jobs, internships, tenders", "briefcase"),
        ]},
        {"label": "News", "pages": by("media"), "items": [
            _i(r("core:news"), "News & updates", "Latest from the field", "news"),
            _i(r("core:news") + "?kind=story", "Community stories", "Real lives, real change", "quote"),
            _i(r("core:gallery"), "Photos & videos", "See our work", "image"),
            _i(r("core:present"), "Presentation", "BBF in 10 slides", "present"),
        ]},
    ]


def site(request):
    if request.path.startswith("/admin/"):
        return {}
    from .models import Integration, Page, SiteSettings
    try:
        s = SiteSettings.load()
        cfg = Integration.load()
        pages = list(Page.objects.filter(is_published=True).only(
            "title", "title_bn", "subtitle", "subtitle_bn", "slug", "menu", "icon", "show_in_footer"))
    except Exception:  # before migrations
        return {"lang": "en", "is_bn": False}
    return {
        "lang": "bn" if is_bn() else "en",
        "is_bn": is_bn(),
        "site": s,
        "nav": nav(pages),
        "footer_pages": [p for p in pages if p.show_in_footer],
        "alok_on": cfg.alok_enabled,
        "pay_live": cfg.payments_live,
        "now_year": timezone.localdate().year,
    }
