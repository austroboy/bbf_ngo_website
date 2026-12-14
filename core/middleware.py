from django.utils import translation

LANGS = ("en", "bn")
COOKIE = "bbf_lang"


class LanguageMiddleware:
    """Public site follows the visitor's EN/BN choice; dashboard and admin stay English."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(("/dashboard/", "/admin/")):
            lang = "en"
        else:
            lang = request.GET.get("lang") or request.COOKIES.get(COOKIE) or "en"
            if lang not in LANGS:
                lang = "en"
        translation.activate(lang)
        request.LANGUAGE_CODE = lang
        response = self.get_response(request)
        response.headers.setdefault("Content-Language", lang)
        if request.GET.get("lang") in LANGS:
            response.set_cookie(COOKIE, request.GET["lang"], max_age=60 * 60 * 24 * 365, samesite="Lax")
        return response
