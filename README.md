# FLAG-EIGENFLAGS

PCA eigen-decomposition of national flags — the same idea as [eigenfaces](https://en.wikipedia.org/wiki/Eigenface), applied to vexillology.

Each flag is flattened into an RGB pixel vector, centered, and decomposed with PCA. The principal components ("eigenflags") are reshaped back into images so you can see the dominant patterns of variation: horizontal stripes, tricolors, Nordic crosses, central disks, and so on.

![World Cup 2026 flag eigenflags — mean flag and top 16 principal components](examples/eigenflags.png)

With `--weight-by-wins`, PCA up-weights nations by historical men's World Cup titles (`1.0 + log(1 + wins)`):

![World Cup 2026 win-weighted flag eigenflags — champions' centroid and top 16 PCs](examples/eigenflags-weighted.png)

## Features

- Downloads flag images from [flagcdn.com](https://flagcdn.com)
- Runs PCA and saves a gallery PNG (mean flag + top eigenflags)
- Exports per-country PC scores and variance metadata as JSON
- Ships with all 48 FIFA World Cup 2026 qualified nations
- Optional win-weighted PCA via `--weight-by-wins` (emphasizes nations with more men's World Cup titles)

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

### Win-weighted PCA (`--weight-by-wins`)

By default, every nation contributes equally to the mean flag and principal components. With `--weight-by-wins`, sample weights are:

```
weight = 1.0 + log(1 + World Cup titles)
```

The floor of `1.0` keeps never-winners in the basis; multi-time champions (Brazil, Germany, Italy, etc.) are up-weighted. The weighted mean becomes a "champions' centroid" in color space, and PCs emphasize variance among historically successful nations.

`pca_metadata.json` records `weighting_mode`, per-team `world_cup_wins`, and `sample_weights` when this flag is set.

**Caveats:** Only eight nations have ever won the men's World Cup. Weighting is illustrative — it shows how flag geometry shifts when history is used as a prior, not whether flag design predicts football success.

## How to read the gallery

| Panel | Meaning |
|-------|---------|
| **Mean flag** | Average color layout across all flags (win-weighted when `--weight-by-wins` is set) |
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
