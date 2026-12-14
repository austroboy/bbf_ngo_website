from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("what-we-do/", views.what_we_do, name="what_we_do"),
    path("team/", views.team, name="team"),
    path("get-involved/", views.get_involved, name="get_involved"),
    path("contact/", views.contact, name="contact"),
    path("impact/", views.impact, name="impact"),
    path("where-we-work/", views.where_we_work, name="where_we_work"),
    path("partners/", views.partners, name="partners"),
    path("faq/", views.faq, name="faq"),
    path("reports/", views.publications, name="publications"),
    path("subscribe/", views.subscribe, name="subscribe"),
    path("search/", views.search, name="search"),
    path("p/<slug:slug>/", views.page, name="page"),
    path("lang/<str:code>/", views.set_language, name="set_language"),
]
