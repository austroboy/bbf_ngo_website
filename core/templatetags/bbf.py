import re

from django import template
from django.utils.html import escape, format_html, linebreaks
from django.utils.safestring import mark_safe

from core import i18n

register = template.Library()


@register.simple_tag(name="t")
def t_tag(text):
    return i18n.t(text)


@register.filter(name="t")
def t_filter(text):
    return i18n.t(str(text))


@register.filter
def tr(obj, field):
    return i18n.tr(obj, field)


@register.filter
def trlines(obj, field):
    return [x.strip() for x in (i18n.tr(obj, field) or "").splitlines() if x.strip()]


@register.filter
def num(value):
    try:
        from django.contrib.humanize.templatetags.humanize import intcomma
        value = intcomma(value)
    except Exception:
        pass
    return i18n.bn_digits(value) if i18n.is_bn() else value


@register.filter
def ld(value, fmt="j F Y"):
    """Localized date: Bangla month names and digits when Bangla is active."""
    if not value:
        return ""
    from django.utils.dateformat import format as dformat
    from django.utils import timezone
    import datetime
    if isinstance(value, datetime.datetime) and timezone.is_aware(value):
        value = timezone.localtime(value)
    from django.utils import translation
    with translation.override("en"):
        out = dformat(value, fmt)
    return i18n.localize_date_text(out)


@register.filter
def ltext(value):
    return i18n.localize_date_text(value)


@register.filter
def duration(obj):
    start = i18n.tr(obj, "start_label")
    end = i18n.tr(obj, "end_label")
    out = f"{start} – {end}" if start and end else (start or end)
    return i18n.localize_date_text(out)


@register.filter
def choice(obj, field):
    return i18n.t(getattr(obj, f"get_{field}_display")())

