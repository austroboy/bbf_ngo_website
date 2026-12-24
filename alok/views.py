import json

from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from core.i18n import is_bn

from .engine import answer
from .models import ChatLog

LIMIT = 25          # messages
WINDOW = 15 * 60    # per 15 minutes per visitor


def _client_ip(request):
    fwd = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return (fwd.split(",")[0].strip() if fwd else request.META.get("REMOTE_ADDR", "")) or "unknown"


@require_POST
def ask(request):
    try:
        data = json.loads(request.body.decode() or "{}")
    except ValueError:
        return JsonResponse({"error": "bad request"}, status=400)
    question = str(data.get("message", "")).strip()[:1000]
    if not question:
        return JsonResponse({"error": "empty"}, status=400)
    lang = data.get("lang") if data.get("lang") in ("en", "bn") else ("bn" if is_bn() else "en")
    key = f"alok:rate:{_client_ip(request)}"
    n = cache.get(key, 0)
    if n >= LIMIT:
        msg = ("অনেক প্রশ্ন হয়ে গেছে — কয়েক মিনিট পরে আবার চেষ্টা করুন।" if lang == "bn"
               else "That's a lot of questions — please try again in a few minutes.")
        return JsonResponse({"answer": msg, "source": "limit"}, status=429)
    cache.set(key, n + 1, WINDOW)
    history = data.get("history") if isinstance(data.get("history"), list) else []
    text, source = answer(question, history, lang)
    if not request.session.session_key:
        request.session.save()
    ChatLog.objects.create(session=request.session.session_key or "", lang=lang, question=question,
                           answer=text, source=source)
    return JsonResponse({"answer": text, "source": source})
