from core.views import _bg as _corebg
from django.shortcuts import get_object_or_404, render

from .models import Opportunity


def opportunity_list(request):
    kind = request.GET.get("kind") or ""
    qs = Opportunity.objects.filter(is_published=True)
    if kind:
        qs = qs.filter(kind=kind)
    items = list(qs)
    return render(request, "careers/list.html", {
        "open_items": [o for o in items if o.is_open],
        "closed_items": [o for o in items if not o.is_open][:10],
        "kinds": Opportunity.KINDS, "kind": kind, "bg": _corebg(7),
    })


def opportunity_detail(request, slug):
    item = get_object_or_404(Opportunity, slug=slug, is_published=True)
    return render(request, "careers/detail.html", {"item": item})
