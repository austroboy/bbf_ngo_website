"""Tiny EN→BN translation layer for interface text (content uses *_bn model fields)."""
from django.utils.translation import get_language

from .i18n_bn import BN

DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
MONTHS = {
    "January": "জানুয়ারি", "February": "ফেব্রুয়ারি", "March": "মার্চ", "April": "এপ্রিল",
    "May": "মে", "June": "জুন", "July": "জুলাই", "August": "আগস্ট", "September": "সেপ্টেম্বর",
    "October": "অক্টোবর", "November": "নভেম্বর", "December": "ডিসেম্বর",
    "Jan": "জানু", "Feb": "ফেব্রু", "Mar": "মার্চ", "Apr": "এপ্রিল", "Jun": "জুন", "Jul": "জুলাই",
    "Aug": "আগস্ট", "Sep": "সেপ্টে", "Oct": "অক্টো", "Nov": "নভে", "Dec": "ডিসে",
}
DAYS = {"Sunday": "রবিবার", "Monday": "সোমবার", "Tuesday": "মঙ্গলবার", "Wednesday": "বুধবার",
        "Thursday": "বৃহস্পতিবার", "Friday": "শুক্রবার", "Saturday": "শনিবার"}


def is_bn():
    return (get_language() or "en").startswith("bn")


def t(text):
    if not is_bn():
        return text
    return BN.get(text, text)


def bn_digits(value):
    return str(value).translate(DIGITS)


def localize_date_text(text):
    """'April 2023' → 'এপ্রিল ২০২৩' (only when Bangla is active)."""
    if not is_bn() or not text:
        return text
    out = str(text)
    for en in sorted(list(MONTHS) + list(DAYS), key=len, reverse=True):
        out = out.replace(en, MONTHS.get(en) or DAYS.get(en))
    return bn_digits(out)


def tr(obj, field):
    """Bangla version of a model field when Bangla is active and filled in, else English."""
    if obj is None:
        return ""
    if is_bn():
        val = getattr(obj, f"{field}_bn", "")
        if val:
            return val
    return getattr(obj, field, "") or ""
