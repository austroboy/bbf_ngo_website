from django.urls import path

from . import views

app_name = "alok"
urlpatterns = [path("ask/", views.ask, name="ask")]
