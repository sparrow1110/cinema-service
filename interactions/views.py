from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from integrations.gamification import send_event
from movies.models import Movie
from users.utils import format_gamification_messages
from .forms import ReviewForm
from .models import Review, Watchlist

@login_required
def add_to_watchlist_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    Watchlist.objects.get_or_create(user=request.user, movie=movie)

    metadata = {
        "actors": movie.actors.split(", ") if movie.actors else [],
        "directors": movie.directors.split(", ") if movie.directors else [],
        "country": movie.country or "",
    }

    gamification_result = {}
    try:
        gamification_result = send_event(request.user.id, "add_to_watchlist", object_id=movie.id) or {}
    except Exception:
        pass

    messages_list = format_gamification_messages(gamification_result, 'Фильм добавлен в список "Смотреть позже".')

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "in_watchlist": True,
            "messages": messages_list
        })

    for m in messages_list:
        messages.success(request, m)

    return redirect("movie_detail", slug=movie.slug)


@login_required
def remove_from_watchlist_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    Watchlist.objects.filter(user=request.user, movie=movie).delete()

    messages_list = ['Фильм удален из списка "Смотреть позже".']

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "in_watchlist": False,
            "messages": messages_list
        })

    for m in messages_list:
        messages.info(request, m)

    return redirect("movie_detail", slug=movie.slug)


@login_required
def add_review_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method != "POST":
        return redirect("movie_detail", slug=movie.slug)

    form = ReviewForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"success": False, "messages": ["Некорректные данные формы."]}) if request.headers.get("x-requested-with") == "XMLHttpRequest" else redirect("movie_detail", slug=movie.slug)

    rating = form.cleaned_data["rating"]
    text = form.cleaned_data["text"]

    review, _ = Review.objects.update_or_create(
        user=request.user,
        movie=movie,
        defaults={"rating": rating, "text": text},
    )

    movie.avg_rating = Review.objects.filter(movie=movie).aggregate(avg=Avg("rating"))["avg"] or 0
    movie.save(update_fields=["avg_rating"])

    metadata = {
        "actors": movie.actors.split(", ") if movie.actors else [],
        "directors": movie.directors.split(", ") if movie.directors else [],
        "country": movie.country or "",
    }

    gamification_result = {}
    try:
        gamification_result = send_event(request.user.id, "write_review", object_id=movie.id) or {}
    except Exception:
        pass

    messages_list = format_gamification_messages(gamification_result, "Рецензия опубликована.")

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "success": True,
            "review": {
                "user": request.user.username,
                "user_id": str(request.user.id),
                "avatar_url": request.user.image.url if request.user.image else None,
                "rating": rating,
                "text": text,
                "created_at": review.created_at,
            },
            "messages": messages_list
        })

    for m in messages_list:
        messages.success(request, m)

    return redirect("movie_detail", slug=movie.slug)