# 24x24 stroke icons (drawn for this project, 1.6px strokes)
ICONS = {
    "women": '<circle cx="12" cy="8" r="4"/><path d="M12 12v9M8.5 17.5h7"/>',
    "child": '<circle cx="12" cy="5.5" r="2.5"/><path d="M12 8v6M8 10.5l4 1.5 4-1.5M9.5 21l2.5-7 2.5 7"/>',
    "vote": '<path d="M4 13h16v7H4zM8 13V4h8v9"/><path d="M10 8l1.5 1.5L14 7"/>',
    "access": '<circle cx="11" cy="4.5" r="2"/><path d="M11 7v6h5l2 6"/><path d="M8.2 11.2A5.5 5.5 0 1 0 15 18.5"/>',
    "health": '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/><path d="M9 11h6M12 8v6"/>',
    "fish": '<path d="M3 12c3-4 8-6 13-3l4-3v12l-4-3c-5 3-10 1-13-3z"/><circle cx="14" cy="11" r=".8"/>',
    "book": '<path d="M4 5.5C6.5 4 9.5 4 12 5.5v14C9.5 18 6.5 18 4 19.5zM20 5.5C17.5 4 14.5 4 12 5.5v14c2.5-1.5 5.5-1.5 8 0z"/>',
    "home": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
    "hand": '<path d="M7 12V6.5a1.5 1.5 0 0 1 3 0V11M10 11V5a1.5 1.5 0 0 1 3 0v6M13 11V6a1.5 1.5 0 0 1 3 0v7"/><path d="M16 11.5a1.5 1.5 0 0 1 3 0V14a7 7 0 0 1-7 7h-.5A6.5 6.5 0 0 1 5 14.5L4 11a1.5 1.5 0 0 1 3 0"/>',
    "folder": '<path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v10a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z"/>',
    "news": '<path d="M4 5h13v14H5a1 1 0 0 1-1-1zM17 9h3v9a1 1 0 0 1-2 0"/><path d="M7 8h7M7 11.5h7M7 15h4"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8" r="1.2"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="1.5"/><path d="M9 7V5h6v2M3 12.5h18"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="1.5"/><circle cx="9" cy="9.5" r="1.8"/><path d="M21 16l-5-5-9 9"/>',
    "play": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>',
    "star": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8L3.5 9.7l5.9-.8z"/>',
    "chart": '<path d="M4 20V4M4 20h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "quote": '<path d="M5 18c2-1.5 3-3.5 3-6V7H4v5h4M15 18c2-1.5 3-3.5 3-6V7h-4v5h4"/>',
    "handshake": '<path d="M2 11l4-4 4 2 3-2 4 1 5 3M2 11l6 6c1 1 2 1 3 0l1-1M22 11l-6 6M8 13l3 3M11 12l3 3M14 11l3 3"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14a6.5 6.5 0 0 1 3.5 6"/>',
    "heart": '<path d="M12 20s-7.5-4.6-7.5-10.2A4.2 4.2 0 0 1 12 7.3a4.2 4.2 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="M3.5 6l8.5 7 8.5-7"/>',
    "at": '<circle cx="12" cy="12" r="3.5"/><path d="M15.5 12v1.5a2.5 2.5 0 0 0 5 0V12a8.5 8.5 0 1 0-3.3 6.7"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M2.5 12h3M18.5 12h3M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/>',
    "grid": '<rect x="3.5" y="3.5" width="7" height="7" rx="1"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><rect x="3.5" y="13.5" width="7" height="7" rx="1"/><rect x="13.5" y="13.5" width="7" height="7" rx="1"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "pin": '<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 0 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="1.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "external": '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13 7l4 4"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "logout": '<path d="M15 4h4a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-4M10 8l-4 4 4 4M6 12h10"/>',
    "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    "chevron-r": '<path d="M9 6l6 6-6 6"/>',
    "chevron": '<path d="M6 9l6 6 6-6"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "leaf": '<path d="M5 19c0-8 5-14 15-15-1 10-7 15-15 15z"/><path d="M5 19l8-8"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M2.5 12H5M19 12h2.5M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/>',
    "drop": '<path d="M12 3c3.5 4.5 6 7.6 6 11a6 6 0 0 1-12 0c0-3.4 2.5-6.5 6-11z"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "school": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5"/>',
    "gift": '<rect x="3" y="8" width="18" height="5" rx="1"/><path d="M5 13v8h14v-8M12 8v13M12 8c-2-4-7-4-6-1 .6 1.6 3.5 1 6 1zm0 0c2-4 7-4 6-1-.6 1.6-3.5 1-6 1z"/>',
    "lock": '<rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5"/>',
    "track": '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.5 6H15a3 3 0 0 1 0 6H9a3 3 0 0 0 0 6h6.5"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/>',
    "volume": '<path d="M4 9.5h4l5-4v13l-5-4H4z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/>',
    "send": '<path d="M4 12l16-8-6 16-2.5-6.5z"/><path d="M11.5 13.5L20 4"/>',
    "sparkle": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "map": '<path d="M9 4L3 6.5v13.5L9 17.5l6 2.5 6-2.5V4l-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
    "present": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 20h8M10 8l4 2-4 2z"/>',
    "text": '<path d="M4 7V5h11v2M9.5 5v14M7 19h5M14 12v-1.5h7V12M17.5 10.5V19M16 19h3"/>',
    "wallet": '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18M16 15h2"/>',
    "card": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M2.5 10h19M6 15h4"/>',
    "bank": '<path d="M3 9l9-5 9 5M5 9v9M9.5 9v9M14.5 9v9M19 9v9M3 20h18"/>',
    "phone-pay": '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10.5 18.5h3M9.5 9.5l2 2 3.5-3.5"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.1"/>',
    "verified": '<path d="M12 2.5l2.4 1.8 3-.2.9 2.9 2.5 1.7-1 2.8 1 2.8-2.5 1.7-.9 2.9-3-.2L12 21.5l-2.4-1.8-3 .2-.9-2.9-2.5-1.7 1-2.8-1-2.8 2.5-1.7.9-2.9 3 .2z"/><path d="M8.5 12l2.3 2.3L15.5 9.6"/>',
    "print": '<path d="M7 9V3h10v6M7 17H4v-7h16v7h-3"/><rect x="7" y="14" width="10" height="7"/>',
    "copy": '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "facebook": '<path d="M14 21v-7.5h2.6l.4-3H14V8.6c0-.9.3-1.5 1.6-1.5H17V4.4A20 20 0 0 0 14.8 4.3c-2.3 0-3.8 1.4-3.8 3.9v2.3H8.5v3H11V21"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9.2l5 2.8-5 2.8z"/>',
    "linkedin": '<rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path d="M8 10.5V16M8 7.8v.1M11.5 16v-5.5M11.5 13c0-1.6 1-2.6 2.3-2.6S16 11.2 16 13v3"/>',
    "x": '<path d="M4 4l16 16M20 4L4 20"/>',
}


