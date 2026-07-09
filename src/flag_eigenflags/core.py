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

DEFAULT_FLAG_SIZE = (64, 96)  # height, width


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


def build_eigenflags_gallery(
    names: list[str],
    paths: list[Path],
    output_dir: Path,
    *,
    flag_size: tuple[int, int] = DEFAULT_FLAG_SIZE,
    n_components: int = 20,
    n_show: int = 16,
    title: str | None = None,
) -> EigenflagsResult:
    """Run PCA and save mean flag + top eigenflags as a PNG gallery."""
    X = np.stack([load_flag_vector(path, flag_size) for path in paths])
    x_mean = X.mean(axis=0)
    x_centered = X - x_mean

    pca = PCA(n_components=min(n_components, len(names) - 1), svd_solver="full")
    scores = pca.fit_transform(x_centered)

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
    gallery_title = title or (
        f"Flag Eigenflags — {len(names)} nations, "
        f"top {n_show} PCs explain {100 * cum_var[n_show - 1]:.1f}% variance"
    )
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
    metadata = {
        "n_teams": len(names),
        "teams": names,
        "flag_size": list(flag_size),
        "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        "cumulative_variance": cum_var.tolist(),
        "scores": {names[i]: scores[i, :10].tolist() for i in range(len(names))},
    }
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
) -> EigenflagsResult:
    """Download flags, run PCA, and write gallery + metadata."""
    print(f"Fetching {len(teams)} flags...")
    names, paths = fetch_flags(teams, output_dir / "data" / "flags")
    print(f"Loaded {len(names)} flags")

    if len(names) < 5:
        raise RuntimeError(f"Need at least 5 flags, got {len(names)}")

    result = build_eigenflags_gallery(
        names,
        paths,
        output_dir,
        flag_size=flag_size,
        n_components=n_components,
        n_show=n_show,
        title=title,
    )
    print(f"Saved eigenflags gallery → {result.gallery_path}")
    return result
