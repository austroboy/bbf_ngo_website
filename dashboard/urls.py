from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="/dashboard/login/"), name="logout"),
    path("password/", auth_views.PasswordChangeView.as_view(
        template_name="dashboard/password.html", success_url="/dashboard/"), name="password"),
    path("", views.home, name="home"),
    path("posts/<int:pk>/resend/", views.resend_post, name="resend_post"),
    path("test/<str:what>/", views.test_integration, name="test"),
    path("<str:key>/", views.item_list, name="list"),
    path("<str:key>/add/", views.item_edit, name="add"),
    path("<str:key>/bulk/", views.bulk, name="bulk"),
    path("<str:key>/<int:pk>/", views.item_edit, name="edit"),
    path("<str:key>/<int:pk>/view/", views.item_view, name="view"),
    path("<str:key>/<int:pk>/toggle/", views.item_toggle, name="toggle"),
    path("<str:key>/<int:pk>/delete/", views.item_delete, name="delete"),
    path("<str:key>/<int:pk>/photos/", views.photo_upload, name="photo_upload"),
    path("<str:key>/<int:pk>/photos/<int:photo_pk>/", views.photo_action, name="photo_action"),
]
