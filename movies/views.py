from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from integrations.gamification import send_event
from interactions.forms import ReviewForm
from interactions.models import Review, Watchlist
from users.utils import format_gamification_messages
from .models import Movie, Genre

def home_view(request):
    # Featured: фильмы с рейтингом avg_rating >= 8, самые новые
    featured_movies = Movie.objects.order_by("-avg_rating", "-year")[:4]
    # Trending: фильмы, недавно добавленные (по дате создания или id)
    trending_movies = Movie.objects.order_by("-id")[:4]
    # New: фильмы текущего года
    new_movies = Movie.objects.filter(year__gte=timezone.now().year-4).order_by("-year", "-id")[:4]

    return render(request, "home.html", {
        "featured_movies": featured_movies,
        "trending_movies": trending_movies,
        "new_movies": new_movies,
    })


def catalog_view(request):
    query = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    content_type = request.GET.get("type", "").strip()

    movies = Movie.objects.all().prefetch_related("genres")

    if query:
        movies = movies.filter(
            Q(title__icontains=query) | Q(original_title__icontains=query)
        )

    if genre:
        movies = movies.filter(genres__name=genre)
    if content_type:
        movies = movies.filter(content_type=content_type)

    genres = Genre.objects.order_by("name").values_list("name", flat=True).distinct()

    paginator = Paginator(movies, 8)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "catalog.html",
        {
            "page_obj": page_obj,
            "genres": genres,
            "current_query": query,
            "current_genre": genre,
            "current_type": content_type,
        },
    )


def movie_detail_view(request, slug):
    movie = get_object_or_404(Movie, slug=slug)
    reviews = Review.objects.filter(movie=movie).select_related("user").order_by("-created_at")
    review_form = ReviewForm()
    review_count = reviews.count()
    in_watchlist = False

    metadata = {
        "actors": movie.actors.split(", ") if movie.actors else [],
        "directors": movie.directors.split(", ") if movie.directors else [],
        "country": movie.country or "",
    }

    messages_list =[]
    if request.user.is_authenticated:
        in_watchlist = Watchlist.objects.filter(user=request.user, movie=movie).exists()
        gamification_result = {}
        try:
            gamification_result = send_event(request.user.id, "view_movie", object_id=movie.id, metadata=metadata) or {}
        except Exception:
            pass
        messages_list = format_gamification_messages(gamification_result)

    for m in messages_list:
        messages.success(request, m)

    return render(
        request,
        "movie_detail.html",
        {
            "movie": movie,
            "reviews": reviews,
            "review_form": review_form,
            "in_watchlist": in_watchlist,
            "review_count": review_count,
        },
    )