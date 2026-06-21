from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import requests
from django.conf import settings


def _headers() -> dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if settings.GAMIFICATION_API_KEY:
        headers["X-API-Key"] = settings.GAMIFICATION_API_KEY
    return headers


def send_event(user_id: Any, activity_type: str, object_id: Any | None = None, metadata: dict | None = None) -> dict | None:
    payload = {
        "user_id": str(user_id),
        "activity_type": activity_type,
        "object_id": str(object_id) if object_id is not None else None,
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "metadata_json": metadata or {},
    }
    try:
        response = requests.post(
            f"{settings.GAMIFICATION_API_URL}/events",
            json=payload,
            headers=_headers(),
            timeout=5,
        )
        if response.ok:
            return response.json()
    except requests.RequestException:
        return None
    return None


def get_profile_data(user_id: Any) -> dict | None:
    try:
        response = requests.get(
            f"{settings.GAMIFICATION_API_URL}/users/{user_id}/progress",
            headers=_headers(),
            timeout=5,
        )
        if response.ok:
            return response.json()
    except requests.RequestException:
        return None
    return None


def get_leaderboard_data() -> dict | None:
    try:
        response = requests.get(
            f"{settings.GAMIFICATION_API_URL}/leaderboard",
            headers=_headers(),
            timeout=5,
        )
        if response.ok:
            return response.json()
    except requests.RequestException:
        return None
    return None


def get_all_achievements() -> dict | None:
    try:
        response = requests.get(
            f"{settings.GAMIFICATION_API_URL}/achievements",
            headers=_headers(),
            timeout=5,
        )
        if response.ok:
            return response.json()
    except requests.RequestException:
        return None
    return None