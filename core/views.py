from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .middleware import COOKIE, LANGS

from careers.models import Opportunity
from gallery.models import Album, Photo
from news.models import Post
from projects.models import Project

from .i18n import t
from .forms import ContactForm, SubscribeForm, VolunteerForm
from .models import (FAQ, Publication, WorkArea, CoreValue, HeroSlide, Milestone, Page, Partner,
                     Registration, Stat, Strategy, TeamMember, Testimonial)


def _photos():
    return [p.img_src for p in Photo.objects.filter(album__is_published=True).order_by("album__order", "order")[:12] if p.img_src]


def _bg(i):
    imgs = _photos()
    return imgs[i % len(imgs)] if imgs else ""


STEPS = [
    ("Listen", "We start in the community — courtyard meetings and surveys to hear what people need.", "users"),
    ("Organise", "People form self-help groups, youth clubs and women's committees that speak for themselves.", "handshake"),
    ("Build skills", "Training, education and small grants turn plans into income, schooling and services.", "book"),
    ("Advocate", "Together we carry evidence to ward councillors, departments and national policy makers.", "flag"),
    ("Sustain", "Groups keep going after a project ends, linked to government services and networks.", "leaf"),
]


def theme_reach():
    rows = (Project.objects.filter(is_published=True).values("theme")
            .annotate(total=Sum("beneficiary_count"), n=Count("id")).order_by("-total"))
    labels = dict(Project.THEMES)
    rows = [dict(r, label=labels.get(r["theme"], r["theme"])) for r in rows if r["total"]]
    top = max([r["total"] for r in rows] or [1])
    for r in rows:
        r["pct"] = max(6, round(r["total"] * 100 / top))
    return rows


def home(request):
    current = Project.objects.filter(is_published=True, status="current")
    ctx = {
        "slides": HeroSlide.objects.filter(is_active=True)[:6],
        "stats": Stat.objects.filter(is_active=True)[:4],
        "strategies": Strategy.objects.filter(is_active=True),
        "current_projects": current[:5],
        "previous": Project.objects.filter(is_published=True, status="previous").order_by("start_year", "id"),
        "posts": Post.objects.filter(is_published=True)[:3],
        "testimonials": Testimonial.objects.filter(is_active=True)[:6],
        "partners": Partner.objects.filter(is_active=True),
        "photos": Photo.objects.filter(album__is_published=True).select_related("album")[:8],
        "open_roles": [o for o in Opportunity.objects.filter(is_published=True)[:10] if o.is_open][:3],
        "subscribe_form": SubscribeForm(),
        "theme_reach": theme_reach(),
        "areas": WorkArea.objects.filter(is_active=True)[:6],
        "events": Post.objects.filter(is_published=True, kind="event")[:3],
        "stories": Post.objects.filter(is_published=True, kind="story")[:2],
        "faqs": FAQ.objects.filter(is_active=True)[:6],
        "publications": Publication.objects.filter(is_active=True)[:4],
        "steps": STEPS,
    }
    return render(request, "core/home.html", ctx)


def about(request):
    ctx = {
        "values": CoreValue.objects.filter(is_active=True),
        "registrations": Registration.objects.filter(is_active=True),
        "milestones": Milestone.objects.filter(is_active=True),
        "stats": Stat.objects.filter(is_active=True)[:4],
        "partners": Partner.objects.filter(is_active=True),
        "leaders": TeamMember.objects.filter(is_active=True, group__in=["executive", "management"])[:4],
        "img1": _bg(1), "img2": _bg(9),
    }
    return render(request, "core/about.html", ctx)


def what_we_do(request):
    ctx = {
        "bg": _bg(10),
        "strategies": Strategy.objects.filter(is_active=True),
        "approaches": [
            ("Community mobilisation", "Organising people into groups that can speak and act for themselves."),
            ("Rights-based approach", "Treating basic needs as entitlements that duty-bearers must deliver."),
            ("Capacity building", "Training community members, partner groups and our own staff."),
            ("Policy advocacy", "Carrying evidence from the ward level to local and national policy makers."),
            ("Partnership & networking", "Working through alliances rather than alone."),
            ("Gender & disability inclusion", "Designing every program so women and persons with disabilities lead."),
            ("Research", "Development and public-health research that keeps our work honest."),
        ],
    }
    return render(request, "core/what_we_do.html", ctx)


def team(request):
    members = TeamMember.objects.filter(is_active=True)
    groups = []
    for key, label in TeamMember.GROUPS:
        people = [m for m in members if m.group == key]
        if people:
            groups.append((label, people))
    return render(request, "core/team.html", {"groups": groups})


