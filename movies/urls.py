from django.urls import path
from .views import home_view, catalog_view, movie_detail_view

urlpatterns = [
    path("", home_view, name="home"),
    path("catalog/", catalog_view, name="catalog"),
    path("movies/<slug:slug>/", movie_detail_view, name="movie_detail"),
]