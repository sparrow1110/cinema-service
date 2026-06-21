from django.contrib import admin
from .models import Movie


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "content_type", "year", "get_genres")
    search_fields = ("title", "original_title")
    prepopulated_fields = {"slug": ("title",)}
    list_filter = ("content_type", "year")

    def get_genres(self, obj):
        return ", ".join([g.name for g in obj.genres.all()])

    get_genres.short_description = "Жанры"