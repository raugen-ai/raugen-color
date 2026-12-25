"""Named colors, palettes, gradients, and curated Pantone references."""

from __future__ import annotations

import json
from pathlib import Path

from raugen_color.colors import distance, hex_color

DATA = Path(__file__).resolve().parent / "data"


def _load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


NAMED_COLORS = _load("named_colors.json")
PALETTES = _load("palettes.json")
GRADIENTS = _load("gradients.json")
PANTONE = _load("pantone.json")
SAMPLE_PHOTO = DATA / "sample.png"


def named_categories() -> list[str]:
    seen: list[str] = []
    for item in NAMED_COLORS:
        if item["category"] not in seen:
            seen.append(item["category"])
    return seen


def palette_categories() -> list[str]:
    seen: list[str] = []
    for item in PALETTES:
        if item["category"] not in seen:
            seen.append(item["category"])
    return seen


def _matches(query: str, *parts: str) -> bool:
    needle = query.strip().lower()
    if not needle:
        return True
    return needle in " ".join(parts).lower()


def search_named(query: str = "", category: str = "") -> list[dict]:
    return [
        item
        for item in NAMED_COLORS
        if (not category or item["category"] == category) and _matches(query, item["name"], item["hex"], item["category"])
    ]


def search_palettes(query: str = "", category: str = "") -> list[dict]:
    return [
        item
        for item in PALETTES
        if (not category or item["category"] == category)
        and _matches(query, item["name"], item["category"], *item["colors"])
    ]


def search_gradients(query: str = "") -> list[dict]:
    return [item for item in GRADIENTS if _matches(query, item["name"], *item["colors"])]


def nearest_pantone(color: str, count: int = 5) -> list[dict]:
    parsed = hex_color(color)
    if parsed is None:
        raise ValueError("Enter a valid hex color.")
    ranked = sorted(PANTONE, key=lambda item: distance(parsed, item["hex"]))
    return ranked[:count]


def normalize_colors(values: list[str]) -> list[str]:
    colors = []
    for value in values:
        parsed = hex_color(value)
        if parsed is None:
            raise ValueError(f"Invalid color: {value}")
        colors.append(parsed)
    return colors
