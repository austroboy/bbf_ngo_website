"""Builds ALOK's knowledge from the live website content (so answers stay in sync with the dashboard)."""
from django.core.cache import cache
from django.db.models import Sum
from django.urls import reverse
from django.utils.html import strip_tags

CACHE_KEY = "alok:kb:v1"


def _clean(s, n=None):
    s = " ".join(strip_tags(s or "").split())
    return s[:n] if n else s


def build_knowledge():
    from core.models import (FAQ, CoreValue, FinancialYear, Milestone, Opportunity, Partner, Post, Program, Project,
                             Publication, Registration, SiteSettings, WorkArea)
    from giving.models import Campaign, DonationOption, giving_totals
    from .models import KnowledgeNote

    s = SiteSettings.load()
    L = []
    L.append("# ORGANISATION")
    L.append(f"Name: {s.name} ({s.name_bn}), short name {s.short_name}. Founded {s.founded_year} in Chattogram, Bangladesh.")
    if s.about:
        L.append(f"About: {_clean(s.about)}")
    if s.vision:
        L.append(f"Vision: {_clean(s.vision)}")
    if s.mission:
        L.append(f"Mission: {_clean(s.mission)}")
    L.append(f"Contact: address {_clean(s.address)}; phone {s.phone} {s.phone_alt}; email {s.email}; office hours {s.office_hours}.")
    for r in Registration.objects.filter(is_active=True):
        L.append(f"Registration: {r.authority}, number {r.number}, date {r.date}.")
    vals = ", ".join(v.title for v in CoreValue.objects.filter(is_active=True))
    if vals:
        L.append(f"Core values: {vals}.")

    L.append("\n# PROGRAMS")
    for p in Program.objects.filter(is_active=True):
        L.append(f"- {p.title} [{p.get_status_display()}] — {_clean(p.summary)} Page: {p.get_absolute_url()}")

    pub = Project.objects.filter(is_published=True)
    total = pub.aggregate(t=Sum("beneficiary_count"))["t"] or 0
    L.append(f"\n# PROJECTS ({pub.count()} listed; combined reach in project records: {total:,} people)")
    for p in pub:
        bits = [f"{p.title}" + (f" ({p.short_name})" if p.short_name else ""), p.get_status_display()]
        if p.start_label or p.end_label:
            bits.append(f"{p.start_label}–{p.end_label}")
        if p.funder:
            bits.append(f"donor: {p.funder}")
        if p.location:
            bits.append(f"location: {p.location}")
        if p.beneficiaries:
            bits.append(f"reach: {p.beneficiaries}")
        if p.status == "proposed" and p.budget:
            bits.append(f"{'indicative ' if p.budget_is_indicative else ''}budget ৳{p.budget:,.0f}")
        L.append("- " + "; ".join(bits) + f". {_clean(p.summary, 220)} Page: {p.get_absolute_url()}")

    L.append("\n# WHERE WE WORK")
    for a in WorkArea.objects.filter(is_active=True):
        L.append(f"- {a.name} ({a.district}): {_clean(a.description)}")

    L.append("\n# PARTNERS & DONORS (past and present)")
    L.append(", ".join(p.name for p in Partner.objects.filter(is_active=True)))

    L.append("\n# GIVING")
    t = giving_totals()
    L.append(f"Online donations received through this website so far: ৳{t['total']:,.0f} from {t['count']} gifts.")
    L.append(f"How to donate: open {reverse('giving:donate')} — pick an amount or type any amount, choose a cause, "
             "pay securely with bKash, Nagad, Rocket, cards or internet banking through SSLCommerz. "
             "You get a Donation ID and a receipt; check progress any time at " + reverse("giving:track") + ".")
    if s.bank_details:
        L.append(f"Bank transfer details: {_clean(s.bank_details)}")
    for o in DonationOption.objects.filter(is_active=True)[:12]:
        L.append(f"- Giving option: ৳{o.amount:,.0f} {o.title}")
    L.append("Fundraisers: anyone can start a fundraiser for a person or cause at "
             f"{reverse('giving:start')}; BBF verifies it before it goes live and receives the funds, "
             "then pays the beneficiary after checking.")
    for c in Campaign.objects.filter(status="live")[:10]:
        L.append(f"- Live fundraiser: {c.title} — goal ৳{c.goal:,.0f}, raised ৳{c.raised:,.0f}. Page: {c.get_absolute_url()}")

    L.append("\n# TRANSPARENCY")
    for fy in FinancialYear.objects.filter(is_active=True)[:5]:
        L.append(f"- FY {fy.label}: income ৳{fy.income:,.0f}, expenditure ৳{fy.expenditure:,.0f}"
                 + (f", programs {fy.program_pct}%" if fy.program_spend else "")
                 + (" (audited)" if fy.audited else " (unaudited)"))
    docs = Publication.objects.filter(is_active=True)
    if docs:
        L.append("Documents: " + "; ".join(f"{d.title} ({d.get_kind_display()}, {'download' if d.access == 'public' else 'on request'})" for d in docs[:20]))
    L.append(f"Transparency centre page: {reverse('core:transparency')}")

    L.append("\n# HISTORY & NEXT STEPS")
    for m in Milestone.objects.filter(is_active=True):
        L.append(f"- {m.year} ({m.get_status_display()}): {m.title}. {_clean(m.text)}")

    jobs = [o for o in Opportunity.objects.filter(is_published=True)[:10] if o.is_open]
    L.append("\n# OPEN OPPORTUNITIES")
    L.append("; ".join(f"{o.title} ({o.get_kind_display()}, deadline {o.deadline or 'open'})" for o in jobs) or "None open right now. CVs can be sent any time.")

    L.append("\n# LATEST NEWS")
    for p in Post.objects.filter(is_published=True)[:8]:
        L.append(f"- {p.published:%d %b %Y}: {p.title}. Page: {p.get_absolute_url()}")

    L.append("\n# FAQ")
    for f in FAQ.objects.filter(is_active=True):
        L.append(f"Q: {f.question}\nA: {_clean(f.answer)}")

    notes = KnowledgeNote.objects.filter(is_active=True)
    if notes:
        L.append("\n# EXTRA NOTES FROM BBF STAFF")
        for n in notes:
            L.append(f"## {n.title}\n{_clean(n.content)}")

    L.append("\n# USEFUL PAGES")
    for name, url in [("About", "core:about"), ("Programs", "core:programs"), ("Projects", "core:projects"),
                      ("Impact", "core:impact"), ("What we did & what's next", "core:journey"),
                      ("Transparency", "core:transparency"), ("Donate", "giving:donate"), ("Fundraisers", "giving:campaigns"),
                      ("Track a donation", "giving:track"), ("Partner with us", "core:partners"),
                      ("Voices", "core:voices"), ("Careers", "core:careers"), ("Feedback & complaints", "engage:feedback"),
                      ("Contact", "engage:contact")]:
        L.append(f"- {name}: {reverse(url)}")
    return "\n".join(L)


def knowledge():
    kb = cache.get(CACHE_KEY)
    if kb is None:
        kb = build_knowledge()
        cache.set(CACHE_KEY, kb, 600)
    return kb


def forget():
    cache.delete(CACHE_KEY)
