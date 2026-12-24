from django.urls import path

from . import views

app_name = "engage"
urlpatterns = [
    path("contact/", views.contact, name="contact"),
    path("volunteer/", views.volunteer, name="volunteer"),
    path("careers/apply/", views.apply, name="apply_general"),
    path("careers/<slug:slug>/apply/", views.apply, name="apply"),
    path("feedback/", views.feedback, name="feedback"),
    path("feedback/status/", views.feedback_status, name="feedback_status"),
    path("documents/<int:pk>/request/", views.request_document, name="doc_request"),
    path("voices/share/", views.share_voice, name="share_voice"),
    path("subscribe/", views.subscribe, name="subscribe"),
    path("unsubscribe/<str:token>/", views.unsubscribe, name="unsubscribe"),
]
