from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from users.models import User
from integrations.gamification import send_event, get_profile_data, get_leaderboard_data, get_all_achievements
from .forms import RegisterForm, LoginForm
from django.views.decorators.http import require_POST

from .utils import format_gamification_messages


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        user = authenticate(request, username=user.username, password=form.cleaned_data["password1"])
        login(request, user)
        gamification_result = {}
        try:
            gamification_result = send_event(user.id, "login") or {}
        except Exception:
            pass
        messages_list = format_gamification_messages(gamification_result, "Регистрация выполнена успешно.")
        for m in messages_list:
            messages.success(request, m)

        return redirect("home")

    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.get_user()
        login(request, user)
        gamification_result = {}
        try:
            gamification_result = send_event(user.id, "login") or {}
        except Exception:
            pass
        messages_list = format_gamification_messages(gamification_result, "Вход выполнен успешно.")
        for m in messages_list:
            messages.success(request, m)

        return redirect("home")

    return render(request, "users/login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Вы вышли из аккаунта.")
    return redirect("home")


@login_required
@require_POST
def upload_avatar_view(request):
    avatar = request.FILES.get("avatar")
    if avatar:
        request.user.image = avatar
        request.user.save(update_fields=["image"])
        messages.success(request, "Аватар обновлен.")
    else:
        messages.error(request, "Файл не выбран.")
    return redirect("profile")


def _profile_context(profile_user, is_own_profile: bool):
    profile_data = get_profile_data(profile_user.id)
    watchlist = profile_user.watchlist_items.select_related("movie").all().order_by("-created_at")

    all_achievements = get_all_achievements()
    all_achievement_items = all_achievements["items"] if all_achievements else []

    return {
        "profile_user": profile_user,
        "is_own_profile": is_own_profile,
        "profile_data": profile_data,
        "watchlist": watchlist,
        "all_achievement_items": all_achievement_items,
    }


@login_required
def profile_view(request):
    return render(
        request,
        "users/profile.html",
        _profile_context(request.user, is_own_profile=True),
    )


def public_profile_view(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)

    if request.user.is_authenticated and request.user.id == profile_user.id:
        return redirect("profile")

    return render(
        request,
        "users/profile.html",
        _profile_context(profile_user, is_own_profile=False),
    )


def leaderboard_view(request):
    leaderboard_data = get_leaderboard_data()

    if leaderboard_data and "items" in leaderboard_data:
        user_ids = [item["user_id"] for item in leaderboard_data["items"]]
        users = {str(u.id): u for u in User.objects.filter(id__in=user_ids)}
        for item in leaderboard_data["items"]:
            u = users.get(str(item["user_id"]))
            item["username"] = u.username if u else str(item["user_id"])
            item["avatar_url"] = u.image.url if u and u.image else "/static/images/default-avatar.png"

    return render(request, "leaderboard.html", {"leaderboard_data": leaderboard_data})