@register.simple_tag
def icon(name, size=20, cls=""):
    body = ICONS.get(name, ICONS["star"])
    return mark_safe(
        f'<svg class="ico {escape(cls)}" width="{int(size)}" height="{int(size)}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'
    )


TAG_RE = re.compile(r"<(p|div|h[1-6]|ul|ol|br|img|blockquote|table|figure)\b", re.I)
SCRIPT_RE = re.compile(r"<(script|style|iframe(?![^>]*(youtube\.com|google\.com/maps)))[^>]*>.*?</\1\s*>", re.I | re.S)
EVENT_RE = re.compile(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", re.I)


@register.filter
def markup(value):
    """Render rich HTML from the dashboard editor, or plain text with paragraphs."""
    if not value:
        return ""
    if TAG_RE.search(value):
        value = SCRIPT_RE.sub("", value)
        value = EVENT_RE.sub("", value)
        value = re.sub(r"javascript:", "", value, flags=re.I)
        return mark_safe(value)
    return mark_safe(linebreaks(escape(value)))


@register.filter
def lines(value):
    return [x.strip() for x in (value or "").splitlines() if x.strip()]


@register.filter
def is_bool(value):
    return isinstance(value, bool)


@register.filter
def is_date(value):
    return hasattr(value, "strftime")


@register.simple_tag(takes_context=True)
def qs_replace(context, **kwargs):
    q = context["request"].GET.copy()
    for k, v in kwargs.items():
        if v in (None, ""):
            q.pop(k, None)
        else:
            q[k] = v
    q.pop("page", None) if "page" not in kwargs else None
    s = q.urlencode()
    return f"?{s}" if s else "?"


@register.filter
def initials(value):
    return "".join(w[0] for w in str(value).split()[:2]).upper()


@register.simple_tag
def bn_year(value):
    return i18n.bn_digits(value) if i18n.is_bn() else value


@register.filter
def split(value, sep=","):
    return [x.strip() for x in str(value).split(sep) if x.strip()]


@register.filter
def pairs(value):
    out = []
    for item in str(value).split("|"):
        if ":" in item:
            k, v = item.split(":", 1)
            out.append((k.strip(), v.strip()))
    return out


@register.filter
def money(value):
    return num(value)


@register.filter
def get_item(d, key):
    try:
        return d.get(key)
    except AttributeError:
        return None


@register.simple_tag(name="echo")
def echo_tag(text):
    """The same phrase in the *other* language (Bangla under English headings, English under Bangla)."""
    from core.i18n import BN, is_bn
    if is_bn():
        return text
    return BN.get(text, "")


@register.filter
def months_pct(project):
    """How far through its planned period a project is (0–100), from 'Month YYYY' labels."""
    import datetime
    months = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
              "november", "december"]

    def parse(label):
        try:
            m, y = (label or "").split()
            return int(y) * 12 + months.index(m.lower())
        except Exception:
            return None
    a, b = parse(project.start_label), parse(project.end_label)
    if a is None or b is None or b <= a:
        return None
    today = datetime.date.today()
    now = today.year * 12 + today.month - 1
    return max(0, min(100, round((now - a) * 100 / (b - a))))
