import csv
from datetime import timedelta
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

from core.models import Post, Project
from core.notify import email_ready, in_background, send, site_url
from engage.models import ContactMessage, DocumentRequest, Feedback, JobApplication, Subscriber, VolunteerApplication
from giving.models import Campaign, Donation

from .models import ActivityLog
from .registry import BY_KEY, grouped

PUBLISH_FLAGS = ("is_published", "is_active")


def staff_required(view):
    @login_required(login_url="dashboard:login")
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


def can_publish(user):
    return user.is_superuser or user.has_perm("dashboard.can_publish")


def log(request, action, section, obj=None, text=""):
    try:
        ActivityLog.objects.create(user=request.user, action=action, section=section.label,
                                   object_repr=(text or str(obj))[:200], object_id=str(getattr(obj, "pk", "") or ""))
    except Exception:
        pass


def inbox_counts():
    return {
        "messages": ContactMessage.objects.filter(is_read=False).count(),
        "volunteers": VolunteerApplication.objects.filter(is_reviewed=False).count(),
        "applications": JobApplication.objects.filter(is_reviewed=False).count(),
        "feedback": Feedback.objects.exclude(status__in=["resolved", "closed"]).count(),
        "docrequests": DocumentRequest.objects.filter(is_approved=False).count(),
        "fundraisers": Campaign.objects.filter(status="pending").count(),
    }


def base_ctx(request, section=None):
    counts = inbox_counts()
    return {"nav": grouped(request.user), "section": section, "badges": counts,
            "unread": sum(counts.values()), "can_publish": can_publish(request.user)}


def get_section(request, key):
    section = BY_KEY.get(key)
    if not section:
        raise Http404("Unknown section")
    if not section.allowed(request.user):
        raise PermissionDenied
    return section


class LoginView(auth_views.LoginView):
    template_name = "dashboard/login.html"
    redirect_authenticated_user = True


def build_form(section):
    model = section.model
    widgets = {}
    for f in model._meta.get_fields():
        if not getattr(f, "editable", False) or f.auto_created:
            continue
        base = f.name[:-3] if f.name.endswith("_bn") else f.name
        if isinstance(f, models.DateTimeField):
            widgets[f.name] = forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")
        elif isinstance(f, models.DateField):
            widgets[f.name] = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
        elif isinstance(f, models.TextField):
            attrs = {"rows": 8 if base in section.rich else 4}
            if base in section.rich:
                attrs["data-rich"] = "1"
            widgets[f.name] = forms.Textarea(attrs=attrs)
        elif isinstance(f, models.ImageField):
            widgets[f.name] = forms.ClearableFileInput(attrs={"accept": "image/*", "data-preview": "1"})
        elif "password" in f.name or f.name == "gemini_api_key":
            widgets[f.name] = forms.PasswordInput(render_value=True, attrs={"autocomplete": "new-password"})
    if section.fields:
        names = list(section.fields)
    else:
        names = [f.name for f in model._meta.get_fields()
                 if getattr(f, "editable", False) and not f.auto_created and f.name not in section.exclude
                 and f.concrete and not f.many_to_many and not isinstance(f, (models.AutoField, models.BigAutoField))]

        def rank(name):
            if name in ("title", "name", "question"):
                return 0
            if name in ("image", "image_url", "hero_image", "hero_image_url", "attachment", "file", "cv", "proof"):
                return 3
            if name.startswith(("is_", "show_", "accepts_", "email_subscribers")) or name == "order":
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
    value = getattr(obj, name, "")
    display = getattr(obj, f"get_{name}_display", None)
    if callable(display):
        return display()
    if isinstance(value, models.Model):
        return str(value)
    return value


