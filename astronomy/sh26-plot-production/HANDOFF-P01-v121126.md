# Handoff — render P01 (colour–magnitude diagram) on release `sh26_successful_v121126`

Self-contained task brief. Read [SKILL.md](SKILL.md) for the figure-registry workflow and
[references/catalogue-snapshot-fork.md](references/catalogue-snapshot-fork.md) for why the
dataset choice is not a detail.

## Goal

Render paper figure **P01** against the current SH26 release and deliver
`sh26_p01_cmd.pdf`, `sh26_p01_cmd.png` and `sh26_p01_cmd.json`, with the sidecar
naming the new dataset and the plotted row count.

## The dataset (read-only)

```
/lustre/arm2arm/ipython/SH2025/reana/final/combined/sh26_successful_v121126/tiles
```

- 12,288 Parquet tiles, 375,328,032 rows, 150 columns, one row per `source_id`.
- **Read only the `tiles/` subdirectory.** The release root also holds `provenance/`,
  `SHA256SUMS` and auxiliary Parquets that are not a dataset-reader target.
- Do not write into the release. Outputs go to a separate directory.
- `MISSING == False` holds for every row; `dist50` is finite for every row.

## The plot

| item | value |
|---|---|
| plot id | `1` |
| spec | `src/sh26/plots/p01_cmd.py` |
| columns | `teff50`, `phot_g_mean_mag_march2021` |
| derived | `mg0`, `bprp0` |
| params | `gridsize=300`, `cmap=viridis`, `vmin=1` |
| selection | `MISSING==False`, then drop rows with NaN `mg0` or `bprp0` — nothing else |

No RUWE cut, no parallax cut, no flag cut. The current P01 sidecars record
`quality_cuts=False`.

## Source tree and renderer

```
/lustre/arm2arm/hermes/sh26_repo_full        # registry, plots, scripts (canonical)
/lustre/arm2arm/tmp/paper_full/src           # SRC path that scripts/run_plot_full.py imports
```

`scripts/run_plot_full.py` takes the plot id as argv[1].

**Two hardcoded constants must be overridden before running:**

```python
DATA   = ".../combined/sh26_final_joined_v220826"   # <- draft catalogue, NOT the release
OUTDIR = "/lustre/arm2arm/hermes/sh26_full/paper_full_out"  # <- draft output dir
```

Left as-is, the script renders P01 on the *draft* catalogue and reports the *draft*
row count, which is exactly the failure this handoff exists to prevent.

## Acceptance anchor

```
P01 n_points on v220826 (draft, currently in results.tex)   322,771,318
P01 n_points on v091026                                    342,119,104
P01 n_points on v121126  (expected)                        370,054,057
```

`370,054,057` is the count of rows in the release with both stored `mg0` and `bprp0`
finite, measured directly from the tiles. It is the number P01 must report.

## Decision you must record: stored vs derived `mg0`/`bprp0`

On `sh26_successful_v121126` these are **stored float32 columns** recomputed by the
build. On all older vintages they were derived at read time by
`sh26.dataio._add_derived` → `sh26.photutils`. `_add_derived` skips a derived column
that is already present in the frame, but `_resolve()` may return only the dependency
columns, in which case the stored values are silently ignored and the column is
recomputed in float64.

Whichever path runs, state it in the sidecar and in your report. A drift between the
two is a finding, not something to tune away.

## Deliverable checklist

- `sh26_p01_cmd.pdf` and `sh26_p01_cmd.png`, white background.
- `sh26_p01_cmd.json` sidecar containing at least:
  - `"dataset": ".../combined/sh26_successful_v121126/tiles"`
  - `"n_points": <actual>`
  - `"params"`, `"columns"`, `"derived"`, `"timestamp"`
  - which `mg0`/`bprp0` path was used (stored or recomputed)
- Report `n_points` next to the expected `370,054,057` and explain any deviation.

## Do not

- Modify, rewrite or "fix" anything inside the release directory.
- Select on `SH26_QUALITY_FLAG == 0` (bits 25–26 are set on every row).
- Copy `n_points` from an older sidecar, or render on `v220826`/`v091026` and relabel it.
- Adjust the anchor to match your output. If the count differs, stop and report.
