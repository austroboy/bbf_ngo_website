from core.views import _bg as _corebg
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.shortcuts import get_object_or_404, render

from .models import Category, Post


HEADINGS = {
    "": ("News", "News, events and stories from the field"),
    "news": ("News", "Latest news from Bright Bangladesh Forum"),
    "event": ("Events", "Events, workshops and campaigns"),
    "story": ("Field stories", "Stories of change from the communities we work with"),
    "press": ("Press releases", "Press releases and media statements"),
}


def post_list(request, preset=""):
    qs = Post.objects.filter(is_published=True).select_related("category")
    kind = preset or request.GET.get("kind") or ""
    cat = request.GET.get("category") or ""
    q = (request.GET.get("q") or "").strip()
    if kind:
        qs = qs.filter(kind=kind)
    if cat:
        qs = qs.filter(category__slug=cat)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(body__icontains=q))
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    return render(request, "news/list.html", {
        "page_obj": page, "kinds": Post.KINDS, "kind": kind,
        "categories": Category.objects.all(), "category": cat, "q": q,
        "crumb": HEADINGS.get(kind, HEADINGS[""])[0], "heading": HEADINGS.get(kind, HEADINGS[""])[1],
        "upcoming": [p for p in qs if kind == "event" and p.event_date and p.event_date >= timezone.localdate()], "bg": _corebg(6),
    })


def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    more = Post.objects.filter(is_published=True).exclude(pk=post.pk)[:3]
    return render(request, "news/detail.html", {"post": post, "more": more})
