from django.urls import path

from . import views

app_name = "giving"
urlpatterns = [
    path("donate/", views.donate, name="donate"),
    path("donate/success/", views.success, name="success"),
    path("donate/fail/", views.fail, name="fail"),
    path("donate/cancel/", views.cancel, name="cancel"),
    path("donate/ipn/", views.ipn, name="ipn"),
    path("donate/test-checkout/<str:tran_id>/", views.demo, name="demo"),
    path("donate/receipt/<str:donation_id>/<str:token>/", views.receipt, name="receipt"),
    path("track/", views.track, name="track"),
    path("fundraisers/", views.campaigns, name="campaigns"),
    path("fundraisers/start/", views.start, name="start"),
    path("fundraisers/<slug:slug>/", views.campaign, name="campaign"),
]
