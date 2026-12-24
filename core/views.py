import json

from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from giving.models import Campaign, Donation, DonationOption, giving_totals

from .i18n import tr
from .middleware import COOKIE, LANGS
from .models import (FAQ, Album, CoreValue, FinancialYear, Milestone, Opportunity, Page, Partner, Post, Program,
                     Project, Publication, Registration, SiteSettings, TeamMember, Video, Voice, WorkArea)


# ------------------------------------------------------------------ shared numbers
def impact_numbers():
    projects = Project.objects.filter(is_published=True).exclude(status="proposed")
    reach = projects.aggregate(t=Sum("beneficiary_count"))["t"] or 0
    years = [y for y in projects.values_list("start_year", flat=True) if y]
    return {
        "reach": reach,
        "projects": projects.count(),
        "ongoing": projects.filter(status="ongoing").count(),
        "areas": WorkArea.objects.filter(is_active=True).count(),
        "partners": Partner.objects.filter(is_active=True).count(),
        "first_year": min(years) if years else None,
        "years": timezone.localdate().year - SiteSettings.load().founded_year,
    }


def group_reach():
    rows = (Project.objects.filter(is_published=True).exclude(status="proposed").values("main_group")
            .annotate(total=Sum("beneficiary_count"), n=Count("id")).order_by("-total"))
    labels = dict(Project.GROUPS)
    rows = [dict(r, label=labels.get(r["main_group"], r["main_group"])) for r in rows if r["total"]]
    top = max([r["total"] for r in rows] or [1])
    for r in rows:
        r["pct"] = max(5, round(r["total"] * 100 / top))
    return rows


def program_reach():
    out = []
    for p in Program.objects.filter(is_active=True).annotate(
            total=Sum("projects__beneficiary_count", filter=~Q(projects__status="proposed")),
            n=Count("projects", filter=Q(projects__is_published=True))):
        out.append({"program": p, "total": p.total or 0, "n": p.n})
    top = max([r["total"] for r in out] or [1]) or 1
    for r in out:
        r["pct"] = max(4, round(r["total"] * 100 / top)) if r["total"] else 0
    return out


def map_points():
    return [{"name": tr(a, "name"), "district": tr(a, "district"), "lat": a.latitude, "lng": a.longitude,
             "text": tr(a, "description")} for a in WorkArea.objects.filter(is_active=True) if a.latitude and a.longitude]


def _photos(n=12):
    from .models import Photo
    return [p.img_src for p in Photo.objects.filter(album__is_published=True).order_by("album__order", "order")[:n] if p.img_src]


# ------------------------------------------------------------------ pages
def home(request):
    import json
    proposed = Project.objects.filter(is_published=True, status="proposed")
    published = Project.objects.filter(is_published=True)
    programs = list(Program.objects.filter(is_active=True).annotate(
        n=Count("projects", filter=Q(projects__is_published=True))))
    for pg in programs:
        pg.cover = pg.img_src or next((x.img_src for x in published.filter(program=pg).exclude(status="proposed")
                                       if x.img_src), "")
    ongoing = list(published.filter(status="ongoing")[:4])
    stage = [x for x in [SiteSettings.load().hero_src] if x]
    stage += [x.img_src for x in ongoing if x.img_src] + _photos(8)
    seen, slides = set(), []
    for src in stage:
        if src not in seen:
            seen.add(src)
            slides.append(src)
    ctx = {
        "nums": impact_numbers(),
        "programs": programs,
        "featured": ongoing,
        "completed": published.filter(status="completed").exclude(image="", image_url="")[:6],
        "proposed": proposed[:4],
        "options": DonationOption.objects.filter(is_active=True)[:6],
        "campaigns": Campaign.objects.filter(status="live")[:3],
        "voices": Voice.objects.filter(is_active=True)[:8],
        "voice_groups": voice_groups(),
        "posts": Post.objects.filter(is_published=True, published__lte=timezone.now())[:4],
        "partners": Partner.objects.filter(is_active=True),
        "totals": giving_totals(),
        "fy": FinancialYear.objects.filter(is_active=True).first(),
        "registrations": Registration.objects.filter(is_active=True),
        "photos": _photos(10),
        "slides": slides[:6],
        "milestones": Milestone.objects.filter(is_active=True),
        "areas": WorkArea.objects.filter(is_active=True),
        "map_json": json.dumps(map_points()),
        "groups": group_reach(),
    }
    return render(request, "core/home.html", ctx)


def about(request):
    return render(request, "core/about.html", {
        "values": CoreValue.objects.filter(is_active=True),
        "registrations": Registration.objects.filter(is_active=True),
        "milestones": Milestone.objects.filter(is_active=True, status="done"),
        "team": TeamMember.objects.filter(is_active=True),
        "areas": WorkArea.objects.filter(is_active=True),
        "programs": Program.objects.filter(is_active=True),
        "nums": impact_numbers(),
        "photos": _photos(4),
        "approach": APPROACH,
    })


