"""Command-line interface for flag eigenflags."""

from __future__ import annotations

import argparse
from pathlib import Path

from flag_eigenflags.core import DEFAULT_FLAG_SIZE, run_pipeline
from flag_eigenflags.teams import (
    WC2026_TEAMS,
    WEIGHT_METRICS,
    WIN_WEIGHT_SCHEMES,
    WeightMetric,
    WinWeightScheme,
)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="flag-eigenflags",
        description="PCA eigen-decomposition of national flags (eigenflags visualization).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for flags, metadata, and gallery PNG (default: ./output)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=DEFAULT_FLAG_SIZE[0],
        help=f"Resized flag height in pixels (default: {DEFAULT_FLAG_SIZE[0]})",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=DEFAULT_FLAG_SIZE[1],
        help=f"Resized flag width in pixels (default: {DEFAULT_FLAG_SIZE[1]})",
    )
    parser.add_argument(
        "--n-components",
        type=int,
        default=20,
        help="Number of principal components to compute (default: 20)",
    )
    parser.add_argument(
        "--n-show",
        type=int,
        default=16,
        help="Number of eigenflags to show in gallery (default: 16)",
    )
    parser.add_argument(
        "--title",
        type=str,
        default=None,
        help="Custom gallery title (default: auto-generated)",
    )
    weight_group = parser.add_argument_group("win weighting")
    weight_group.add_argument(
        "--weight-by-wins",
        action="store_true",
        help="Enable win-weighted PCA using the log scheme (same as --win-weight-scheme log)",
    )
    weight_group.add_argument(
        "--win-weight-scheme",
        choices=WIN_WEIGHT_SCHEMES,
        default=None,
        help=(
            "Transform World Cup success counts into sample weights: "
            "log (dampened), sqrt (moderate), linear (strong), "
            "one_plus (1 + count), wins (max(floor, count))"
        ),
    )
    weight_group.add_argument(
        "--weight-metric",
        choices=WEIGHT_METRICS,
        default="championships",
        help=(
            "Count used when weighting is enabled: championships (titles, default) "
            "or games (all-time finals match wins through 2026). Inert if weighting is off"
        ),
    )
    weight_group.add_argument(
        "--win-weight-floor",
        type=float,
        default=1.0,
        help="Floor for log/sqrt/linear/wins schemes (default: 1.0; ignored by one_plus)",
    )
    return parser


def resolve_win_weight_scheme(
    weight_by_wins: bool,
    win_weight_scheme: WinWeightScheme | None,
) -> WinWeightScheme | None:
    """Resolve CLI flags into an active scheme or None for unweighted PCA."""
    if win_weight_scheme is not None:
        return win_weight_scheme
    if weight_by_wins:
        return "log"
    return None


def main(argv: list[str] | None = None) -> None:
    """Run the flag eigenflags pipeline from the command line."""
    args = build_parser().parse_args(argv)
    scheme = resolve_win_weight_scheme(args.weight_by_wins, args.win_weight_scheme)
    metric: WeightMetric = args.weight_metric
    run_pipeline(
        WC2026_TEAMS,
        args.output_dir,
        flag_size=(args.height, args.width),
        n_components=args.n_components,
        n_show=args.n_show,
        title=args.title
        or (f"World Cup 2026 Flag Eigenflags — {len(WC2026_TEAMS)} nations, top {args.n_show} PCs"),
        win_weight_scheme=scheme,
        win_weight_floor=args.win_weight_floor,
        win_weight_metric=metric,
    )


if __name__ == "__main__":
    main()
