from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("register/", views.register_view, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="main/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile_view, name="profile"),
    path("requests/create/", views.create_request_view, name="request_create"),
    path(
        "requests/<int:pk>/delete/",
        views.delete_request_view,
        name="request_delete",
    ),
    path("panel/", views.admin_panel_view, name="panelka_admina"),
    path(
        "panel/requests/<int:pk>/in-progress/",
        views.take_in_progress_view,
        name="request_in_progress",
    ),
    path(
        "panel/requests/<int:pk>/complete/",
        views.complete_request_view,
        name="request_complete",
    ),
    path("panel/categories/add/", views.category_create_view, name="category_add"),
    path(
        "panel/categories/<int:pk>/delete/",
        views.category_delete_view,
        name="category_delete",
    ),
]