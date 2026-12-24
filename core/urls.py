from django.urls import path

from . import views

app_name = "core"
urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("programs/", views.programs, name="programs"),
    path("programs/<slug:slug>/", views.program, name="program"),
    path("projects/", views.projects, name="projects"),
    path("projects/<slug:slug>/", views.project, name="project"),
    path("impact/", views.impact, name="impact"),
    path("journey/", views.journey, name="journey"),
    path("transparency/", views.transparency, name="transparency"),
    path("partners/", views.partners, name="partners"),
    path("get-involved/", views.get_involved, name="get_involved"),
    path("voices/", views.voices, name="voices"),
    path("news/", views.news, name="news"),
    path("news/<slug:slug>/", views.post, name="post"),
    path("gallery/", views.gallery, name="gallery"),
    path("gallery/<slug:slug>/", views.album, name="album"),
    path("knowledge/", views.knowledge, name="knowledge"),
    path("careers/", views.careers, name="careers"),
    path("careers/<slug:slug>/", views.opportunity, name="opportunity"),
    path("faq/", views.faq, name="faq"),
    path("search/", views.search, name="search"),
    path("present/", views.present, name="present"),
    path("p/<slug:slug>/", views.page, name="page"),
    path("lang/<str:code>/", views.set_language, name="set_language"),
]