@staff_required
def home(request):
    today = timezone.localdate()
    month = today.replace(day=1)
    paid = Donation.objects.filter(status="paid")
    tiles = [
        ("posts", "add", "Write news", "খবর লিখুন", "news", "green"),
        ("albums", "list", "Add photos", "ছবি যোগ করুন", "image", "sky"),
        ("updates", "add", "Project update", "প্রকল্পের আপডেট", "track", "teal"),
        ("donations", "list", "Donations", "অনুদান দেখুন", "heart", "sun"),
        ("fundraisers", "list", "Approve fundraisers", "ফান্ডরেইজার যাচাই", "gift", "coral"),
        ("messages", "list", "Messages", "বার্তা", "mail", "lilac"),
        ("feedback", "list", "Complaints", "অভিযোগ", "shield", "coral"),
        ("voices", "add", "Add a voice", "কণ্ঠস্বর যোগ", "quote", "sun"),
        ("projects", "list", "Projects", "প্রকল্প", "folder", "green"),
        ("careers", "add", "Post a job", "চাকরির বিজ্ঞপ্তি", "briefcase", "sky"),
        ("settings", "list", "Contact & settings", "যোগাযোগ ও সেটিংস", "settings", "teal"),
        ("alok", "list", "Teach ALOK", "ALOK-কে শেখান", "sparkle", "lilac"),
    ]
    tiles = [t for t in tiles if BY_KEY[t[0]].allowed(request.user)]
    ctx = base_ctx(request)
    ctx.update({
        "tiles": tiles,
        "money": {
            "total": paid.aggregate(s=Sum("amount"))["s"] or 0,
            "month": paid.filter(paid_at__date__gte=month).aggregate(s=Sum("amount"))["s"] or 0,
            "count": paid.count(),
            "monthly": paid.filter(frequency="monthly").values("email").distinct().count(),
        },
        "recent_donations": paid.order_by("-paid_at")[:6],
        "recent_messages": ContactMessage.objects.all()[:5],
        "pending_campaigns": Campaign.objects.filter(status="pending")[:5],
        "open_feedback": Feedback.objects.exclude(status__in=["resolved", "closed"])[:5],
        "recent_posts": Post.objects.all()[:5],
        "subscribers": Subscriber.objects.filter(is_active=True).count(),
        "projects": Project.objects.filter(status="ongoing").count(),
        "email_ok": email_ready(),
        "activity": ActivityLog.objects.select_related("user")[:8] if request.user.is_superuser else [],
        "week_donations": paid.filter(paid_at__gte=timezone.now() - timedelta(days=7)).count(),
    })
    return render(request, "dashboard/home.html", ctx)


def _filtered(section, request):
    qs = section.model.objects.all()
    q = (request.GET.get("q") or "").strip()
    if q and section.search:
        cond = Q()
        for f in section.search:
            cond |= Q(**{f"{f}__icontains": q})
        qs = qs.filter(cond)
    active, options_all = [], []
    for fname in section.filters:
        field = section.model._meta.get_field(fname)
        val = request.GET.get(fname, "")
        if isinstance(field, models.BooleanField):
            options = [("1", "Yes"), ("0", "No")]
            if val in ("1", "0"):
                qs = qs.filter(**{fname: val == "1"})
        elif isinstance(field, models.ForeignKey):
            options = [(str(o.pk), str(o)[:60]) for o in field.related_model.objects.all()[:200]]
            if val:
                qs = qs.filter(**{f"{fname}_id": val})
        else:
            options = [(str(k), str(v)) for k, v in field.choices or []]
            if val:
                qs = qs.filter(**{fname: val})
        options_all.append((fname, field.verbose_name, options, val))
        if val:
            active.append(fname)
    return qs, q, active, options_all


@staff_required
def item_list(request, key):
    section = get_section(request, key)
    if section.singleton:
        obj = section.model.load()
        return redirect("dashboard:edit", key=key, pk=obj.pk)
    qs, q, active, filter_options = _filtered(section, request)
    if request.GET.get("export") == "csv" and section.export:
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{key}-{timezone.localdate()}.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        names = [f.name for f in section.model._meta.fields if f.name not in ("gateway_data", "token", "receipt_token")]
        writer.writerow(names)
        for obj in qs.iterator():
            writer.writerow([cell(obj, n) for n in names])
        log(request, "export", section, text=f"{qs.count()} rows")
        return response
    page = Paginator(qs, 25).get_page(request.GET.get("page"))
    rows = [(obj, [cell(obj, n) for n in section.list_display], bool(section.flag) and not getattr(obj, section.flag))
            for obj in page]
    flag = next((f for f in PUBLISH_FLAGS if hasattr(section.model, f)), None)
    ctx = base_ctx(request, section)
    ctx.update({"page_obj": page, "rows": rows, "headers": [section.field_label(n) for n in section.list_display],
                "q": q, "filter_options": filter_options, "active_filters": active,
                "has_image": hasattr(section.model, "img_src"), "total": qs.count(),
                "bulk_publish": bool(flag) and ctx["can_publish"]})
    if key == "donations":
        ctx["sum"] = qs.filter(status="paid").aggregate(s=Sum("amount"))["s"] or 0
    return render(request, "dashboard/list.html", ctx)


