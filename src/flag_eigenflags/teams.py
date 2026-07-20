"""Curated team lists for flag collections."""

from __future__ import annotations

import math
from typing import Literal

# Men's FIFA World Cup titles through USA/Canada/Mexico 2026.
# Germany includes West Germany; England uses gb-eng in WC2026_TEAMS.
WORLD_CUP_WINS: dict[str, int] = {
    "Brazil": 5,
    "Germany": 4,
    "Italy": 4,
    "Argentina": 3,
    "France": 2,
    "Uruguay": 2,
    "Spain": 2,  # 2010, 2026
    "England": 1,
}

# All-time men's World Cup finals match wins through the 2026 final
# (FIFA / Wikipedia all-time table; penalty shootouts count as draws).
# Bump intentionally after future tournaments — do not scrape live mid-run.
WORLD_CUP_MATCH_WINS: dict[str, int] = {
    "Algeria": 4,
    "Argentina": 54,
    "Australia": 5,
    "Austria": 13,
    "Belgium": 24,
    "Bosnia and Herzegovina": 2,
    "Brazil": 79,
    "Canada": 2,
    "Cape Verde": 0,
    "Colombia": 12,
    "Croatia": 15,
    "Curaçao": 0,
    "Czechia": 12,  # includes Czechoslovakia in FIFA all-time attribution
    "DR Congo": 1,
    "Ecuador": 6,
    "Egypt": 1,
    "England": 38,
    "France": 45,
    "Germany": 70,
    "Ghana": 6,
    "Haiti": 0,
    "Iran": 3,
    "Iraq": 0,
    "Ivory Coast": 5,
    "Japan": 8,
    "Jordan": 0,
    "Mexico": 21,
    "Morocco": 8,
    "Netherlands": 32,
    "New Zealand": 0,
    "Norway": 6,
    "Panama": 0,
    "Paraguay": 8,
    "Portugal": 19,
    "Qatar": 0,
    "Saudi Arabia": 4,
    "Scotland": 5,
    "Senegal": 6,
    "South Africa": 3,
    "South Korea": 8,
    "Spain": 38,
    "Sweden": 20,
    "Switzerland": 17,
    "Tunisia": 3,
    "Turkey": 6,
    "United States": 12,
    "Uruguay": 25,
    "Uzbekistan": 0,
}

WinWeightScheme = Literal["log", "sqrt", "linear", "one_plus", "wins"]
WeightMetric = Literal["championships", "games"]

WIN_WEIGHT_SCHEMES: tuple[WinWeightScheme, ...] = ("log", "sqrt", "linear", "one_plus", "wins")
WEIGHT_METRICS: tuple[WeightMetric, ...] = ("championships", "games")

# FIFA World Cup 2026 — 48 qualified nations → flagcdn.com ISO codes
WC2026_TEAMS: list[tuple[str, str]] = [
    ("Algeria", "dz"),
    ("Argentina", "ar"),
    ("Australia", "au"),
    ("Austria", "at"),
    ("Belgium", "be"),
    ("Bosnia and Herzegovina", "ba"),
    ("Brazil", "br"),
    ("Canada", "ca"),
    ("Cape Verde", "cv"),
    ("Colombia", "co"),
    ("Croatia", "hr"),
    ("Curaçao", "cw"),
    ("Czechia", "cz"),
    ("DR Congo", "cd"),
    ("Ecuador", "ec"),
    ("Egypt", "eg"),
    ("England", "gb-eng"),
    ("France", "fr"),
    ("Germany", "de"),
    ("Ghana", "gh"),
    ("Haiti", "ht"),
    ("Iran", "ir"),
    ("Iraq", "iq"),
    ("Ivory Coast", "ci"),
    ("Japan", "jp"),
    ("Jordan", "jo"),
    ("Mexico", "mx"),
    ("Morocco", "ma"),
    ("Netherlands", "nl"),
    ("New Zealand", "nz"),
    ("Norway", "no"),
    ("Panama", "pa"),
    ("Paraguay", "py"),
    ("Portugal", "pt"),
    ("Qatar", "qa"),
    ("Saudi Arabia", "sa"),
    ("Scotland", "gb-sct"),
    ("Senegal", "sn"),
    ("South Africa", "za"),
    ("South Korea", "kr"),
    ("Spain", "es"),
    ("Sweden", "se"),
    ("Switzerland", "ch"),
    ("Tunisia", "tn"),
    ("Turkey", "tr"),
    ("United States", "us"),
    ("Uruguay", "uy"),
    ("Uzbekistan", "uz"),
]


def _count_for_metric(name: str, metric: WeightMetric) -> int:
    counts = WORLD_CUP_WINS if metric == "championships" else WORLD_CUP_MATCH_WINS
    return counts.get(name, 0)


def world_cup_win_weight(
    name: str,
    *,
    scheme: WinWeightScheme = "log",
    floor: float = 1.0,
    metric: WeightMetric = "championships",
) -> float:
    """Return PCA sample weight from a World Cup success count.

    ``metric`` selects titles (championships) or all-time match wins (games).
    Schemes (boost at zero count unless noted):
      - log: floor + log(1 + count) — dampened; default
      - sqrt: floor + (sqrt(1 + count) - 1) — moderate boost
      - linear: floor + count — strong linear boost
      - one_plus: 1 + count — ignores floor; zero-count nations weight 1
      - wins: max(floor, count) — raw count with floor for zeros
    """
    count = _count_for_metric(name, metric)
    if scheme == "log":
        return floor + math.log1p(count)
    if scheme == "sqrt":
        return floor + math.sqrt(1 + count) - 1.0
    if scheme == "linear":
        return floor + count
    if scheme == "one_plus":
        return 1.0 + count
    if scheme == "wins":
        return max(floor, float(count))
    raise ValueError(f"unknown win weight scheme: {scheme!r}")


def win_weight_formula(scheme: WinWeightScheme, floor: float) -> str:
    """Human-readable weight formula for logging and metadata."""
    formulas: dict[WinWeightScheme, str] = {
        "log": f"{floor} + log(1 + count)",
        "sqrt": f"{floor} + (sqrt(1 + count) - 1)",
        "linear": f"{floor} + count",
        "one_plus": "1 + count",
        "wins": f"max({floor}, count)",
    }
    return formulas[scheme]
