# FLAG-EIGENFLAGS

PCA eigen-decomposition of national flags — the same idea as [eigenfaces](https://en.wikipedia.org/wiki/Eigenface), applied to vexillology.

Each flag is flattened into an RGB pixel vector, centered, and decomposed with PCA. The principal components ("eigenflags") are reshaped back into images so you can see the dominant patterns of variation: horizontal stripes, tricolors, Nordic crosses, central disks, and so on.

## Features

- Downloads flag images from [flagcdn.com](https://flagcdn.com)
- Runs PCA and saves a gallery PNG (mean flag + top eigenflags)
- Exports per-country PC scores and variance metadata as JSON
- Ships with all 48 FIFA World Cup 2026 qualified nations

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
uv run python -m flag_eigenflags --help
```

## Example

See [`examples/eigenflags.png`](examples/eigenflags.png) for sample output from the World Cup 2026 team set.

## How to read the gallery

| Panel | Meaning |
|-------|---------|
| **Mean flag** | Average color layout across all flags |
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
