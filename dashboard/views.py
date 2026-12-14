import csv
from functools import wraps

from django import forms
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import models
from django.db.models import Q, Sum
from django.forms import modelform_factory
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from careers.models import Opportunity
from core.models import ContactMessage, Subscriber, VolunteerApplication
from gallery.models import Photo
from news.models import Post
from projects.models import Project

from .registry import BY_KEY, SECTIONS, grouped


def staff_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def base_ctx(request, section=None):
    return {
        "nav": grouped(),
        "section": section,
        "unread": ContactMessage.objects.filter(is_read=False).count()
        + VolunteerApplication.objects.filter(is_reviewed=False).count(),
    }


def get_section(key):
    section = BY_KEY.get(key)
    if not section:
        raise Http404("Unknown section")
    return section


class LoginView(auth_views.LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True


def build_form(section):
    model = section.model
    widgets = {}
    exclude = list(section.exclude)
    for f in model._meta.get_fields():
        if not getattr(f, "editable", False) or f.auto_created:
            continue
        if isinstance(f, models.DateTimeField):
            widgets[f.name] = forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")
        elif isinstance(f, models.DateField):
            widgets[f.name] = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
        elif isinstance(f, models.TextField):
            attrs = {"rows": 8 if (f.name in section.rich or f.name[:-3] in section.rich) else 4}
            if f.name in section.rich or f.name[:-3] in section.rich:
                attrs["data-rich"] = "1"
            widgets[f.name] = forms.Textarea(attrs=attrs)
        elif isinstance(f, (models.ImageField,)):
            widgets[f.name] = forms.ClearableFileInput(attrs={"accept": "image/*", "data-preview": "1"})
    names = [f.name for f in model._meta.get_fields()
             if getattr(f, "editable", False) and not f.auto_created and f.name not in exclude
             and not isinstance(f, (models.AutoField, models.BigAutoField)) and f.concrete and not f.many_to_many]

    def rank(name):
        if name in ("title", "name"):
            return 0
        if name == "slug":
            return 1
        if name in ("image", "image_url", "logo", "hero_image", "hero_image_url", "attachment"):
            return 3
        if name.startswith("is_") or name.startswith("show_") or name == "order":
            return 4
        return 2
    original = list(names)
    base = [n for n in names if not n.endswith("_bn")]
    base.sort(key=lambda n: (rank(n), original.index(n)))
    names = []
    for n in base:
        names.append(n)
        if n + "_bn" in original:
            names.append(n + "_bn")
    names += [n for n in original if n.endswith("_bn") and n not in names]
    return modelform_factory(model, fields=names, widgets=widgets)


def cell(obj, name):
    value = getattr(obj, name)
    display = getattr(obj, f"get_{name}_display", None)
    if callable(display):
        return display()
    return value


@staff_required
def home(request):
    today = timezone.localdate()
    ctx = base_ctx(request)
    ctx.update({
        "counts": [
            ("Projects", Project.objects.count(), "projects", f"{Project.objects.filter(status='current').count()} ongoing"),
            ("News & stories", Post.objects.count(), "posts", f"{Post.objects.filter(is_published=False).count()} drafts"),
            ("Photos", Photo.objects.count(), "albums", "across all albums"),
            ("Open opportunities", Opportunity.objects.filter(Q(deadline__isnull=True) | Q(deadline__gte=today)).count(), "opportunities", "jobs, internships, tenders"),
        ],
        "reach": Project.objects.aggregate(t=Sum("beneficiary_count"))["t"] or 0,
        "recent_messages": ContactMessage.objects.all()[:5],
        "recent_volunteers": VolunteerApplication.objects.all()[:5],
        "recent_posts": Post.objects.all()[:5],
        "subscribers": Subscriber.objects.count(),
        "quick": [BY_KEY[k] for k in ["posts", "projects", "albums", "opportunities", "pages", "highlights"]],
    })
    return render(request, "dashboard/home.html", ctx)


@staff_required
def item_list(request, key):
    section = get_section(key)
    if section.singleton:
        obj = section.model.load()
        return redirect("dashboard:edit", key=key, pk=obj.pk)
    qs = section.model.objects.all()
    q = (request.GET.get("q") or "").strip()
    if q and section.search:
        cond = Q()
        for f in section.search:
            cond |= Q(**{f"{f}__icontains": q})
        qs = qs.filter(cond)
    active_filters = []
    filter_options = []
    for fname in section.filters:
        field = section.model._meta.get_field(fname)
        val = request.GET.get(fname, "")
        if isinstance(field, models.BooleanField):
            options = [("1", "Yes"), ("0", "No")]
            if val in ("1", "0"):
                qs = qs.filter(**{fname: val == "1"})
        elif isinstance(field, models.ForeignKey):
            options = [(str(o.pk), str(o)) for o in field.related_model.objects.all()]
            if val:
                qs = qs.filter(**{f"{fname}_id": val})
        else:
            options = [(str(k), str(v)) for k, v in field.choices or []]
            if val:
                qs = qs.filter(**{fname: val})
        filter_options.append((fname, field.verbose_name, options, val))
        if val:
            active_filters.append(fname)

    if request.GET.get("export") == "csv" and section.export:
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{key}-{timezone.localdate()}.csv"'
        writer = csv.writer(response)
        names = [f.name for f in section.model._meta.fields]
        writer.writerow(names)
        for obj in qs:
            writer.writerow([getattr(obj, n) for n in names])
        return response

    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    rows = [(obj, [cell(obj, n) for n in section.list_display],
             bool(section.flag) and not getattr(obj, section.flag)) for obj in page]
    can_publish = hasattr(section.model, "is_published") or hasattr(section.model, "is_active")
    headers = [section.field_label(n) for n in section.list_display]
    has_image = hasattr(section.model, "img_src")
    ctx = base_ctx(request, section)
    ctx.update({"page_obj": page, "rows": rows, "headers": headers, "q": q,
                "filter_options": filter_options, "active_filters": active_filters,
                "has_image": has_image, "total": qs.count(), "can_publish": can_publish})
    return render(request, "dashboard/list.html", ctx)


@staff_required
def item_edit(request, key, pk=None):
    section = get_section(key)
    if section.inbox and pk:
        return item_view(request, key, pk)
    if pk is None and not section.can_add:
        raise Http404
    obj = get_object_or_404(section.model, pk=pk) if pk else None
    Form = build_form(section)
    form = Form(request.POST or None, request.FILES or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        obj = form.save()
        messages.success(request, f"{section.singular.capitalize()} saved.")
        if "save_add" in request.POST:
            return redirect("dashboard:add", key=key)
        if "save_continue" in request.POST or section.singleton or (section.photos and pk is None):
            return redirect("dashboard:edit", key=key, pk=obj.pk)
        return redirect("dashboard:list", key=key)
    photos = None
    if obj and section.photos:
        model, fk = section.photos
        photos = model.objects.filter(**{fk: obj})
    ctx = base_ctx(request, section)
    ctx.update({"form": form, "obj": obj, "photos": photos,
                "has_bn": any(n.endswith("_bn") for n in form.fields),
                "public_url": obj.get_absolute_url() if obj and hasattr(obj, "get_absolute_url") else ""})
    return render(request, "dashboard/form.html", ctx)


@staff_required
def item_view(request, key, pk):
    section = get_section(key)
    obj = get_object_or_404(section.model, pk=pk)
    if section.flag and not getattr(obj, section.flag):
        setattr(obj, section.flag, True)
        obj.save(update_fields=[section.flag])
    fields = []
    for f in section.model._meta.fields:
        if f.name in ("id", section.flag):
            continue
        fields.append((f.verbose_name, cell(obj, f.name), f.name))
    ctx = base_ctx(request, section)
    ctx.update({"obj": obj, "fields": fields})
    return render(request, "dashboard/view.html", ctx)


@staff_required
@require_POST
def item_toggle(request, key, pk):
    section = get_section(key)
    obj = get_object_or_404(section.model, pk=pk)
    if section.flag:
        setattr(obj, section.flag, not getattr(obj, section.flag))
        obj.save(update_fields=[section.flag])
        messages.success(request, "Marked as unread." if not getattr(obj, section.flag) else "Marked as done.")
    return redirect("dashboard:list", key=key)


@staff_required
def item_delete(request, key, pk):
    section = get_section(key)
    if section.singleton:
        raise Http404
    obj = get_object_or_404(section.model, pk=pk)
    if request.method == "POST":
        name = str(obj)
        obj.delete()
        messages.success(request, f"Deleted “{name}”.")
        return redirect("dashboard:list", key=key)
    ctx = base_ctx(request, section)
    ctx["obj"] = obj
    return render(request, "dashboard/delete.html", ctx)


@staff_required
@require_POST
def bulk(request, key):
    section = get_section(key)
    ids = request.POST.getlist("ids")
    action = request.POST.get("action")
    qs = section.model.objects.filter(pk__in=ids)
    n = qs.count()
    if not n:
        messages.error(request, "Select at least one row first.")
    elif action == "delete" and not section.singleton:
        qs.delete()
        messages.success(request, f"Deleted {n} item(s).")
    elif action in ("publish", "unpublish"):
        flag = "is_published" if hasattr(section.model, "is_published") else "is_active"
        if hasattr(section.model, flag):
            qs.update(**{flag: action == "publish"})
            messages.success(request, f"Updated {n} item(s).")
    return redirect(request.META.get("HTTP_REFERER") or reverse("dashboard:list", args=[key]))


@staff_required
@require_POST
def photo_upload(request, key, pk):
    section = get_section(key)
    if not section.photos:
        raise Http404
    model, fk = section.photos
    parent = get_object_or_404(section.model, pk=pk)
    files = request.FILES.getlist("photos")
    start = model.objects.filter(**{fk: parent}).count()
    for i, f in enumerate(files):
        if not (f.content_type or "").startswith("image/"):
            continue
        model.objects.create(**{fk: parent, "image": f, "caption": request.POST.get("caption", ""), "order": start + i})
    messages.success(request, f"Uploaded {len(files)} photo(s).")
    return redirect(reverse("dashboard:edit", args=[key, pk]) + "#photos")


@staff_required
@require_POST
def photo_action(request, key, pk, photo_pk):
    section = get_section(key)
    if not section.photos:
        raise Http404
    model, fk = section.photos
    photo = get_object_or_404(model, pk=photo_pk, **{f"{fk}_id": pk})
    if request.POST.get("action") == "delete":
        photo.delete()
        messages.success(request, "Photo removed.")
    else:
        photo.caption = request.POST.get("caption", "")[:200]
        photo.save(update_fields=["caption"])
        messages.success(request, "Caption saved.")
    return redirect(reverse("dashboard:edit", args=[key, pk]) + "#photos")
