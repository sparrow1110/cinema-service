from django.db import models
from django.utils.text import slugify


class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Movie(models.Model):
    MOVIE = "movie"
    SERIES = "series"

    CONTENT_TYPE_CHOICES = [
        (MOVIE, "Фильм"),
        (SERIES, "Сериал"),
    ]

    title = models.CharField(max_length=255)
    original_title = models.CharField(max_length=255, blank=True)
    slug = models.SlugField(unique=True, max_length=255)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    description = models.TextField(blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    actors = models.TextField(blank=True, default="")  # имена через запятую
    directors = models.TextField(blank=True, default="")  # имена через запятую
    country = models.CharField(max_length=255, blank=True)
    poster_url = models.URLField(blank=True)
    external_id = models.CharField(max_length=32, unique=True)
    avg_rating = models.FloatField(default=0)

    genres = models.ManyToManyField(Genre, related_name="movies", blank=True)

    class Meta:
        ordering = ["-year", "title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{self.external_id}")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
