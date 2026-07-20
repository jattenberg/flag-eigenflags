"""Generate supporting figures and statistics for the eigenflags blog post.

Writes PNGs and a stats JSON into ``docs/assets/`` so the GitHub Pages site is
self-contained. Reuses the package's own pipeline functions so every figure is
reproducible from the published code.

Run from the repo root:

    uv run python scripts/blog_figures.py
"""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from PIL import Image

from flag_eigenflags.core import DEFAULT_FLAG_SIZE, _fit_pca, fetch_flags, load_flag_vector
from flag_eigenflags.teams import (
    WC2026_TEAMS,
    WIN_WEIGHT_SCHEMES,
    world_cup_win_weight,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = REPO_ROOT / "docs" / "assets"
FLAGS_DIR = REPO_ROOT / "output" / "data" / "flags"

HEIGHT, WIDTH = DEFAULT_FLAG_SIZE


def _load_dataset() -> tuple[list[str], list[Path], np.ndarray]:
    names, paths = fetch_flags(WC2026_TEAMS, FLAGS_DIR)
    X = np.stack([load_flag_vector(p) for p in paths])
    return names, paths, X


def _thumbnail(path: Path, zoom: float = 0.28) -> OffsetImage:
    img = Image.open(path).convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return OffsetImage(np.asarray(img), zoom=zoom)


def scree_plot(evr: np.ndarray, out: Path) -> None:
    cum = np.cumsum(evr)
    ks = np.arange(1, len(evr) + 1)
    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.bar(ks, 100 * evr, color="#4c72b0", alpha=0.85, label="Per-component")
    ax1.set_xlabel("Principal component")
    ax1.set_ylabel("Variance explained (%)")
    ax1.set_xlim(0.5, len(evr) + 0.5)
    ax2 = ax1.twinx()
    ax2.plot(ks, 100 * cum, color="#c44e52", marker="o", markersize=3, label="Cumulative")
    ax2.set_ylabel("Cumulative variance (%)")
    ax2.set_ylim(0, 100)
    ax2.axhline(90, color="grey", linestyle="--", linewidth=0.8)
    k90 = int(np.searchsorted(cum, 0.90) + 1)
    ax2.annotate(
        f"90% at k={k90}",
        xy=(k90, 90),
        xytext=(k90 + 3, 78),
        arrowprops={"arrowstyle": "->", "color": "grey"},
        fontsize=9,
    )
    ax1.set_title("Scree plot — 48 World Cup 2026 flags, unweighted PCA")
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor="white")
    plt.close(fig)


def pc_scatter(
    scores: np.ndarray,
    names: list[str],
    paths: list[Path],
    evr: np.ndarray,
    out: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.scatter(scores[:, 0], scores[:, 1], s=0)
    for i, path in enumerate(paths):
        ab = AnnotationBbox(
            _thumbnail(path),
            (scores[i, 0], scores[i, 1]),
            frameon=True,
            pad=0.1,
            bboxprops={"edgecolor": "lightgrey", "linewidth": 0.5},
        )
        ax.add_artist(ab)
    ax.set_xlabel(f"PC1 score ({100 * evr[0]:.1f}% of variance)")
    ax.set_ylabel(f"PC2 score ({100 * evr[1]:.1f}% of variance)")
    ax.set_title("48 flags in the space of the first two principal components")
    ax.axhline(0, color="grey", linewidth=0.6, zorder=0)
    ax.axvline(0, color="grey", linewidth=0.6, zorder=0)
    # Pad limits so edge thumbnails are not clipped.
    for setter, vals in ((ax.set_xlim, scores[:, 0]), (ax.set_ylim, scores[:, 1])):
        lo, hi = float(vals.min()), float(vals.max())
        pad = 0.12 * (hi - lo)
        setter(lo - pad, hi + pad)
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor="white")
    plt.close(fig)


