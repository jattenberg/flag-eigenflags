# Weight metric: championships vs match wins

**Date:** 2026-07-20
**Status:** approved design (amended: freeze through end of 2026 WC)
**Repo:** flag-eigenflags

## Goal

Extend win-weighted PCA so sample weights can alternately use:

1. **Championships** — men's FIFA World Cup titles through the 2026 tournament (update existing `WORLD_CUP_WINS`)
2. **Games** — all-time men's World Cup finals match wins through the 2026 tournament

Default remains unweighted. When weighting is enabled, **championships** remain the default metric so existing `--weight-by-wins` / README examples keep working.

## Decisions

| Decision | Choice |
|----------|--------|
| Match-win universe | Men's World Cup finals tournament matches only |
| Time window | All-time through end of USA/Canada/Mexico 2026 (final 19 Jul 2026) |
| 2026 champion | Spain (2nd title; beat Argentina 1–0 AET) |
| Penalty shootouts | Count as draws (FIFA / Wikipedia all-time table convention) |
| Data storage | Static dicts in `teams.py` (same pattern as today's titles) |
| Default weight metric | `championships` |
| Transform schemes | Reuse existing `log` / `sqrt` / `linear` / `one_plus` / `wins` + floor |

## Out of scope

- Women's World Cup
- Runtime scrape of FIFA/Wikipedia
- 2000-only or 2022-only slices (all-time through 2026 supersedes)
- Live updates after this freeze without an intentional data bump

## Architecture

```text
CLI (--weight-by-wins | --win-weight-scheme, --weight-metric)
  → resolve scheme + metric
  → run_pipeline(win_weight_scheme, win_weight_metric, floor)
  → world_cup_win_weight(name, scheme, floor, metric=...)
       championships → WORLD_CUP_WINS
       games         → WORLD_CUP_MATCH_WINS
  → weighted PCA (unchanged math)
  → gallery + pca_metadata.json
```

Weighted PCA math is unchanged: normalize weights to sum `n`, weighted mean, sqrt-scale rows for fit, project scores from unscaled centered data.

## Data: championships (`WORLD_CUP_WINS`)

Update title counts through 2026. Spain moves from 1 → 2; all other champions unchanged:

```python
WORLD_CUP_WINS: dict[str, int] = {
    "Brazil": 5,
    "Germany": 4,
    "Italy": 4,
    "Argentina": 3,
    "France": 2,
    "Uruguay": 2,
    "Spain": 2,   # 2010, 2026
    "England": 1,
}
```

Comment: Germany includes West Germany; England uses `gb-eng` in `WC2026_TEAMS`; titles through USA/Canada/Mexico 2026.

## Data: match wins (`WORLD_CUP_MATCH_WINS`)

Add a static `dict[str, int]` keyed by the same display names as `WC2026_TEAMS`.

- Source: FIFA all-time World Cup table **as of the conclusion of USA/Canada/Mexico 2026** (after the 19 Jul 2026 final). Prefer FIFA’s published ranking; cross-check Wikipedia all-time table if needed.
- Nations with zero finals wins map to `0`.
- Germany includes West Germany.
- England maps to the `England` / `gb-eng` team entry.
- Successor associations follow FIFA all-time attribution.

Illustrative top counts from FIFA’s post-tournament ranking (verify and complete for all 48 WC2026 nations when implementing; ensure Spain’s final win is included if the scrape was pre-final):

| Nation | Match wins (through 2026) |
|--------|---------------------------|
| Brazil | 79 |
| Germany | 70 |
| Argentina | 54 |
| France | 45 |
| Italy | 45 |
| England | 38 |
| Spain | 37+ (confirm final win → expect 38 if pre-final was 37) |
| Netherlands | 32 |
| Uruguay | 25 |
| Belgium | 24 |

Fill every WC2026 nation; zeros are expected for debutants / never-winners at finals.

Comment in code: cite FIFA + “through USA/Canada/Mexico 2026 final; bump intentionally for future tournaments.”

## API / CLI

### New flag

```text
--weight-metric {championships,games}
```

- Default: `championships`
- Only has effect when weighting is active (`--weight-by-wins` or `--win-weight-scheme`)
- If `--weight-metric` is set while weighting is off, treat it as **inert** (does not enable weighting)

### Existing flags (unchanged semantics)

- `--weight-by-wins` → scheme `log`, metric default `championships`
- `--win-weight-scheme` → as today
- `--win-weight-floor` → as today

### Examples

```bash
uv run flag-eigenflags --weight-by-wins
uv run flag-eigenflags --win-weight-scheme log --weight-metric games
uv run flag-eigenflags --win-weight-scheme sqrt --weight-metric games --win-weight-floor 1.0
```

### Python surface

Extend `world_cup_win_weight` with `metric: WeightMetric = "championships"` where `WeightMetric = Literal["championships", "games"]`.

```python
counts = WORLD_CUP_WINS if metric == "championships" else WORLD_CUP_MATCH_WINS
wins = counts.get(name, 0)
# then apply scheme as today
```

Keep the function name `world_cup_win_weight` for API stability. Prefer “count” in docs where “wins” is ambiguous.

`run_pipeline` / `build_eigenflags_gallery` gain `win_weight_metric` when a scheme is active.

## Metadata

When weighting is active, `pca_metadata.json` includes:

| Field | Meaning |
|-------|---------|
| `weight_metric` | `"championships"` or `"games"` |
| `win_weight_scheme` | existing |
| `win_weight_formula` | existing (wording may say “count”) |
| `win_weight_floor` | existing |
| `weighting_mode` | `world_cup_championships_{scheme}` or `world_cup_match_wins_{scheme}` |
| `world_cup_championships` | per-team title counts (always when weighting is on) |
| `world_cup_match_wins` | per-team match-win counts (always when weighting is on) |
| `sample_weights` | existing |

Write **both** raw count maps whenever weighting is on. Stop writing legacy `world_cup_wins`; update blog/scripts to the new keys in the same change.

Gallery title suffix uses the metric, e.g. `(log championship-weighted PCA)` / `(log match-win-weighted PCA)`.

## Tests

- Spain championships: `world_cup_win_weight("Spain")` uses count `2` under championships
- Metric switch: Brazil championships weight ≠ games weight under same scheme (79 ≫ 5)
- Never-winner games: floor behavior unchanged (`Japan` → floor under `log`)
- CLI: scheme from `--weight-by-wins`; metric defaults to championships; games override
- `weighting_mode` string includes the metric family
- No network tests

## Docs

- README: document `--weight-metric`, match-win definition, through-2026 freeze, Spain’s 2nd title, shootout-as-draw caveat
- Optional: one example PNG for games-weighted log (not required for merge)
- Blog (`docs/index.md`): note that match wins spread weight beyond champions (e.g. Netherlands); mention 2026 Spain title bump for championship weighting

## Validation

```bash
cd flag-eigenflags
uv sync --group dev
uv run ruff check .
uv run pytest
uv run flag-eigenflags --win-weight-scheme log --weight-metric games --output-dir ./output-games-log
```

Manual: games-weighted mean should pull toward high match-win nations (Brazil/Germany/Argentina); Netherlands should matter more than under championships-only weighting.
