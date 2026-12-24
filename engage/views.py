from django.contrib import messages
from django.core.cache import cache
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from core.i18n import t
from core.models import Opportunity, Publication
from core.notify import alert_staff, in_background, send, site_url

from .forms import (ContactForm, DocumentRequestForm, FeedbackForm, JobApplicationForm, SubscribeForm,
                    VoiceForm, VolunteerForm)
from .models import Feedback, Subscriber


def _throttled(request, key, limit=8, window=600):
    ip = (request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR", ""))
    k = f"form:{key}:{ip}"
    n = cache.get(k, 0)
    if n >= limit:
        return True
    cache.set(k, n + 1, window)
    return False


def _back(request, fallback="/"):
    nxt = request.META.get("HTTP_REFERER") or fallback
    return nxt if url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}) else fallback


def contact(request):
    kind = request.GET.get("type", "general")
    form = ContactForm(request.POST or None, request.FILES or None, initial={"kind": kind})
    if request.method == "POST":
        if _throttled(request, "contact"):
            messages.error(request, t("Too many messages from your connection. Please try again later."))
        elif form.is_valid():
            m = form.save()
            alert_staff(f"{m.get_kind_display()}: {m.subject}", [m.name, m.organisation, m.email, m.phone, m.message[:500]], request)
            messages.success(request, t("Thank you. We received your message and will reply within two working days."))
            return redirect("engage:contact")
    return render(request, "engage/contact.html", {"form": form, "kind": kind})


def volunteer(request):
    form = VolunteerForm(request.POST or None)
    if request.method == "POST" and form.is_valid() and not _throttled(request, "vol"):
        v = form.save()
        alert_staff("New volunteer", [v.name, v.phone, v.email, v.get_interest_display()], request)
        messages.success(request, t("Thank you for offering your time! We will call you soon."))
        return redirect("core:get_involved")
    return render(request, "engage/volunteer.html", {"form": form})


def apply(request, slug=None):
    opp = get_object_or_404(Opportunity, slug=slug, is_published=True) if slug else None
    form = JobApplicationForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid() and not _throttled(request, "cv", 5):
        a = form.save(commit=False)
        a.opportunity = opp
        a.save()
        alert_staff("New CV received", [a.name, a.email, str(opp or "General CV")], request)
        messages.success(request, t("Your application was sent. Good luck! We contact shortlisted candidates."))
        return redirect(opp.get_absolute_url() if opp else "core:careers")
    return render(request, "engage/apply.html", {"form": form, "opp": opp})


def feedback(request):
    form = FeedbackForm(request.POST or None)
    if request.method == "POST" and form.is_valid() and not _throttled(request, "fb"):
        fb = form.save(commit=False)
        if fb.anonymous:
            fb.name, fb.contact = "", ""
        fb.save()
        alert_staff(f"Feedback: {fb.get_category_display()}", [fb.reference, fb.message[:600]], request)
        return render(request, "engage/feedback_done.html", {"fb": fb})
    return render(request, "engage/feedback.html", {"form": form})


def feedback_status(request):
    ref = (request.GET.get("ref") or "").strip().upper()
    fb = Feedback.objects.filter(reference=ref).first() if ref else None
    return render(request, "engage/feedback_status.html", {"ref": ref, "fb": fb})


def request_document(request, pk):
    doc = get_object_or_404(Publication, pk=pk, is_active=True)
    form = DocumentRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid() and not _throttled(request, "doc"):
        r = form.save(commit=False)
        r.document = doc
        r.save()
        alert_staff("Document requested", [doc.title, r.name, r.organisation, r.email, r.purpose], request)
        messages.success(request, t("Request received. We will email you the document after a quick check."))
        return redirect("core:transparency")
    return render(request, "engage/doc_request.html", {"form": form, "doc": doc})


def share_voice(request):
    form = VoiceForm(request.POST or None, request.FILES or None, initial={"group": request.GET.get("group", "women")})
    if request.method == "POST" and form.is_valid() and not _throttled(request, "voice", 5):
        v = form.save(commit=False)
        v.is_active = False
        v.consent = True
        v.submitted_by_public = True
        v.save()
        alert_staff("New voice to review", [v.get_group_display(), v.name, v.quote[:300]], request)
        messages.success(request, t("Thank you for sharing. Our team will review it before it appears on the site."))
        return redirect("core:voices")
    return render(request, "engage/share_voice.html", {"form": form})


@require_POST
def subscribe(request):
    form = SubscribeForm(request.POST)
    if form.is_valid() and not _throttled(request, "sub"):
        lang = "bn" if getattr(request, "LANGUAGE_CODE", "en") == "bn" else "en"
        sub, created = Subscriber.objects.get_or_create(email=form.cleaned_data["email"].lower(),
                                                        defaults={"name": form.cleaned_data.get("name", ""), "lang": lang})
        if not sub.is_active:
            sub.is_active = True
            sub.save(update_fields=["is_active"])
        if created:
            in_background(send, sub.email, t("Welcome to BBF updates"), "welcome", {"sub": sub, "base": site_url(request)}, lang)
        messages.success(request, t("You're subscribed. Every new story will reach your inbox."))
    else:
        messages.error(request, t("Please enter a valid email address."))
    return redirect(_back(request))


def unsubscribe(request, token):
    sub = get_object_or_404(Subscriber, token=token)
    if request.method == "POST":
        sub.is_active = False
        sub.save(update_fields=["is_active"])
        return render(request, "engage/unsubscribed.html", {"sub": sub, "done": True})
    return render(request, "engage/unsubscribed.html", {"sub": sub, "done": False})