def reconstruction_grid(
    X: np.ndarray,
    x_mean: np.ndarray,
    components: np.ndarray,
    scores: np.ndarray,
    names: list[str],
    out: Path,
    targets: tuple[str, ...] = ("Japan", "Brazil", "United States", "Croatia"),
    ranks: tuple[int, ...] = (1, 2, 4, 8, 16, 32, 47),
) -> None:
    rows = [names.index(t) for t in targets]
    n_cols = len(ranks) + 1
    fig, axes = plt.subplots(len(rows), n_cols, figsize=(1.7 * n_cols, 1.35 * len(rows)))
    for r, idx in enumerate(rows):
        original = X[idx].reshape(HEIGHT, WIDTH, 3)
        axes[r, 0].imshow(original)
        axes[r, 0].set_ylabel(names[idx], fontsize=8, rotation=0, ha="right", va="center")
        if r == 0:
            axes[r, 0].set_title("Original", fontsize=9)
        for c, k in enumerate(ranks, start=1):
            recon = x_mean + scores[idx, :k] @ components[:k]
            axes[r, c].imshow(np.clip(recon.reshape(HEIGHT, WIDTH, 3), 0, 1))
            if r == 0:
                axes[r, c].set_title(f"k={k}", fontsize=9)
    for ax in axes.ravel():
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.suptitle("Reconstruction from the top-k principal components", fontsize=12, y=1.0)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def weighted_mean_comparison(X: np.ndarray, names: list[str], out: Path) -> None:
    schemes: list[tuple[str, np.ndarray | None]] = [("unweighted", None)]
    for scheme in WIN_WEIGHT_SCHEMES:
        w = np.array(
            [
                world_cup_win_weight(
                    n, scheme=scheme, floor=1.0, metric="championships"
                )
                for n in names
            ],
            dtype=np.float64,
        )
        schemes.append((scheme, w))

    fig, axes = plt.subplots(1, len(schemes), figsize=(2.4 * len(schemes), 2.4))
    for ax, (label, w) in zip(axes, schemes):
        mean = X.mean(axis=0) if w is None else np.average(X, axis=0, weights=w)
        ax.imshow(mean.reshape(HEIGHT, WIDTH, 3))
        ax.set_title(label, fontsize=10)
        ax.axis("off")
    fig.suptitle(
        "Mean flag under each championships weight scheme", fontsize=12, y=1.05
    )
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def nearest_pairs(
    scores: np.ndarray,
    names: list[str],
    paths: list[Path],
    out: Path,
    n_pairs: int = 5,
    n_dims: int = 10,
) -> list[dict]:
    S = scores[:, :n_dims]
    dists = sorted(
        (float(np.linalg.norm(S[i] - S[j])), i, j) for i, j in combinations(range(len(names)), 2)
    )
    top = dists[:n_pairs]
    fig, axes = plt.subplots(n_pairs, 2, figsize=(4.2, 1.55 * n_pairs))
    for row, (d, i, j) in enumerate(top):
        for col, idx in enumerate((i, j)):
            img = Image.open(paths[idx]).convert("RGB")
            axes[row, col].imshow(np.asarray(img))
            axes[row, col].set_title(names[idx], fontsize=8)
            axes[row, col].axis("off")
        axes[row, 0].set_ylabel(f"d={d:.2f}", fontsize=8)
    fig.suptitle(f"Closest flag pairs in the top-{n_dims} PC score space", fontsize=11, y=1.0)
    fig.tight_layout()
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return [{"pair": [names[i], names[j]], "distance": round(d, 3)} for d, i, j in top]


def pc_extremes(scores: np.ndarray, names: list[str], n_pcs: int = 4, n_top: int = 3) -> dict:
    extremes = {}
    for k in range(n_pcs):
        order = np.argsort(scores[:, k])
        extremes[f"PC{k + 1}"] = {
            "most_negative": [names[i] for i in order[:n_top]],
            "most_positive": [names[i] for i in order[-n_top:][::-1]],
        }
    return extremes


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    names, paths, X = _load_dataset()
    n_pcs = len(names) - 1
    pca, x_mean, _, scores = _fit_pca(X, n_components=n_pcs)
    evr = pca.explained_variance_ratio_

    scree_plot(evr, ASSETS_DIR / "scree.png")
    pc_scatter(scores, names, paths, evr, ASSETS_DIR / "pc_scatter.png")
    reconstruction_grid(
        X, x_mean, pca.components_, scores, names, ASSETS_DIR / "reconstruction.png"
    )
    weighted_mean_comparison(X, names, ASSETS_DIR / "weighted_means.png")
    pairs = nearest_pairs(scores, names, paths, ASSETS_DIR / "nearest_pairs.png")

    cum = np.cumsum(evr)
    stats = {
        "n_flags": len(names),
        "n_pixels_per_flag": int(X.shape[1]),
        "variance_pc1": round(100 * float(evr[0]), 1),
        "variance_pc2": round(100 * float(evr[1]), 1),
        "variance_top4": round(100 * float(cum[3]), 1),
        "variance_top16": round(100 * float(cum[15]), 1),
        "k_for_90pct": int(np.searchsorted(cum, 0.90) + 1),
        "pc_extremes": pc_extremes(scores, names),
        "nearest_pairs": pairs,
    }
    (ASSETS_DIR / "blog_stats.json").write_text(json.dumps(stats, indent=2))
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
