import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from core.i18n import t
from core.models import Integration, Program, Project, SiteSettings
from core.notify import alert_staff, in_background, send, site_url

from . import sslcommerz
from .forms import CampaignForm, DonateForm, resolve_target
from .models import Campaign, Donation, DonationOption, giving_totals

log = logging.getLogger("bbf")


def donor_wall(limit=12):
    return Donation.objects.filter(status="paid", show_on_wall=True, is_anonymous=False).select_related(
        "campaign", "project", "program")[:limit]


# ------------------------------------------------------------------ donate
def donate(request):
    g = request.GET
    initial = {"amount": g.get("amount") or "", "frequency": g.get("frequency") or "once"}
    form = DonateForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        c = form.cleaned_data
        target = resolve_target(c)
        give = c["give_info"]
        d = Donation.objects.create(
            amount=c["amount"], frequency=c["frequency"], option=target["option"], program=target["program"],
            project=target["project"], campaign=target["campaign"],
            purpose=(target["option"].title if target["option"] else ""),
            name=c["name"] if give else "", email=c.get("email") or "", phone=c.get("phone") or "",
            country=c.get("country") or "Bangladesh", is_anonymous=not give,
            show_on_wall=bool(give and c.get("show_on_wall")), message=c.get("message") or "",
            gateway="sslcommerz" if Integration.load().payments_live else "demo",
        )
        base = site_url(request)
        urls = {
            "success": base + reverse("giving:success"),
            "fail": base + reverse("giving:fail"),
            "cancel": base + reverse("giving:cancel"),
            "ipn": base + reverse("giving:ipn"),
        }
        if d.gateway == "demo":
            return redirect("giving:demo", tran_id=d.tran_id)
        try:
            return redirect(sslcommerz.init_payment(d, urls))
        except sslcommerz.GatewayError:
            d.status = "failed"
            d.save(update_fields=["status"])
            messages.error(request, t("The payment service did not respond. Please try again in a minute, or use the bank details below."))
    ctx = {
        "form": form,
        "options": DonationOption.objects.filter(is_active=True).select_related("program"),
        "programs": Program.objects.filter(is_active=True),
        "preset": {
            "option": g.get("option", ""), "program": g.get("program", ""), "project": g.get("project", ""),
            "campaign": g.get("campaign", ""),
        },
        "preset_project": Project.objects.filter(pk=g.get("project")).first() if (g.get("project") or "").isdigit() else None,
        "preset_campaign": Campaign.objects.filter(pk=g.get("campaign"), status="live").first() if (g.get("campaign") or "").isdigit() else None,
        "live": Integration.load().payments_live,
        "wall": donor_wall(8),
        "totals": giving_totals(),
    }
    return render(request, "giving/donate.html", ctx)


def _on_paid(request, d):
    """Receipt email + staff alert, exactly once."""
    data = dict(d.gateway_data or {})
    if data.get("notified"):
        return
    data["notified"] = True
    Donation.objects.filter(pk=d.pk).update(gateway_data=data)
    base = site_url(request)
    if d.email:
        lang = "bn" if getattr(request, "LANGUAGE_CODE", "en") == "bn" else "en"
        in_background(send, d.email, f"Thank you — your donation {d.donation_id}", "receipt",
                      {"d": d, "base": base, "site": SiteSettings.load()}, lang)
    alert_staff(f"New donation ৳{d.amount:,.0f}", [f"ID: {d.donation_id}", f"For: {d.target_label}",
                                                   f"From: {d.display_name}", f"Method: {d.card_type or d.gateway}"], request)


def _find(request):
    tran = request.POST.get("tran_id") or request.GET.get("tran_id") or ""
    return Donation.objects.filter(tran_id=tran).first()


@csrf_exempt
def success(request):
    d = _find(request)
    if not d:
        raise Http404
    val_id = request.POST.get("val_id") or request.GET.get("val_id")
    try:
        ok = sslcommerz.confirm(d, val_id)
    except sslcommerz.GatewayError:
        ok = False
    if ok:
        _on_paid(request, d)
        return redirect(d.get_receipt_url() + "?new=1")
    return render(request, "giving/result.html", {"d": d, "state": "check"})


