"""Command-line interface for flag eigenflags."""

from __future__ import annotations

import argparse
from pathlib import Path

from flag_eigenflags.core import DEFAULT_FLAG_SIZE, run_pipeline
from flag_eigenflags.teams import WC2026_TEAMS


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
    parser.add_argument(
        "--weight-by-wins",
        action="store_true",
        help=(
            "Weight PCA by floor + log(1 + men's World Cup titles); "
            "default is equal weight per nation"
        ),
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    """Run the flag eigenflags pipeline from the command line."""
    args = build_parser().parse_args(argv)
    run_pipeline(
        WC2026_TEAMS,
        args.output_dir,
        flag_size=(args.height, args.width),
        n_components=args.n_components,
        n_show=args.n_show,
        title=args.title
        or (f"World Cup 2026 Flag Eigenflags — {len(WC2026_TEAMS)} nations, top {args.n_show} PCs"),
        weight_by_wins=args.weight_by_wins,
    )


if __name__ == "__main__":
    main()
