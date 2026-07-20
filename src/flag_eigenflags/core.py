"""Core PCA pipeline for flag eigen-decomposition."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import requests
from PIL import Image
from sklearn.decomposition import PCA

from flag_eigenflags.teams import (
    WORLD_CUP_MATCH_WINS,
    WORLD_CUP_WINS,
    WeightMetric,
    WinWeightScheme,
    win_weight_formula,
    world_cup_win_weight,
)

DEFAULT_FLAG_SIZE = (64, 96)  # height, width

WEIGHTING_MODE_NONE = "none"


def world_cup_weighting_mode(
    scheme: WinWeightScheme,
    metric: WeightMetric = "championships",
) -> str:
    """Metadata label for a win-weight scheme and metric."""
    family = "championships" if metric == "championships" else "match_wins"
    return f"world_cup_{family}_{scheme}"


def _weighting_title_label(scheme: WinWeightScheme, metric: WeightMetric) -> str:
    kind = "championship" if metric == "championships" else "match-win"
    return f"{scheme} {kind}-weighted PCA"

@dataclass(frozen=True)
class EigenflagsResult:
    """Artifacts produced by a flag PCA run."""

    gallery_path: Path
    metadata_path: Path
    n_teams: int
    cumulative_variance_at_n_show: float


def download_flag(iso_code: str, dest: Path) -> bool:
    """Download a flag PNG from flagcdn.com."""
    url = f"https://flagcdn.com/w320/{iso_code}.png"
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        dest.write_bytes(response.content)
        return True
    except requests.RequestException:
        return False


def load_flag_vector(path: Path, flag_size: tuple[int, int] = DEFAULT_FLAG_SIZE) -> np.ndarray:
    """Load and flatten a flag image to a unit-scaled RGB vector."""
    height, width = flag_size
    img = Image.open(path).convert("RGB").resize((width, height), Image.Resampling.LANCZOS)
    return np.asarray(img, dtype=np.float32).ravel() / 255.0


def component_to_image(
    component: np.ndarray,
    flag_size: tuple[int, int] = DEFAULT_FLAG_SIZE,
    vmax: float | None = None,
) -> np.ndarray:
    """Map a signed PCA component back to displayable RGB in [0, 1]."""
    height, width = flag_size
    vec = component.reshape(height, width, 3)
    if vmax is None:
        vmax = float(np.max(np.abs(vec))) or 1.0
    return np.clip(vec / (2.0 * vmax) + 0.5, 0.0, 1.0)


def fetch_flags(
    teams: list[tuple[str, str]],
    flags_dir: Path,
) -> tuple[list[str], list[Path]]:
    """Download missing flags and return names + paths for successfully fetched flags."""
    flags_dir.mkdir(parents=True, exist_ok=True)
    names: list[str] = []
    paths: list[Path] = []

    for name, iso in teams:
        dest = flags_dir / f"{iso}.png"
        if not dest.exists() and not download_flag(iso, dest):
            print(f"  SKIP: {name} ({iso}) — download failed")
            continue
        if dest.exists():
            names.append(name)
            paths.append(dest)

    return names, paths


def _normalize_sample_weights(weights: np.ndarray) -> np.ndarray:
    """Scale weights so they sum to n (same scale as equal-weight PCA)."""
    n = len(weights)
    total = float(weights.sum())
    if total <= 0:
        raise ValueError("sample weights must sum to a positive value")
    return weights * (n / total)


def _fit_pca(
    X: np.ndarray,
    *,
    n_components: int,
    sample_weights: np.ndarray | None = None,
) -> tuple[PCA, np.ndarray, np.ndarray, np.ndarray]:
    """Fit PCA and return (model, mean vector, centered data, scores).

    When sample_weights is None, uses the standard unweighted mean and SVD.
    Otherwise uses a weighted mean and sqrt-scaled rows for the fit; scores
    are projected from unscaled centered data.
    """
    if sample_weights is None:
        x_mean = X.mean(axis=0)
        x_centered = X - x_mean
        pca = PCA(n_components=n_components, svd_solver="full")
        scores = pca.fit_transform(x_centered)
        return pca, x_mean, x_centered, scores

    w_norm = _normalize_sample_weights(sample_weights.astype(np.float64))
    x_mean = np.average(X, axis=0, weights=w_norm)
    x_centered = X - x_mean
    x_fit = x_centered * np.sqrt(w_norm[:, np.newaxis])
    pca = PCA(n_components=n_components, svd_solver="full")
    pca.fit(x_fit)
    scores = x_centered @ pca.components_.T
    return pca, x_mean, x_centered, scores


def build_eigenflags_gallery(
    names: list[str],
    paths: list[Path],
    output_dir: Path,
    *,
    flag_size: tuple[int, int] = DEFAULT_FLAG_SIZE,
    n_components: int = 20,
    n_show: int = 16,
    title: str | None = None,
    sample_weights: np.ndarray | None = None,
    weighting_mode: str = WEIGHTING_MODE_NONE,
    win_weight_scheme: WinWeightScheme | None = None,
    win_weight_floor: float | None = None,
    win_weight_metric: WeightMetric | None = None,
) -> EigenflagsResult:
    """Run PCA and save mean flag + top eigenflags as a PNG gallery."""
    X = np.stack([load_flag_vector(path, flag_size) for path in paths])
    n_pcs = min(n_components, len(names) - 1)
    pca, x_mean, _x_centered, scores = _fit_pca(
        X,
        n_components=n_pcs,
        sample_weights=sample_weights,
    )

    height, width = flag_size
    mean_img = x_mean.reshape(height, width, 3)

    n_cols = 5
    n_rows = int(np.ceil((n_show + 1) / n_cols))
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(3.2 * n_cols, 2.4 * n_rows))
    axes_flat = axes.ravel()

    axes_flat[0].imshow(mean_img)
    axes_flat[0].set_title("Mean flag", fontsize=10)
    axes_flat[0].axis("off")

    for k in range(n_show):
        ax = axes_flat[k + 1]
        comp_img = component_to_image(pca.components_[k], flag_size)
        var_pct = 100.0 * pca.explained_variance_ratio_[k]
        ax.imshow(comp_img)
        ax.set_title(f"PC{k + 1} ({var_pct:.1f}%)", fontsize=9)
        ax.axis("off")

    for ax in axes_flat[n_show + 1 :]:
        ax.axis("off")

    cum_var = np.cumsum(pca.explained_variance_ratio_)
    default_title = (
        f"Flag Eigenflags — {len(names)} nations, "
        f"top {n_show} PCs explain {100 * cum_var[n_show - 1]:.1f}% variance"
    )
    if weighting_mode != WEIGHTING_MODE_NONE and win_weight_scheme is not None:
        metric = win_weight_metric or "championships"
        default_title += f" ({_weighting_title_label(win_weight_scheme, metric)})"
    gallery_title = title or default_title
    fig.suptitle(gallery_title, fontsize=13, y=1.02)
    plt.tight_layout()

    images_dir = output_dir / "images"
    data_dir = output_dir / "data"
    images_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    gallery_path = images_dir / "eigenflags.png"
    fig.savefig(gallery_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    metadata_path = data_dir / "pca_metadata.json"
    metadata: dict = {
        "n_teams": len(names),
        "teams": names,
        "flag_size": list(flag_size),
        "weighting_mode": weighting_mode,
        "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        "cumulative_variance": cum_var.tolist(),
        "scores": {names[i]: scores[i, :10].tolist() for i in range(len(names))},
    }
    if weighting_mode != WEIGHTING_MODE_NONE and sample_weights is not None:
        metric = win_weight_metric or "championships"
        metadata["weight_metric"] = metric
        metadata["world_cup_championships"] = {
            name: WORLD_CUP_WINS.get(name, 0) for name in names
        }
        metadata["world_cup_match_wins"] = {
            name: WORLD_CUP_MATCH_WINS.get(name, 0) for name in names
        }
        metadata["sample_weights"] = {
            names[i]: float(sample_weights[i]) for i in range(len(names))
        }
        if win_weight_scheme is not None:
            metadata["win_weight_scheme"] = win_weight_scheme
            metadata["win_weight_formula"] = win_weight_formula(
                win_weight_scheme,
                win_weight_floor if win_weight_floor is not None else 1.0,
            )
        if win_weight_floor is not None:
            metadata["win_weight_floor"] = win_weight_floor
    metadata_path.write_text(json.dumps(metadata, indent=2))

    return EigenflagsResult(
        gallery_path=gallery_path,
        metadata_path=metadata_path,
        n_teams=len(names),
        cumulative_variance_at_n_show=float(cum_var[n_show - 1]),
    )


def run_pipeline(
    teams: list[tuple[str, str]],
    output_dir: Path,
    *,
    flag_size: tuple[int, int] = DEFAULT_FLAG_SIZE,
    n_components: int = 20,
    n_show: int = 16,
    title: str | None = None,
    win_weight_scheme: WinWeightScheme | None = None,
    win_weight_floor: float = 1.0,
    win_weight_metric: WeightMetric = "championships",
) -> EigenflagsResult:
    """Download flags, run PCA, and write gallery + metadata."""
    print(f"Fetching {len(teams)} flags...")
    names, paths = fetch_flags(teams, output_dir / "data" / "flags")
    print(f"Loaded {len(names)} flags")

    if len(names) < 5:
        raise RuntimeError(f"Need at least 5 flags, got {len(names)}")

    sample_weights: np.ndarray | None = None
    weighting_mode = WEIGHTING_MODE_NONE
    active_metric: WeightMetric | None = None
    if win_weight_scheme is not None:
        if win_weight_floor <= 0 and win_weight_scheme in ("log", "sqrt", "linear", "wins"):
            raise ValueError("win_weight_floor must be positive for the selected scheme")
        active_metric = win_weight_metric
        sample_weights = np.array(
            [
                world_cup_win_weight(
                    name,
                    scheme=win_weight_scheme,
                    floor=win_weight_floor,
                    metric=win_weight_metric,
                )
                for name in names
            ],
            dtype=np.float64,
        )
        weighting_mode = world_cup_weighting_mode(win_weight_scheme, win_weight_metric)
        formula = win_weight_formula(win_weight_scheme, win_weight_floor)
        print(f"Using {win_weight_metric}-weighted PCA: {formula}")

    result = build_eigenflags_gallery(
        names,
        paths,
        output_dir,
        flag_size=flag_size,
        n_components=n_components,
        n_show=n_show,
        title=title,
        sample_weights=sample_weights,
        weighting_mode=weighting_mode,
        win_weight_scheme=win_weight_scheme,
        win_weight_floor=win_weight_floor if win_weight_scheme is not None else None,
        win_weight_metric=active_metric,
    )
    print(f"Saved eigenflags gallery → {result.gallery_path}")
    return result
