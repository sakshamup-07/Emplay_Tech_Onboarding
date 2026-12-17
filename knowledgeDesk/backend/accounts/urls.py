
from django.urls import path
from . import views

urlpatterns = [
    path("csrf/", views.csrf_token, name="csrf-token"),
    path("login/", views.user_login, name="user-login"),
    path("me/", views.current_user, name="current-user"),
    path("logout/", views.user_logout, name="user-logout"),
]
