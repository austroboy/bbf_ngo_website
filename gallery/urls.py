from django.urls import path

from . import views

app_name = "gallery"
urlpatterns = [
    path("", views.gallery_home, name="index"),
    path("videos/", views.videos, name="videos"),
    path("<slug:slug>/", views.album_detail, name="album"),
]