def _after_save(request, section, obj, before):
    """Side effects for a few sections."""
    if section.key == "docrequests" and obj.is_approved and not before.get("is_approved"):
        doc = obj.document
        link = doc.file.url if doc.file else doc.link
        if link and link.startswith("/"):
            link = site_url(request) + link
        if link and obj.email:
            in_background(send, obj.email, f"Document: {doc.title}", "document", {"r": obj, "doc": doc, "link": link,
                                                                               "base": site_url(request)})
            messages.info(request, f"The document link is being emailed to {obj.email}.")
        elif not link:
            messages.error(request, "This document has no file or link yet. Upload it in Documents & reports, then email it.")
    if section.key == "fundraisers" and obj.status == "live" and before.get("status") == "pending" and obj.organizer_email:
        in_background(send, obj.organizer_email, "Your fundraiser is live", "campaign_live",
                      {"c": obj, "base": site_url(request)})
    if section.key == "donations" and obj.stage != before.get("stage") and obj.email and obj.status == "paid":
        in_background(send, obj.email, f"Update on your donation {obj.donation_id}", "donation_stage",
                      {"d": obj, "base": site_url(request)})


@staff_required
def item_edit(request, key, pk=None):
    section = get_section(request, key)
    if section.inbox and pk:
        return item_view(request, key, pk)
    if pk is None and not section.can_add:
        raise Http404
    obj = get_object_or_404(section.model, pk=pk) if pk else None
    before = {f.name: getattr(obj, f.name, None) for f in section.model._meta.concrete_fields} if obj else {}
    Form = build_form(section)
    form = Form(request.POST or None, request.FILES or None, instance=obj)
    flag = next((f for f in PUBLISH_FLAGS if f in form.fields), None)
    if flag and not can_publish(request.user):
        form.fields[flag].disabled = True
        form.fields[flag].help_text = "An approver will publish this."
        if obj is None:
            form.initial[flag] = False
    if request.method == "POST" and form.is_valid():
        new = obj is None
        obj = form.save()
        log(request, "add" if new else "edit", section, obj)
        _after_save(request, section, obj, before)
        msg = f"{section.singular.capitalize()} saved."
        if flag and not can_publish(request.user) and not getattr(obj, flag):
            msg += " It is waiting for an approver to publish it."
        messages.success(request, msg)
        if "save_add" in request.POST:
            return redirect("dashboard:add", key=key)
        if "save_continue" in request.POST or section.singleton or (section.photos and new):
            return redirect("dashboard:edit", key=key, pk=obj.pk)
        return redirect("dashboard:list", key=key)
    photos = None
    if obj and section.photos:
        model, fk = section.photos
        photos = model.objects.filter(**{fk: obj})
    readonly = [(section.field_label(n), cell(obj, n)) for n in section.readonly] if obj else []
    ctx = base_ctx(request, section)
    ctx.update({"form": form, "obj": obj, "photos": photos, "readonly": readonly,
                "has_bn": any(n.endswith("_bn") for n in form.fields),
                "public_url": obj.get_absolute_url() if obj and hasattr(obj, "get_absolute_url") else ""})
    if key == "donations" and obj:
        ctx["public_url"] = obj.get_receipt_url()
    if key == "integrations":
        from django.conf import settings
        ctx["env"] = {"Gemini key in .env": bool(settings.GEMINI_API_KEY),
                      "SSLCommerz in .env": bool(settings.SSLCOMMERZ_STORE_ID),
                      "SMTP in .env": bool(settings.EMAIL_HOST)}
    return render(request, "dashboard/form.html", ctx)


@staff_required
def item_view(request, key, pk):
    section = get_section(request, key)
    obj = get_object_or_404(section.model, pk=pk)
    if section.flag and not getattr(obj, section.flag):
        setattr(obj, section.flag, True)
        obj.save(update_fields=[section.flag])
    fields = []
    for f in section.model._meta.fields:
        if f.name in ("id", section.flag, "token"):
            continue
        val = cell(obj, f.name)
        url = getattr(val, "url", None) if isinstance(f, models.FileField) and val else None
        fields.append((f.verbose_name, url and "" or val, url))
    ctx = base_ctx(request, section)
    ctx.update({"obj": obj, "fields": fields})
    return render(request, "dashboard/view.html", ctx)


@staff_required
@require_POST
def item_toggle(request, key, pk):
    section = get_section(request, key)
    obj = get_object_or_404(section.model, pk=pk)
    if section.flag:
        setattr(obj, section.flag, not getattr(obj, section.flag))
        obj.save(update_fields=[section.flag])
        messages.success(request, "Marked as unread." if not getattr(obj, section.flag) else "Marked as done.")
    return redirect("dashboard:list", key=key)