def get_involved(request):
    form = VolunteerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, t("Thank you — your volunteer application has been received. We will contact you soon."))
        return redirect("core:get_involved")
    ctx = {
        "form": form,
        "bg": _bg(4),
        "total_reach": Project.objects.aggregate(t=Sum("beneficiary_count"))["t"] or 0,
        "open_roles": [o for o in Opportunity.objects.filter(is_published=True) if o.is_open][:4],
    }
    return render(request, "core/get_involved.html", ctx)


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, t("Message sent. Our team usually replies within two working days."))
        return redirect("core:contact")
    return render(request, "core/contact.html", {"form": form, "bg": _bg(2)})


@require_POST
def subscribe(request):
    form = SubscribeForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, t("Subscribed. You will hear from us when there is news worth sharing."))
    else:
        messages.error(request, t("Enter a valid email address to subscribe."))
    return redirect(request.META.get("HTTP_REFERER") or "core:home")


def page(request, slug):
    obj = get_object_or_404(Page, slug=slug, is_published=True)
    return render(request, "core/page.html", {"page": obj})


def search(request):
    q = (request.GET.get("q") or "").strip()
    results = {}
    if len(q) >= 2:
        results = {
            "Projects": Project.objects.filter(is_published=True).filter(
                Q(title__icontains=q) | Q(summary__icontains=q) | Q(short_name__icontains=q) | Q(body__icontains=q)
                | Q(title_bn__icontains=q) | Q(summary_bn__icontains=q))[:12],
            "News & stories": Post.objects.filter(is_published=True).filter(
                Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(body__icontains=q)
                | Q(title_bn__icontains=q) | Q(excerpt_bn__icontains=q))[:12],
            "Opportunities": Opportunity.objects.filter(is_published=True).filter(
                Q(title__icontains=q) | Q(summary__icontains=q) | Q(title_bn__icontains=q))[:12],
            "Pages": Page.objects.filter(is_published=True).filter(
                Q(title__icontains=q) | Q(body__icontains=q) | Q(title_bn__icontains=q))[:12],
            "Albums": Album.objects.filter(is_published=True).filter(Q(title__icontains=q) | Q(title_bn__icontains=q))[:12],
        }
    total = sum(len(v) for v in results.values())
    return render(request, "core/search.html", {"q": q, "results": results, "total": total})


def handler404(request, exception=None):
    return render(request, "404.html", status=404)


def set_language(request, code):
    nxt = request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    response = redirect(nxt)
    if code in LANGS:
        response.set_cookie(COOKIE, code, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return response


def impact(request):
    projects = Project.objects.filter(is_published=True)
    decades = {}
    for p in projects:
        if p.start_year:
            d = f"{p.start_year // 10 * 10}s"
            decades[d] = decades.get(d, 0) + 1
    top = max(decades.values() or [1])
    ctx = {
        "bg": _bg(3),
        "stats": Stat.objects.filter(is_active=True)[:4],
        "theme_reach": theme_reach(),
        "total_reach": projects.aggregate(t=Sum("beneficiary_count"))["t"] or 0,
        "project_count": projects.count(),
        "partner_count": Partner.objects.filter(is_active=True).count(),
        "area_count": WorkArea.objects.filter(is_active=True).count(),
        "decades": [(k, v, round(v * 100 / top)) for k, v in sorted(decades.items())],
        "biggest": projects.exclude(beneficiary_count=None).order_by("-beneficiary_count")[:6],
        "stories": Post.objects.filter(is_published=True, kind="story")[:3],
        "testimonials": Testimonial.objects.filter(is_active=True)[:3],
    }
    return render(request, "core/impact.html", ctx)


def where_we_work(request):
    return render(request, "core/where_we_work.html", {
        "bg": _bg(8), "areas": WorkArea.objects.filter(is_active=True),
        "current": Project.objects.filter(is_published=True, status="current"),
    })


def partners(request):
    items = Partner.objects.filter(is_active=True)
    groups = [(label, [p for p in items if p.kind == key]) for key, label in Partner.KINDS]
    return render(request, "core/partners.html", {"bg": _bg(11), "groups": [g for g in groups if g[1]], "total": items.count()})


def faq(request):
    return render(request, "core/faq.html", {"bg": _bg(5), "faqs": FAQ.objects.filter(is_active=True)})


def publications(request):
    kind = request.GET.get("kind") or ""
    qs = Publication.objects.filter(is_active=True)
    if kind:
        qs = qs.filter(kind=kind)
    policy_pages = Page.objects.filter(is_published=True, menu="resources")
    return render(request, "core/publications.html", {
        "bg": _bg(6), "items": qs, "kinds": Publication.KINDS, "kind": kind,
        "registrations": Registration.objects.filter(is_active=True), "policy_pages": policy_pages,
    })
