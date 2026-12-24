from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import RedirectView
from django.views.static import serve

admin.site.site_header = "Bright Bangladesh Forum — Admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
    path("alok/", include("alok.urls")),
    path("", include("giving.urls")),
    path("", include("engage.urls")),
    path("", include("core.urls")),
    # old addresses from previous versions of the site
    path("what-we-do/", RedirectView.as_view(url="/programs/", permanent=True)),
    path("who-we-are/", RedirectView.as_view(url="/about/", permanent=True)),
    path("team/", RedirectView.as_view(url="/about/#governance", permanent=True)),
    path("current-projects/", RedirectView.as_view(url="/projects/?status=ongoing", permanent=True)),
    path("previous-project/", RedirectView.as_view(url="/projects/?status=completed", permanent=True)),
    path("photo-gallery/", RedirectView.as_view(url="/gallery/", permanent=True)),
    path("opportunities/", RedirectView.as_view(url="/careers/", permanent=True)),
    path("reports/", RedirectView.as_view(url="/transparency/#documents", permanent=True)),
    path("where-we-work/", RedirectView.as_view(url="/impact/#map", permanent=True)),
    path("events/", RedirectView.as_view(url="/news/?kind=event", permanent=True)),
    path("stories/", RedirectView.as_view(url="/news/?kind=story", permanent=True)),
]

handler404 = "core.views.handler404"
handler500 = "core.views.handler500"

# Media files: nginx serves them on the server; Django serves them locally.
urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
