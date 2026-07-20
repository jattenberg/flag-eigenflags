# FLAG-EIGENFLAGS

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://docs.astral.sh/ruff/)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-0A66C2.svg)](https://jattenberg.github.io/flag-eigenflags/)

PCA eigen-decomposition of national flags — the same idea as [eigenfaces](https://en.wikipedia.org/wiki/Eigenface), applied to vexillology.

**Read the full write-up:** [Eigenflags: A Principal Component Tour of the 2026 World Cup](https://jattenberg.github.io/flag-eigenflags/) — scree analysis, a PC1/PC2 map of flag space, low-rank reconstructions, nearest-neighbor flag families, and the weighted-PCA story, with references.

Each flag is flattened into an RGB pixel vector, centered, and decomposed with PCA. The principal components ("eigenflags") are reshaped back into images so you can see the dominant patterns of variation: horizontal stripes, tricolors, Nordic crosses, central disks, and so on.

![World Cup 2026 flag eigenflags — mean flag and top 16 principal components (equal weight)](examples/eigenflags.png)

### Win-weight scheme comparison

Each panel uses the same 48 World Cup 2026 flags; only the per-nation PCA weights change. Compare the **mean flag** (top-left) across schemes — and across metrics (`championships` vs `games`).

#### Championships (titles through 2026)

Default `--weight-metric`. Mass concentrates on the eight title winners (Spain now has 2).

| Scheme | Formula | Gallery |
|--------|---------|---------|
| *(none)* | equal weight | ![Unweighted eigenflags](examples/eigenflags.png) |
| `log` | `floor + log(1 + count)` | ![Log championships-weighted eigenflags](examples/eigenflags-log.png) |
| `sqrt` | `floor + (sqrt(1 + count) - 1)` | ![Sqrt championships-weighted eigenflags](examples/eigenflags-sqrt.png) |
| `linear` | `floor + count` | ![Linear championships-weighted eigenflags](examples/eigenflags-linear.png) |
| `one_plus` | `1 + count` | ![One-plus championships-weighted eigenflags](examples/eigenflags-one_plus.png) |
| `wins` | `max(floor, count)` | ![Raw championships-weighted eigenflags](examples/eigenflags-wins.png) |

#### Match wins (all-time finals games through 2026)

`--weight-metric games`. Spreads weight beyond champions — e.g. the Netherlands (32 match wins, 0 titles) gains influence.

| Scheme | Formula | Gallery |
|--------|---------|---------|
| `log` | `floor + log(1 + count)` | ![Log games-weighted eigenflags](examples/eigenflags-games-log.png) |
| `sqrt` | `floor + (sqrt(1 + count) - 1)` | ![Sqrt games-weighted eigenflags](examples/eigenflags-games-sqrt.png) |
| `linear` | `floor + count` | ![Linear games-weighted eigenflags](examples/eigenflags-games-linear.png) |
| `one_plus` | `1 + count` | ![One-plus games-weighted eigenflags](examples/eigenflags-games-one_plus.png) |
| `wins` | `max(floor, count)` | ![Raw games-weighted eigenflags](examples/eigenflags-games-wins.png) |

Default floor is `1.0` (`one_plus` ignores floor). Regenerate any panel with:

```bash
uv run flag-eigenflags --win-weight-scheme log                    # championships (default)
uv run flag-eigenflags --win-weight-scheme log --weight-metric games
```

## Features

- Downloads flag images from [flagcdn.com](https://flagcdn.com)
- Runs PCA and saves a gallery PNG (mean flag + top eigenflags)
- Exports per-country PC scores and variance metadata as JSON
- Ships with all 48 FIFA World Cup 2026 qualified nations
- Optional win-weighted PCA via `--weight-by-wins` / `--win-weight-scheme`, with `--weight-metric championships|games`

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

- `--weight-by-wins` — shorthand for the dampened log scheme (championships by default)
- `--win-weight-scheme {log,sqrt,linear,one_plus,wins}` — pick a transform explicitly

Choose the success count with `--weight-metric`:

| Metric | Count | Notes |
|--------|-------|-------|
| `championships` (default) | Men's World Cup titles through 2026 | Spain now has 2 (2010, 2026) |
| `games` | All-time finals match wins through 2026 | FIFA/Wikipedia table; shootouts count as draws |

`--weight-metric` is inert unless weighting is enabled. Optional `--win-weight-floor` (default `1.0`) applies to all schemes except `one_plus`.

| Scheme | Formula | Effect |
|--------|---------|--------|
| `log` | `floor + log(1 + count)` | Dampened boost; default |
| `sqrt` | `floor + (sqrt(1 + count) - 1)` | Moderate boost |
| `linear` | `floor + count` | Strong linear boost |
| `one_plus` | `1 + count` | Ignores floor; zero-count nations weight 1 |
| `wins` | `max(floor, count)` | Raw count with floor for zeros |

```bash
uv run flag-eigenflags --weight-by-wins
uv run flag-eigenflags --win-weight-scheme sqrt
uv run flag-eigenflags --win-weight-scheme log --weight-metric games
uv run flag-eigenflags --win-weight-scheme linear --win-weight-floor 0.5
uv run flag-eigenflags --win-weight-scheme one_plus
```

Under championships, the weighted mean becomes a "champions' centroid"; under games, nations like the Netherlands (many match wins, no title) gain more mass. `pca_metadata.json` records `weight_metric`, `weighting_mode`, `win_weight_scheme`, `win_weight_formula`, `win_weight_floor`, per-team `world_cup_championships` and `world_cup_match_wins`, and `sample_weights`.

**Caveats:** Only eight nations have ever won the men's World Cup. Weighting is illustrative — it shows how flag geometry shifts when history is used as a prior, not whether flag design predicts football success. Counts are frozen through the USA/Canada/Mexico 2026 final.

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
