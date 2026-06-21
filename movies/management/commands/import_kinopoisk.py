
import json
from pathlib import Path
from urllib.parse import quote
import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify

from movies.models import Movie, Genre

class Command(BaseCommand):
    help = "Импорт фильмов и сериалов из Kinopoisk API"

    def add_arguments(self, parser):
        parser.add_argument("--file", type=str, default="movies/data/catalog_seed.json")

    def handle(self, *args, **options):
        api_key = settings.KINOPOISK_API_KEY
        if not api_key:
            raise CommandError("KINOPOISK_API_KEY не задан")

        headers = {"X-API-KEY": api_key}
        file_path = Path(options["file"])

        with open(file_path, "r", encoding="utf-8") as f:
            items = json.load(f)

        for item in items:
            title = item["title"]
            self.stdout.write(f"Ищу: {title}")

            # Поиск
            search_url = f"{settings.KINOPOISK_API_URL}/v2.1/films/search-by-keyword?keyword={quote(title)}"
            resp = requests.get(search_url, headers=headers)
            if resp.status_code != 200:
                self.stdout.write(self.style.WARNING("Ошибка поиска"))
                continue

            data = resp.json()
            films = data.get("films", [])
            if not films:
                self.stdout.write(self.style.WARNING("Не найдено"))
                continue

            selected = films[0]
            film_id = selected["filmId"]

            # Детали
            detail_url = f"{settings.KINOPOISK_API_URL}/v2.2/films/{film_id}"
            detail_resp = requests.get(detail_url, headers=headers)
            if detail_resp.status_code != 200:
                self.stdout.write(self.style.WARNING("Ошибка деталей"))
                continue
            detail = detail_resp.json()

            # Staff (актеры и режиссеры)
            staff_url = f"{settings.KINOPOISK_API_URL}/v1/staff?filmId={film_id}"
            staff_resp = requests.get(staff_url, headers=headers)
            actors, directors = [], []
            country = ""
            if staff_resp.status_code == 200:
                staff_data = staff_resp.json()
                for s in staff_data:
                    if s.get("professionKey") == "ACTOR" and len(actors) < 8:
                        actors.append(s.get("nameRu") or s.get("nameEn") or "")
                    elif s.get("professionKey") == "DIRECTOR" and len(directors) < 7:
                        directors.append(s.get("nameRu") or s.get("nameEn") or "")
                # Страна фильма
                countries = detail.get("countries", [])
                if countries:
                    country = ", ".join(c["country"] for c in countries if c.get("country"))

            # Тип
            content_type = "series" if detail.get("type") == "TV_SERIES" else "movie"
            title_value = detail.get("nameRu") or detail.get("nameEn") or title

            defaults = {
                "title": title_value,
                "original_title": detail.get("nameOriginal", "") or title_value,
                "slug": slugify(f"{detail.get('nameOriginal', '')}-{film_id}")[:255],
                "content_type": content_type,
                "description": detail.get("description") or "",
                "year": detail.get("year"),
                "poster_url": detail.get("posterUrlPreview") or detail.get("posterUrl") or "",
                "actors": ", ".join(actors),
                "directors": ", ".join(directors),
                "country": country,
            }

            obj, created = Movie.objects.update_or_create(
                external_id=str(film_id), defaults=defaults
            )

            # Жанры
            obj.genres.clear()
            for g in detail.get("genres", []):
                g_name = g.get("genre")
                if g_name:
                    genre_obj, _ = Genre.objects.get_or_create(name=g_name)
                    obj.genres.add(genre_obj)

            self.stdout.write(self.style.SUCCESS(f"{'Создано' if created else 'Обновлено'}: {obj.title}"))

        self.stdout.write(self.style.SUCCESS("Импорт завершен"))