from django.urls import path
from .views import add_to_watchlist_view, remove_from_watchlist_view, add_review_view

urlpatterns = [
    path("watchlist/add/<int:movie_id>/", add_to_watchlist_view, name="watchlist_add"),
    path("watchlist/remove/<int:movie_id>/", remove_from_watchlist_view, name="watchlist_remove"),
    path("reviews/add/<int:movie_id>/", add_review_view, name="review_add"),
]