@staff_required
def item_delete(request, key, pk):
    section = get_section(request, key)
    if not section.can_delete:
        raise Http404
    obj = get_object_or_404(section.model, pk=pk)
    if request.method == "POST":
        name = str(obj)
        log(request, "delete", section, obj, name)
        obj.delete()
        messages.success(request, f"Deleted “{name}”.")
        return redirect("dashboard:list", key=key)
    ctx = base_ctx(request, section)
    ctx["obj"] = obj
    return render(request, "dashboard/delete.html", ctx)


@staff_required
@require_POST
def bulk(request, key):
    section = get_section(request, key)
    ids = request.POST.getlist("ids")
    action = request.POST.get("action")
    qs = section.model.objects.filter(pk__in=ids)
    n = qs.count()
    if not n:
        messages.error(request, "Select at least one row first.")
    elif action == "delete" and section.can_delete:
        log(request, "delete", section, text=f"{n} items (bulk)")
        qs.delete()
        messages.success(request, f"Deleted {n} item(s).")
    elif action in ("publish", "unpublish") and can_publish(request.user):
        flag = next((f for f in PUBLISH_FLAGS if hasattr(section.model, f)), None)
        if flag:
            # save one by one so signals (e.g. news email) run
            for obj in qs:
                setattr(obj, flag, action == "publish")
                obj.save()
            log(request, action, section, text=f"{n} items")
            messages.success(request, f"Updated {n} item(s).")
    return redirect(request.META.get("HTTP_REFERER") or reverse("dashboard:list", args=[key]))


@staff_required
@require_POST
def photo_upload(request, key, pk):
    section = get_section(request, key)
    if not section.photos:
        raise Http404
    model, fk = section.photos
    parent = get_object_or_404(section.model, pk=pk)
    files = request.FILES.getlist("photos")
    start = model.objects.filter(**{fk: parent}).count()
    done = 0
    for i, f in enumerate(files[:60]):
        if not (f.content_type or "").startswith("image/"):
            continue
        model.objects.create(**{fk: parent, "image": f, "caption": request.POST.get("caption", "")[:200], "order": start + i})
        done += 1
    log(request, "photos", section, parent, f"{done} photos → {parent}")
    messages.success(request, f"Uploaded {done} photo(s).")
    return redirect(reverse("dashboard:edit", args=[key, pk]) + "#photos")


@staff_required
@require_POST
def photo_action(request, key, pk, photo_pk):
    section = get_section(request, key)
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


@staff_required
@require_POST
def resend_post(request, pk):
    """Email a published post to subscribers again (e.g. after fixing SMTP)."""
    get_section(request, "posts")
    if not can_publish(request.user):
        raise PermissionDenied
    post = get_object_or_404(Post, pk=pk, is_published=True)
    Post.objects.filter(pk=pk).update(emailed_at=None, emailed_count=0)
    from core.notify import broadcast_post
    in_background(broadcast_post, post.pk, site_url(request))
    log(request, "email", BY_KEY["posts"], post)
    messages.success(request, f"Sending “{post.title[:50]}” to {Subscriber.objects.filter(is_active=True).count()} subscribers.")
    return redirect("dashboard:edit", key="posts", pk=pk)


@staff_required
@require_POST
def test_integration(request, what):
    if not request.user.is_superuser:
        raise PermissionDenied
    if what == "email":
        to = request.POST.get("to") or request.user.email
        ok = send(to, "BBF website — test email", "alert",
                  {"subject": "Test email", "lines": ["SMTP is working."], "site_url": site_url(request)})
        (messages.success if ok else messages.error)(request, f"Test email {'sent to ' + to if ok else 'failed — check SMTP settings and the log file data/bbf.log'}.")
    elif what == "alok":
        from alok.engine import answer
        text, source = answer("What is Bright Bangladesh Forum? Answer in one sentence.", [], "en")
        if source == "gemini":
            messages.success(request, "Gemini answered: " + text[:200])
        else:
            messages.error(request, "Gemini did not answer (using the offline FAQ fallback). Check the API key and model.")
    elif what == "payment":
        from core.models import Integration
        cfg = Integration.load()
        if cfg.payments_live:
            messages.success(request, f"SSLCommerz keys present ({'sandbox' if cfg.ssl_sandbox else 'LIVE'} mode). Make a ৳10 test donation to confirm.")
        else:
            messages.error(request, "No SSLCommerz keys yet — the Donate page uses a safe demo checkout.")
    return redirect("dashboard:edit", key="integrations", pk=1)
