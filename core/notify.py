"""Email: SMTP settings from .env or Dashboard → Integrations. Sending never breaks a page."""
import logging
import threading

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils import timezone, translation

log = logging.getLogger("bbf")


def _config():
    from .models import Integration
    cfg = Integration.load()
    host = settings.EMAIL_HOST or cfg.smtp_host
    if not host:
        return None, settings.DEFAULT_FROM_EMAIL, cfg
    if settings.EMAIL_HOST:
        conn = dict(host=settings.EMAIL_HOST, port=settings.EMAIL_PORT, username=settings.EMAIL_HOST_USER,
                    password=settings.EMAIL_HOST_PASSWORD, use_tls=settings.EMAIL_USE_TLS, use_ssl=settings.EMAIL_USE_SSL)
    else:
        conn = dict(host=cfg.smtp_host, port=cfg.smtp_port, username=cfg.smtp_user, password=cfg.smtp_password,
                    use_tls=cfg.smtp_use_tls and cfg.smtp_port != 465, use_ssl=cfg.smtp_port == 465)
    sender = cfg.from_email or settings.DEFAULT_FROM_EMAIL
    return conn, sender, cfg


def connection():
    conn, sender, cfg = _config()
    if conn is None:
        return get_connection(), sender, cfg  # settings.EMAIL_BACKEND (console when SMTP is not set)
    return get_connection("django.core.mail.backends.smtp.EmailBackend", timeout=20, **conn), sender, cfg


def email_ready():
    return _config()[0] is not None


def site_url(request=None):
    if settings.SITE_URL:
        return settings.SITE_URL
    if request is not None:
        return f"{request.scheme}://{request.get_host()}"
    return "http://localhost:8000"


def html_to_text(html):
    """Readable plain-text version of an email (links kept as 'text: url')."""
    import html as h
    import re
    t = re.sub(r"(?is)<(style|script|head).*?</\1>", "", html)
    t = re.sub(r'(?is)<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', lambda m: f"{re.sub('<[^>]+>', '', m.group(2)).strip()}: {m.group(1)}", t)
    t = re.sub(r"(?i)<br\s*/?>|</(p|h1|h2|h3|tr|li|td|div)>", "\n", t)
    t = h.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def send(to, subject, template, ctx, lang="en", conn=None):
    """Render templates/emails/<template>.html (+ plain text) and send. Returns True/False."""
    if not to:
        return False
    try:
        with translation.override(lang):
            html = render_to_string(f"emails/{template}.html", ctx)
        text = html_to_text(html)
        own = conn is None
        if own:
            conn, sender, _ = connection()
        else:
            sender = _config()[1]
        msg = EmailMultiAlternatives(subject, text, sender, [to] if isinstance(to, str) else to, connection=conn)
        msg.attach_alternative(html, "text/html")
        msg.send(fail_silently=False)
        return True
    except Exception:
        log.exception("Email '%s' to %s failed", subject, to)
        return False


def in_background(fn, *args, **kwargs):
    t = threading.Thread(target=fn, args=args, kwargs=kwargs, daemon=True)
    t.start()
    return t


def alert_staff(subject, lines, request=None):
    """Short alert to the staff address set in Integrations."""
    _, _, cfg = _config()
    to = cfg.notify_email
    if not to:
        return
    in_background(send, to, f"[BBF website] {subject}", "alert",
                  {"subject": subject, "lines": lines, "site_url": site_url(request)})


def broadcast_post(post_id, base_url):
    """Email a published news post to every active subscriber (runs in a background thread)."""
    from engage.models import Subscriber
    from .models import Post
    post = Post.objects.filter(pk=post_id).first()
    # claim it atomically first: two threads can never both send
    if not post or not Post.objects.filter(pk=post_id, emailed_at__isnull=True).update(emailed_at=timezone.now()):
        return 0
    conn, _, _ = connection()
    sent = 0
    try:
        conn.open()
        for sub in Subscriber.objects.filter(is_active=True).iterator():
            title = post.title_bn if sub.lang == "bn" and post.title_bn else post.title
            ok = send(sub.email, title, "news", {"post": post, "sub": sub, "base": base_url}, lang=sub.lang, conn=conn)
            sent += int(ok)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    Post.objects.filter(pk=post_id).update(emailed_count=sent)
    log.info("News %s emailed to %s subscribers", post_id, sent)
    return sent