APPROACH = [
    ("users", "Listen first", "Courtyard meetings and surveys tell us what people need."),
    ("handshake", "Organise", "People form self-help groups, youth clubs and women's committees."),
    ("book", "Build skills", "Training, schooling and small grants turn plans into income and services."),
    ("flag", "Speak up together", "We take evidence to councillors, departments and policy makers."),
    ("leaf", "Make it last", "Groups keep going after a project ends, linked to public services."),
]


def programs(request):
    return render(request, "core/programs.html", {"programs": Program.objects.filter(is_active=True),
                                                  "reach": program_reach()})


def program(request, slug):
    p = get_object_or_404(Program, slug=slug, is_active=True)
    projects = p.projects.filter(is_published=True)
    return render(request, "core/program.html", {
        "p": p, "ongoing": projects.filter(status="ongoing"), "completed": projects.filter(status="completed"),
        "proposed": projects.filter(status="proposed"),
        "reach": projects.exclude(status="proposed").aggregate(t=Sum("beneficiary_count"))["t"] or 0,
        "options": p.options.filter(is_active=True)[:4],
        "others": Program.objects.filter(is_active=True).exclude(pk=p.pk),
    })


def projects(request):
    status = request.GET.get("status", "")
    prog = request.GET.get("program", "")
    qs = Project.objects.filter(is_published=True).select_related("program")
    if status in dict(Project.STATUS):
        qs = qs.filter(status=status)
    if prog:
        qs = qs.filter(program__slug=prog)
    counts = {s: Project.objects.filter(is_published=True, status=s).count() for s, _ in Project.STATUS}
    return render(request, "core/projects.html", {"items": qs, "status": status, "prog": prog, "counts": counts,
                                                  "programs": Program.objects.filter(is_active=True)})


def project(request, slug):
    p = get_object_or_404(Project.objects.select_related("program"), slug=slug, is_published=True)
    spent = p.updates.aggregate(t=Sum("amount_spent"))["t"] or 0
    return render(request, "core/project.html", {
        "p": p, "updates": p.updates.all(), "spent": spent, "photos": p.photos.all(),
        "posts": p.posts.filter(is_published=True)[:3], "voices": p.voices.filter(is_active=True)[:3],
        "related": Project.objects.filter(is_published=True, program=p.program).exclude(pk=p.pk)[:3] if p.program else [],
    })


def impact(request):
    nums = impact_numbers()
    top = Project.objects.filter(is_published=True).exclude(status="proposed").exclude(
        beneficiary_count=None).order_by("-beneficiary_count")[:6]
    return render(request, "core/impact.html", {
        "nums": nums, "groups": group_reach(), "reach": program_reach(), "top": top,
        "points": json.dumps(map_points()), "areas": WorkArea.objects.filter(is_active=True),
        "stories": Post.objects.filter(is_published=True, kind="story")[:3],
        "voices": Voice.objects.filter(is_active=True)[:3],
        "year": timezone.localdate().year,
    })


def journey(request):
    done = Project.objects.filter(is_published=True, status="completed").order_by("start_year")
    return render(request, "core/journey.html", {
        "done_ms": Milestone.objects.filter(is_active=True, status="done"),
        "next_ms": Milestone.objects.filter(is_active=True, status="next"),
        "completed": done, "ongoing": Project.objects.filter(is_published=True, status="ongoing"),
        "proposed": Project.objects.filter(is_published=True, status="proposed"),
        "nums": impact_numbers(),
    })


def transparency(request):
    docs = Publication.objects.filter(is_active=True)
    groups = []
    for key, label in Publication.KINDS:
        items = [d for d in docs if d.kind == key]
        if items:
            groups.append((label, items))
    return render(request, "core/transparency.html", {
        "totals": giving_totals(), "years": FinancialYear.objects.filter(is_active=True),
        "doc_groups": groups, "registrations": Registration.objects.filter(is_active=True),
        "team": TeamMember.objects.filter(is_active=True, group__in=["board", "management"]),
        "policies": Page.objects.filter(is_published=True, menu="trust"),
        "wall": Donation.objects.filter(status="paid", show_on_wall=True, is_anonymous=False)[:24],
        "recent": Donation.objects.filter(status="paid").select_related("project", "program", "campaign")[:10],
        "nums": impact_numbers(),
    })


def partners(request):
    items = Partner.objects.filter(is_active=True)
    groups = [(label, [p for p in items if p.kind == k]) for k, label in Partner.KINDS]
    return render(request, "core/partners.html", {
        "groups": [g for g in groups if g[1]], "total": items.count(),
        "proposed": Project.objects.filter(is_published=True, status="proposed"),
        "nums": impact_numbers(), "registrations": Registration.objects.filter(is_active=True),
    })


def get_involved(request):
    return render(request, "core/get_involved.html", {
        "campaigns": Campaign.objects.filter(status="live")[:3],
        "jobs": [o for o in Opportunity.objects.filter(is_published=True)[:20] if o.is_open][:4],
        "options": DonationOption.objects.filter(is_active=True)[:4],
    })


