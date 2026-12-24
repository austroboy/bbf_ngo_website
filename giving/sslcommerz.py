"""SSLCommerz payment gateway (API v4) — session init and server-side validation.

Docs: https://developer.sslcommerz.com/doc/v4/
Without a store ID/password the site runs a clearly-labelled demo gateway instead.
"""
import json
import logging
import ssl
import urllib.parse
import urllib.request
from decimal import Decimal

from core.models import Integration

log = logging.getLogger("bbf")

SANDBOX = "https://sandbox.sslcommerz.com"
LIVE = "https://securepay.sslcommerz.com"


class GatewayError(Exception):
    pass


def _ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _base(cfg):
    return SANDBOX if cfg.ssl_sandbox else LIVE


def init_payment(donation, urls):
    """Create a payment session. Returns the GatewayPageURL to redirect the donor to."""
    cfg = Integration.load()
    if not cfg.payments_live:
        raise GatewayError("not-configured")
    data = {
        "store_id": cfg.ssl_store,
        "store_passwd": cfg.ssl_password,
        "total_amount": f"{Decimal(donation.amount):.2f}",
        "currency": donation.currency,
        "tran_id": donation.tran_id,
        "success_url": urls["success"],
        "fail_url": urls["fail"],
        "cancel_url": urls["cancel"],
        "ipn_url": urls["ipn"],
        "cus_name": (donation.name or "Anonymous Donor")[:50],
        "cus_email": donation.email or "donor@brightbangladeshforum.org",
        "cus_phone": donation.phone or "01700000000",
        "cus_add1": "Chattogram",
        "cus_city": "Chattogram",
        "cus_country": donation.country or "Bangladesh",
        "shipping_method": "NO",
        "num_of_item": 1,
        "product_name": (donation.target_label or "Donation")[:100],
        "product_category": "Donation",
        "product_profile": "non-physical-goods",
        "value_a": donation.donation_id,
        "value_b": donation.frequency,
    }
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(_base(cfg) + "/gwprocess/v4/api.php", data=body, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30, context=_ctx()) as r:
            res = json.loads(r.read().decode() or "{}")
    except Exception as e:  # network / JSON
        log.exception("SSLCommerz init failed for %s", donation.tran_id)
        raise GatewayError(str(e))
    if res.get("status") != "SUCCESS" or not res.get("GatewayPageURL"):
        log.warning("SSLCommerz init refused %s: %s", donation.tran_id, res.get("failedreason"))
        raise GatewayError(res.get("failedreason") or "gateway refused")
    donation.gateway_data = {"session": res.get("sessionkey", "")}
    donation.save(update_fields=["gateway_data"])
    return res["GatewayPageURL"]


def validate(val_id):
    """Ask SSLCommerz whether a payment is genuine. Returns the validation dict or raises."""
    cfg = Integration.load()
    q = urllib.parse.urlencode({"val_id": val_id, "store_id": cfg.ssl_store, "store_passwd": cfg.ssl_password,
                                "format": "json"})
    url = _base(cfg) + "/validator/api/validationserverAPI.php?" + q
    try:
        with urllib.request.urlopen(url, timeout=30, context=_ctx()) as r:
            return json.loads(r.read().decode() or "{}")
    except Exception as e:
        log.exception("SSLCommerz validation failed for %s", val_id)
        raise GatewayError(str(e))


def confirm(donation, val_id, validator=None):
    """Validate and mark a donation as paid. Safe to call more than once (success page + IPN)."""
    from django.utils import timezone
    if donation.status == "paid":
        return True
    if not val_id:
        return False
    data = (validator or validate)(val_id)
    status = data.get("status")
    ok = (
        status in ("VALID", "VALIDATED")
        and data.get("tran_id") == donation.tran_id
        and Decimal(str(data.get("currency_amount") or data.get("amount") or "0")) >= Decimal(donation.amount)
    )
    if not ok:
        log.warning("Payment not valid for %s: %s", donation.tran_id, status)
        return False
    donation.status = "paid"
    donation.paid_at = timezone.now()
    donation.val_id = val_id
    donation.bank_tran_id = data.get("bank_tran_id", "")[:80]
    donation.card_type = data.get("card_type", "")[:60]
    donation.gateway_data = {k: data.get(k) for k in ("status", "amount", "currency", "card_type", "card_brand",
                                                      "bank_tran_id", "tran_date", "risk_level")}
    donation.save()
    return True
