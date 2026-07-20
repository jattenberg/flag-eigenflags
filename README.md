# FLAG-EIGENFLAGS

PCA eigen-decomposition of national flags — the same idea as [eigenfaces](https://en.wikipedia.org/wiki/Eigenface), applied to vexillology.

**Read the full write-up:** [Eigenflags: A Principal Component Tour of the 2026 World Cup](https://jattenberg.github.io/flag-eigenflags/) — scree analysis, a PC1/PC2 map of flag space, low-rank reconstructions, nearest-neighbor flag families, and the weighted-PCA story, with references.

Each flag is flattened into an RGB pixel vector, centered, and decomposed with PCA. The principal components ("eigenflags") are reshaped back into images so you can see the dominant patterns of variation: horizontal stripes, tricolors, Nordic crosses, central disks, and so on.

![World Cup 2026 flag eigenflags — mean flag and top 16 principal components (equal weight)](examples/eigenflags.png)

### Win-weight scheme comparison

Each panel uses the same 48 World Cup 2026 flags; only the per-nation PCA weights change. Compare the **mean flag** (top-left) across schemes — it shifts toward green/gold and tricolor patterns as winner emphasis increases.

| Scheme | Formula | Gallery |
|--------|---------|---------|
| *(none)* | equal weight | ![Unweighted eigenflags](examples/eigenflags.png) |
| `log` | `floor + log(1 + wins)` | ![Log win-weighted eigenflags](examples/eigenflags-log.png) |
| `sqrt` | `floor + (sqrt(1 + wins) - 1)` | ![Sqrt win-weighted eigenflags](examples/eigenflags-sqrt.png) |
| `linear` | `floor + wins` | ![Linear win-weighted eigenflags](examples/eigenflags-linear.png) |
| `one_plus` | `1 + wins` | ![One-plus win-weighted eigenflags](examples/eigenflags-one_plus.png) |
| `wins` | `max(floor, wins)` | ![Raw wins win-weighted eigenflags](examples/eigenflags-wins.png) |

Default floor is `1.0` (`one_plus` ignores floor). Regenerate any panel with:

```bash
uv run flag-eigenflags --win-weight-scheme log    # or sqrt, linear, one_plus, wins
```

## Features

- Downloads flag images from [flagcdn.com](https://flagcdn.com)
- Runs PCA and saves a gallery PNG (mean flag + top eigenflags)
- Exports per-country PC scores and variance metadata as JSON
- Ships with all 48 FIFA World Cup 2026 qualified nations
- Optional win-weighted PCA via `--weight-by-wins` or `--win-weight-scheme` (log, sqrt, linear, one_plus, wins)

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (recommended)

## Usage

```bash
cd flag-eigenflags
uv sync
uv run flag-eigenflags
```

Output lands in `./output/`:

```
output/
├── data/
│   ├── flags/          # downloaded flag PNGs
│   └── pca_metadata.json
└── images/
    └── eigenflags.png  # gallery visualization
```

### Options

```bash
uv run flag-eigenflags --output-dir ./my-run --n-show 20 --n-components 25
uv run flag-eigenflags --title "My Custom Title"
uv run flag-eigenflags --weight-by-wins
uv run flag-eigenflags --output-dir ./output-weighted --weight-by-wins
uv run python -m flag_eigenflags --help
```

### Win-weighted PCA

By default, every nation contributes equally to the mean flag and principal components. Enable weighting with either:

- `--weight-by-wins` — shorthand for the dampened log scheme
- `--win-weight-scheme {log,sqrt,linear,one_plus,wins}` — pick a transform explicitly

Optional `--win-weight-floor` (default `1.0`) applies to all schemes except `one_plus`.

| Scheme | Formula | Effect |
|--------|---------|--------|
| `log` | `floor + log(1 + wins)` | Dampened boost; default |
| `sqrt` | `floor + (sqrt(1 + wins) - 1)` | Moderate boost |
| `linear` | `floor + wins` | Strong linear boost |
| `one_plus` | `1 + wins` | Ignores floor; never-winners weight 1 |
| `wins` | `max(floor, wins)` | Raw title count with floor for never-winners |

```bash
uv run flag-eigenflags --weight-by-wins
uv run flag-eigenflags --win-weight-scheme sqrt
uv run flag-eigenflags --win-weight-scheme linear --win-weight-floor 0.5
uv run flag-eigenflags --win-weight-scheme one_plus
```

The weighted mean becomes a "champions' centroid" in color space, and PCs emphasize variance among historically successful nations. `pca_metadata.json` records `weighting_mode`, `win_weight_scheme`, `win_weight_formula`, `win_weight_floor`, per-team `world_cup_wins`, and `sample_weights`.

**Caveats:** Only eight nations have ever won the men's World Cup. Weighting is illustrative — it shows how flag geometry shifts when history is used as a prior, not whether flag design predicts football success.

## How to read the gallery

| Panel | Meaning |
|-------|---------|
| **Mean flag** | Average color layout across all flags (win-weighted when a win-weight scheme is active) |
| **PC1, PC2, …** | Orthogonal directions of maximum variance |
| **% in title** | Share of total variance each component explains |

Bright/dark regions in an eigenflag show where that component adds or subtracts color. Overlay patterns (stripes, crosses, disks) reveal which flag designs load on each axis.

## Development

```bash
uv sync --group dev
uv run ruff check .
uv run pytest
```

## License

MIT
