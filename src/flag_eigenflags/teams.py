"""Curated team lists for flag collections."""

from __future__ import annotations

import math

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


def world_cup_win_weight(name: str, *, floor: float = 1.0) -> float:
    """Return PCA sample weight from historical World Cup wins.

    Uses floor + log(1 + wins) so never-winners stay in the basis (floor > 0)
    while multi-time champions are up-weighted.
    """
    return floor + math.log1p(WORLD_CUP_WINS.get(name, 0))