def voice_groups():
    counts = dict(Project.objects.filter(is_published=True).exclude(status="proposed").values_list("main_group")
                  .annotate(n=Count("id")))
    vc = dict(Voice.objects.filter(is_active=True).values_list("group").annotate(n=Count("id")))
    return [
        {"key": "child", "label": "Children", "icon": "child", "projects": counts.get("children", 0), "voices": vc.get("child", 0),
         "text": "Working and out-of-school children back in learning, safe from hazardous work."},
        {"key": "women", "label": "Women", "icon": "women", "projects": counts.get("women", 0), "voices": vc.get("women", 0),
         "text": "Women in slums and fisher communities claiming justice, health care and income."},
        {"key": "youth", "label": "Youth", "icon": "users", "projects": counts.get("youth", 0), "voices": vc.get("youth", 0),
         "text": "Young people leading clubs, campaigns and humanitarian response."},
        {"key": "disability", "label": "Disability", "icon": "access", "projects": counts.get("disability", 0), "voices": vc.get("disability", 0),
         "text": "Persons with disabilities running businesses and claiming their rights."},
    ]


def voices(request):
    g = request.GET.get("group", "")
    qs = Voice.objects.filter(is_active=True)
    if g:
        qs = qs.filter(group=g)
    return render(request, "core/voices.html", {"items": qs, "group": g, "groups": voice_groups()})


def news(request, kind=""):
    kind = kind or request.GET.get("kind", "")
    qs = Post.objects.filter(is_published=True, published__lte=timezone.now())
    if kind in dict(Post.KINDS):
        qs = qs.filter(kind=kind)
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    return render(request, "core/news.html", {"page_obj": page, "kind": kind, "kinds": Post.KINDS})


def post(request, slug):
    p = get_object_or_404(Post, slug=slug, is_published=True)
    more = Post.objects.filter(is_published=True).exclude(pk=p.pk)[:3]
    return render(request, "core/post.html", {"p": p, "more": more})


def gallery(request):
    return render(request, "core/gallery.html", {"albums": Album.objects.filter(is_published=True).prefetch_related("photos"),
                                                 "videos": Video.objects.filter(is_active=True)})


def album(request, slug):
    a = get_object_or_404(Album, slug=slug, is_published=True)
    return render(request, "core/album.html", {"a": a, "photos": a.photos.all()})


def knowledge(request):
    kind = request.GET.get("kind", "")
    qs = Publication.objects.filter(is_active=True).exclude(kind__in=["registration"])
    if kind:
        qs = qs.filter(kind=kind)
    return render(request, "core/knowledge.html", {"items": qs, "kind": kind, "kinds": Publication.KINDS,
                                                   "stories": Post.objects.filter(is_published=True, kind="story")[:3]})


def careers(request):
    items = list(Opportunity.objects.filter(is_published=True))
    return render(request, "core/careers.html", {"open": [o for o in items if o.is_open],
                                                 "closed": [o for o in items if not o.is_open][:6]})


def opportunity(request, slug):
    return render(request, "core/opportunity.html", {"o": get_object_or_404(Opportunity, slug=slug, is_published=True)})


def faq(request):
    return render(request, "core/faq.html", {"faqs": FAQ.objects.filter(is_active=True)})


def page(request, slug):
    return render(request, "core/page.html", {"page": get_object_or_404(Page, slug=slug, is_published=True)})


def search(request):
    q = (request.GET.get("q") or "").strip()
    results = []
    if len(q) >= 2:
        def m(*f):
            cond = Q()
            for x in f:
                cond |= Q(**{f"{x}__icontains": q})
            return cond
        results = [
            ("Projects", Project.objects.filter(is_published=True).filter(m("title", "title_bn", "summary", "short_name", "location"))[:10]),
            ("Programs", Program.objects.filter(is_active=True).filter(m("title", "title_bn", "summary"))[:6]),
            ("Fundraisers", Campaign.objects.filter(status="live").filter(m("title", "story"))[:6]),
            ("News & stories", Post.objects.filter(is_published=True).filter(m("title", "title_bn", "excerpt", "body"))[:10]),
            ("Documents", Publication.objects.filter(is_active=True).filter(m("title", "title_bn"))[:6]),
            ("Pages", Page.objects.filter(is_published=True).filter(m("title", "title_bn", "body"))[:6]),
        ]
        results = [(label, list(items)) for label, items in results if items]
    return render(request, "core/search.html", {"q": q, "results": results, "total": sum(len(i) for _, i in results)})


def present(request):
    """Full-screen presentation for donor meetings, built live from the site's data."""
    return render(request, "core/present.html", {
        "nums": impact_numbers(), "programs": Program.objects.filter(is_active=True),
        "groups": group_reach(), "featured": Project.objects.filter(is_published=True, status="ongoing")[:4],
        "proposed": Project.objects.filter(is_published=True, status="proposed")[:3],
        "registrations": Registration.objects.filter(is_active=True), "totals": giving_totals(),
        "partners": Partner.objects.filter(is_active=True)[:18], "photos": _photos(8),
        "fy": FinancialYear.objects.filter(is_active=True).first(),
    })


def set_language(request, code):
    nxt = request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    resp = redirect(nxt)
    if code in LANGS:
        resp.set_cookie(COOKIE, code, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resp


def handler404(request, exception=None):
    return render(request, "404.html", status=404)


def handler500(request):
    return render(request, "500.html", status=500)