@csrf_exempt
def fail(request):
    d = _find(request)
    if d and d.status == "pending":
        d.status = "failed"
        d.save(update_fields=["status"])
    return render(request, "giving/result.html", {"d": d, "state": "failed"})


@csrf_exempt
def cancel(request):
    d = _find(request)
    if d and d.status == "pending":
        d.status = "cancelled"
        d.save(update_fields=["status"])
    return render(request, "giving/result.html", {"d": d, "state": "cancelled"})


@csrf_exempt
@require_POST
def ipn(request):
    """Server-to-server notice from SSLCommerz: validate and mark paid even if the donor closed the browser."""
    d = _find(request)
    if not d:
        return HttpResponse("unknown", status=404)
    try:
        if sslcommerz.confirm(d, request.POST.get("val_id")):
            _on_paid(request, d)
            return HttpResponse("OK")
    except sslcommerz.GatewayError:
        return HttpResponse("retry", status=502)
    return HttpResponse("INVALID", status=400)


def demo(request, tran_id):
    """Test checkout used while SSLCommerz keys are not set. No real money moves."""
    d = get_object_or_404(Donation, tran_id=tran_id, gateway="demo")
    if Integration.load().payments_live:
        raise Http404
    if request.method == "POST":
        if request.POST.get("action") == "pay" and d.status == "pending":
            sslcommerz.confirm(d, "DEMO-" + d.tran_id, validator=lambda v: {
                "status": "VALID", "tran_id": d.tran_id, "amount": str(d.amount), "card_type": "DEMO-" + request.POST.get("method", "bkash").upper()})
            _on_paid(request, d)
            return redirect(d.get_receipt_url() + "?new=1")
        d.status = "cancelled"
        d.save(update_fields=["status"])
        return render(request, "giving/result.html", {"d": d, "state": "cancelled"})
    return render(request, "giving/demo.html", {"d": d})


def receipt(request, donation_id, token):
    d = get_object_or_404(Donation, donation_id=donation_id, receipt_token=token)
    return render(request, "giving/receipt.html", {"d": d, "new": request.GET.get("new"), "stages": Donation.STAGES})


def track(request):
    q = (request.GET.get("id") or "").strip().upper()
    d = None
    if q:
        d = Donation.objects.filter(donation_id=q).exclude(status="pending").select_related(
            "allocated_to", "project", "program", "campaign").first()
    return render(request, "giving/track.html", {"q": q, "d": d, "stages": Donation.STAGES})


# ------------------------------------------------------------------ fundraisers
def campaigns(request):
    cat = request.GET.get("category", "")
    qs = Campaign.objects.filter(status__in=["live", "completed"])
    if cat:
        qs = qs.filter(category=cat)
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "giving/campaigns.html", {"page_obj": page, "categories": Campaign.CATEGORIES, "cat": cat})


def campaign(request, slug):
    c = get_object_or_404(Campaign, slug=slug)
    if c.status in ("pending", "rejected") and request.GET.get("t") != c.token and not request.user.is_staff:
        raise Http404
    recent = c.donations.filter(status="paid").order_by("-paid_at")[:10]
    others = Campaign.objects.filter(status="live").exclude(pk=c.pk)[:3]
    return render(request, "giving/campaign.html", {"c": c, "recent": recent, "others": others,
                                                    "amounts": [500, 1000, 2000, 5000]})


def start(request):
    form = CampaignForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.status = "pending"
        c.save()
        alert_staff("New fundraiser to verify", [c.title, f"Goal ৳{c.goal:,.0f}", f"By {c.organizer_name} {c.organizer_phone}"], request)
        if c.organizer_email:
            in_background(send, c.organizer_email, "We received your fundraiser", "campaign_received",
                          {"c": c, "base": site_url(request)})
        return render(request, "giving/started.html", {"c": c})
    return render(request, "giving/start.html", {"form": form})
