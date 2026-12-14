from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from news import views as news_views

admin.site.site_header = "Bright Bangladesh Forum — Admin"
admin.site.site_title = "BBF Admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dashboard/", include("dashboard.urls")),
    path("projects/", include("projects.urls")),
    path("news/", include("news.urls")),
    path("events/", news_views.post_list, {"preset": "event"}, name="events"),
    path("stories/", news_views.post_list, {"preset": "story"}, name="stories"),
    path("press/", news_views.post_list, {"preset": "press"}, name="press"),
    path("gallery/", include("gallery.urls")),
    path("opportunities/", include("careers.urls")),
    # friendly redirects from the old WordPress addresses
    path("who-we-are/", RedirectView.as_view(url="/about/", permanent=True)),
    path("about/committee/", RedirectView.as_view(url="/team/", permanent=True)),
    path("current-projects/", RedirectView.as_view(url="/projects/", permanent=True)),
    path("previous-project/", RedirectView.as_view(url="/projects/#completed", permanent=True)),
    path("photo-gallery/", RedirectView.as_view(url="/gallery/", permanent=True)),
    path("video/", RedirectView.as_view(url="/gallery/videos/", permanent=True)),
    path("job-opportunities/", RedirectView.as_view(url="/opportunities/?kind=job", permanent=True)),
    path("internship/", RedirectView.as_view(url="/opportunities/?kind=internship", permanent=True)),
    path("tender/", RedirectView.as_view(url="/opportunities/?kind=tender", permanent=True)),
    path("", include("core.urls")),
]

handler404 = "core.views.handler404"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Serve uploads in simple deployments too (use a web server for real production)
    from django.views.static import serve
    from django.urls import re_path
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
