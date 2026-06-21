from django.urls import path
from .views import (
    register_view,
    login_view,
    logout_view,
    profile_view,
    public_profile_view,
    leaderboard_view,
    upload_avatar_view,
)

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("profile/", profile_view, name="profile"),
    path("profile/<uuid:user_id>/", public_profile_view, name="public_profile"),
    path("leaderboard/", leaderboard_view, name="leaderboard"),
    path("upload-avatar/", upload_avatar_view, name="upload_avatar"),
]