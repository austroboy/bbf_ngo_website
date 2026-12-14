from core.views import _bg as _corebg
from django.shortcuts import get_object_or_404, render

from .models import Project


def project_list(request):
    qs = Project.objects.filter(is_published=True)
    theme = request.GET.get("theme") or ""
    if theme:
        qs = qs.filter(theme=theme)
    current = [p for p in qs if p.status == "current"]
    previous = sorted([p for p in qs if p.status == "previous"], key=lambda p: -(p.start_year or 0))
    return render(request, "projects/list.html", {
        "current": current, "previous": previous,
        "themes": Project.THEMES, "theme": theme, "bg": _corebg(5),
    })


def project_detail(request, slug):
    project = get_object_or_404(Project, slug=slug, is_published=True)
    related = Project.objects.filter(is_published=True, theme=project.theme).exclude(pk=project.pk)[:3]
    return render(request, "projects/detail.html", {"project": project, "related": related})
