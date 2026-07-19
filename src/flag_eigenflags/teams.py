"""Curated team lists for flag collections."""

from __future__ import annotations

import math
from typing import Literal

# Men's FIFA World Cup titles through 2022. Germany includes West Germany;
# England uses gb-eng in WC2026_TEAMS.
WORLD_CUP_WINS: dict[str, int] = {
    "Brazil": 5,
    "Germany": 4,
    "Italy": 4,
    "Argentina": 3,
    "France": 2,
    "Uruguay": 2,
    "England": 1,
    "Spain": 1,
}

WinWeightScheme = Literal["log", "sqrt", "linear", "one_plus", "wins"]

WIN_WEIGHT_SCHEMES: tuple[WinWeightScheme, ...] = ("log", "sqrt", "linear", "one_plus", "wins")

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


def world_cup_win_weight(
    name: str,
    *,
    scheme: WinWeightScheme = "log",
    floor: float = 1.0,
) -> float:
    """Return PCA sample weight from historical World Cup wins.

    Schemes (boost at zero wins unless noted):
      - log: floor + log(1 + wins) — dampened; default
      - sqrt: floor + (sqrt(1 + wins) - 1) — moderate boost
      - linear: floor + wins — strong linear boost
      - one_plus: 1 + wins — ignores floor; never-winners weight 1
      - wins: max(floor, wins) — raw title count with floor for never-winners
    """
    wins = WORLD_CUP_WINS.get(name, 0)
    if scheme == "log":
        return floor + math.log1p(wins)
    if scheme == "sqrt":
        return floor + math.sqrt(1 + wins) - 1.0
    if scheme == "linear":
        return floor + wins
    if scheme == "one_plus":
        return 1.0 + wins
    if scheme == "wins":
        return max(floor, float(wins))
    raise ValueError(f"unknown win weight scheme: {scheme!r}")


def win_weight_formula(scheme: WinWeightScheme, floor: float) -> str:
    """Human-readable weight formula for logging and metadata."""
    formulas: dict[WinWeightScheme, str] = {
        "log": f"{floor} + log(1 + wins)",
        "sqrt": f"{floor} + (sqrt(1 + wins) - 1)",
        "linear": f"{floor} + wins",
        "one_plus": "1 + wins",
        "wins": f"max({floor}, wins)",
    }
    return formulas[scheme]
