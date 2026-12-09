---
name: sh26-plot-production
description: "Use for SH26 paper figures and full-catalogue analyses."
---

# SH26 Paper-Figure Production

## Which dataset does the paper describe?

Read [catalogue-snapshot-fork](references/catalogue-snapshot-fork.md) before quoting
any row count, converged count or inner-box count. The `sh26_final_joined_*` snapshots
all hold 402,121,784 rows but differ by tens of millions in converged content; the
manuscript's 327,477,457 / 27.5 M figures are v220826's, and the current release
`sh26_successful_v121126` (375,328,032 rows, 150 columns) is a different dataset, not
a re-cut of them.

## Full-release plotting safeguards

- Status/lineage audit: [release-status-audit](references/release-status-audit.md).

- [Disk QA](references/disk-profile-render-qa.md).

- [P36/P83 QA](references/broad-rc-median-qa.md); [P03/P05 hex medians](references/native-hex-median-family.md).
- For P37–P39 native grids and frozen selections, use [population-RZ QA](references/population-rz-family-qa.md).

- Gate completion on numeric/hash/image QA and integration; no guessed ETAs. [Disk QA](references/p80-los-audit.md); [width rules](references/uncertainty-quantile-family-qa.md). [XP full-sample plots](references/xp-full-sample.md).

- For shared P02/P06/P07/P34 native-hex audits, follow [generic-density-family-qa](references/generic-density-family-qa.md): executed grids, original float32 coordinate arithmetic, ALL/TRUE/FALSE independent counts, actual schema dtypes and unchanged scientific selection.

- Validate BP and RP constituents before subtraction, including the actual `-9999.9` missing-photometry sentinel with float32/float64-safe comparisons. Finite-only checks and rejection of only `-9999`/`-10000` are insufficient: equal sentinels create an artificial zero-colour stripe. Preserve genuine equal magnitudes and valid negative colours; never blanket-remove zero colour. Audit downstream CMD/colour diagnostics when this mask changes.
- Preserve row alignment in paired uncertainty-versus-magnitude plots: apply one joint validity mask to both arrays. Never filter posterior widths and then truncate the magnitude array to the surviving length; this silently pairs different stars. Test masks with interleaved invalid rows and independently reconcile full-cohort bins.
- Audit the executed grid/parameters from pinned receipts, not just module defaults. Reconcile independent bin counts against the actual grid before approving a plot. For distance trends, inspect bin occupancy and extrema before inferring a unit error or physical structure: an extreme maximum can make linear bins scientifically uninformative. Preserve the full population and explicitly account for overflow in any improved view.
- Separate rendered, hash-verified, numerically verified, visually approved and integrated states. Successful rendering waves do not establish completion of the full inventory. Include blocked and archival tasks in accounting; do not silently replace full-cohort ML with samples. Resolve long non-checkpointable t-SNE runs against live scheduler walltime before launching.
- Size full-release audit allocations from measured RSS, not prior requests: observed streaming audits used roughly 53–76 GiB despite some 32-GiB reservations. Request at least 64 GiB for comparable narrow scans, or 96 GiB for broader batches, and bound prefetch; verify resource use after execution.

## Findings trace and integrated-report maintenance

- Maintain project-root `findings.md` as the explanatory entry point, and update it plus the relevant analysis-level findings whenever a scientific plot, selection or conclusion changes. Include plot IDs, catalogue vintage, selection, verified numbers, interpretation, limitations, artifact paths and verification; keep demonstrated evidence separate from causal hypotheses and proposed tests.
- Put plot explanations and findings inside the delivered PDF, not only in chat or a separate source archive. For a combined investigation, include every diagnostic suite and its selection caveats; provide a focused investigation PDF alongside a full project figure report when both are requested. When the user asks to see ready plots during a campaign, deliver verified PNGs immediately with brief interpretation and selection counts; do not answer only with job status or withhold finished figures until the master report is ready. Label interim PDFs as partial and keep their completion distinct from the full campaign.
- Inspect the actual existing bundle and current tracked figure inventory before assembling a full report; a newer plot registry does not imply the combined PDF contains those figures. Merge each canonical plot ID once, identify absent/opt-in plots explicitly, preserve historical vintages, and never describe repackaging as a scientific rerun or validation.
- Build an explicit input manifest and plot-to-page index, hash the inputs and final PDFs, and verify counts against source tables. Derive page totals from the current files instead of repeating earlier totals. Use `reportlab-pdf` and its `references/integrated-scientific-reports.md` recipe for narrative-plus-figure assembly and QA.
- Keep bulk extraction data separate from the Git reporting package; track compact source tables, scripts, findings, verified figures and manifests, and document the retained data locations. Preserve unrelated untracked analyses. Use the user's standing SH26 production workflow: verify → scoped commit → normal push → verify the remote branch hash. A request to commit completed production reports includes pushing under this convention; do not invent a local-only restriction. Explicit no-push, no-commit or isolated-analysis instructions override the default. Inspect outgoing commits before pushing, preserve unrelated dirty/staged work, and never force-push to resolve divergence.

## Preferred release-build architecture

- For an authorized clean release, use independent level-5 HEALPix tasks: extract and enrich WITHOUT_SHBOOST per tile, extract and enrich WITH_SHBOOST per tile, then concatenate the two disjoint source populations into one final Parquet per sky tile. External metadata are left-joined by exact int64 source_id; the two branches are not inner-joined. The intended layout is 12,288 tile files, not one file per branch or arbitrary row chunk.
- Prefer the user's nnew114–117 pool for parallel release processing, after live SLURM availability checks; respect at most 144 CPUs per node and choose concurrency from pilot memory/I/O measurements. Partition enrichment inputs compatibly once, bound simultaneous S3 reads, and avoid a full-catalogue scan or global shuffle per tile.
- State the release population explicitly before execution: successful-results-only versus all input stars with outcome flags. Keep conflict quarantine and completeness records separately when producing a successful-only catalogue. Preserve prior releases and source archives; do not interpret authorization to build a candidate as permission to overwrite the current default.
- Present the steps before launching, then report actual job IDs and measured progress after launch; dispatching a build agent is not evidence that the full build is running. Distinguish enrichment preparation, pilot, final tile production and release validation: preparation-file counts are not completed sky tiles, and dependency-pending build jobs are not running. Use `references/full-catalog-migration.md` for the tile-local release procedure and gates. This is the preferred architecture; a proposed or newly started rebuild is not a previously verified release.
- When repairing an ingestion defect, fix the reusable converter as well as the new release reader; otherwise the next ordinary conversion can recreate the loss. Back up and hash the original, preserve its interface, test against canonical archive contents, then verify the deployed bytes. Report bypass implemented, converter tested and converter deployed as separate milestones.

## Release and manuscript provenance gate

Full rule set: [references/release-manuscript-provenance-gate.md](references/release-manuscript-provenance-gate.md).
Read it before any release, promotion or manuscript-scope claim.

It covers: historical "post-AVFIX/complete" run notes are processing claims, not
scientific certificates; auditing the PNG/PDF/JSON triples actually referenced by
`doc/main.tex`; preserving `doc/chapters/` and forcing XeLaTeX/BibTeX rebuilds;
crosswalking the AVFIX input-ID scope against the SHBOOST population before
estimating paper impact; invalidating unresolved affected vectors using the full
input scope in a new release; and the declarative plot-registry pipeline.

## Feature-investigation gates

- Reproduce the actual parent plot's code, sidecar, vintage, coordinate transform and cuts before extracting a circled feature. Do not import another plot's vertical cut: P101 has no Z cut, unlike the separate large-box AVFIX diagnostic. Separate finite-coordinate counts from counts inside displayed limits.
- Test suspected distance errors with distance-independent sky/proper-motion/apparent-CMD selections and neighbouring controls; a Cartesian feature selection already conditions on the tested distance.
- Separate demonstrated population-level distance/luminosity discrepancies from hypotheses about priors, inputs or code. Require controlled inference tests before naming a root cause or offering a correction catalogue; high gravity alone is not erroneous for genuinely young populations.
- Deliver the complete diagnostic PDF, compact source table, numerical findings and reproducible selection/provenance together—not just a source list. Include ALL, SHBOOST=True and SHBOOST=False counts, control counts and sensitivity to membership/quality cuts. Attach the PDF directly and offer a complete archive when scripts and additional tables are extensive.
- Verify tabular counts, exact int64 identifiers, transfer hashes and PDF page count; visually inspect final layouts and colorbars as well as checking that files open. For nullable external IDs, remove invalid keys and materialize non-null NumPy int64 before deduplication or joining; an Arrow int64 schema alone does not prove the downstream values remain exact. Follow the tested ingestion and comparison procedure in `references/external-catalogue-validation.md`.

Long / hour-scale jobs (t-SNE on large samples, anything past 600 s or
4 GiB): `references/p90-long-embeddings.md` — terminal-tool caps, the
user-systemd oneshot pattern (systemd-native `append:` redirection,
NEVER `sh -c '... 2>&1'` in ExecStart), the rsyslog quadtree-flood
pitfall, t-SNE/UMAP benchmarks, subset-first protocol. P90 OOM wall +
Newton offload context: `references/p90-embeddings-oom-newton-offload.md`.

## Served-table mode (full 402M, 2026-08-21)

Fast path for interactive full-catalog plotting: publish the final table on
a cluster scheduler, then plots pull only their columns from worker memory.

- **Publisher** (runs ON the cluster node, connects to *your* scheduler —
  does NOT start a cluster): `scripts/sh26_publish.py publish|unpublish|status
  --scheduler tcp://IP:PORT`. Default `--data` = the project final
  (`.../final/combined/sh26_final_joined_v190826`); `--columns auto`
  (= live registry union, 53 cols) | `all` | comma list; filters
  `MISSING==False` (serve only the ~327M converged) unless `--no-converged`;
  adds 7 derived cols in `map_partitions`; float32 → ~90–100 GB resident;
  writes `server_info.json`. `unpublish` frees worker RAM.
- **Client** (unchanged invocation): `python -m sh26 plots -p ... --data
  publish:sh26 --served tcp://IP:PORT --no-cuts --outdir ...`. `LazyCatalog`
  connects (no local cluster); `get_dataset(name)` returns a **lazy
  dask.dataframe** (dask 2026.7.1 — verified), so `ddf[cols].compute()`
  projects on the workers = real pushdown over the wire. `close()`
  disconnects but **never stops the remote cluster**. The convergence filter
  is a no-op on an already-converged table.
- Access: agent host has NO route to 192.168.111.x — tunnel
  `ssh -L 8787:localhost:8787 arm2arm@141.33.4.144` and use
  `--served tcp://127.0.0.1:8787`.
- Gate 1 (local 200k, real cluster + real CLI): served P01 is
  **byte-identical** to the parquet path (n_points + PNG bytes). pyarrow-direct
  (`scripts/run_p94_direct.py` / `/tmp/run_p_direct.py`) remains the fallback
  when no server is up. NOTE `get_dataset` in 2026.7 has NO `columns=` kwarg —
  project with `ddf[cols]`.
- **Gate 2 finding (2026-08-21): publish WORKS, client plot path OOMs at 4×30 GB.**
  `sh26_publish.py publish` on nnewl3: read+filter+derive+persist of 53 raw +
  7 derived cols (327,477,457 converged rows) took **115 s**, ~80 GB resident,
  verified from client (real 327,477,457 rows, MISSING all False, 1011 partitions,
  `client.get_dataset("sh26")` = lazy dask.dataframe — API is client methods,
  NOT `distributed.publishing` module imports). But the first served plot (P66)
  worker-OOMed mid-compute: dask_expr auto-inserts a `repartitiontofewer`
  (shuffle) after the read, whose single fused key needs a worker buffer the
  30 GB worker can't spare while holding ~20 GB of table partitions →
  "Couldn't gather 1 keys, rescheduling" infinite loop. Same failure class as
  the 402M CLI. Fixes to try (not yet done): republish with
  `repartition(divisions=None, npartitions≈workers*4)` at PUBLISH time so clients
  never repartition; or bigger workers (2×60 GB); or disable the repartition
  optimization. Until then pyarrow-direct remains the production path.
  `sh26_publish.py` n_rows bug fixed 2026-08-21 (`len(ddf)`, not
  `ddf.count().sum()` which sums per-column non-nulls ≈ rows×ncols).

## Datasets

| Dataset | Path | Rows |
|---|---|---|
| 50M full | `data/sh26_joined_50m.parq` (8 parts, ~22 GB) | 50,000,025 |
| 50M d5 | same, `--dist-cut 5` | 37,236,050 |
| 50M + PM | `data/sh26_joined_50m_pm.parq` (pmra/pmdec; base schema lacks them) | 50M |
| 200k full | `data/sh26_cache_200k.parq` | 201,057 |
| 200k d5 | same, `--dist-cut 5` | 149,415 |

Canonical combined deliverables (89 pp each at 2026-08-17, rasterized):
`sh26_all_50m.pdf`, `sh26_all_50m_d5.pdf`, `sh26_all_200k_d5.pdf`.
NOTE: all three are built from the SAME `paper/figures/` dir (figures
rendered from the 50M dataset); the per-dataset names are legacy
convention — dataset provenance lives in each figure's JSON sidecar
(`dataset` field), not in the combined PDF.

### Full-catalog vintages (nnewl3, 402M rows, 3032 parts)

Lineage `.../final/combined/`: v190826 (133c +4 PM) → v220826 (133c, +`SH_OUTFLAG`
large_string) → **v250826 (134c, +`ruwe2` float32)** → **v280826 (140c, +6 STORED
derived: `XGal,YGal,ZGal,RGal,mg0,bprp0`, all float32, appended last)**. v280826
built 2026-08-28 by `scripts/sh26_add_derived.py` (part-in/part-out dask.bag on
nnewl3, 48 workers, 2.1 min for all 3032 parts; derivation calls the SAME
`sh26.lazy_catalog._derive`+`sh26.photutils` code — never re-implement; per-part
self-verify NaN-set identity + ≤1e-3 rel). v280826 = fast-analysis vintage (no
`_derive` needed at read time). **POST-AVFIX vintages (2026-09-19):**
**v190926 (133c) = post-AVFIX paper vintage** — v220826 with the 940-tile
WITHOUT_SHBOOST band patched in place (SHBOOST=True branch byte-identical);
converged = 343,637,719. **v260926 (134c) = v190926 + stored `ruwe2`**
(stitched part-by-part from v250826's ruwe2, bit-verified) — the SINGLE
vintage for full-registry campaigns since 2026-09-19: the whole P01–P129
registry renders on v260926 with NO per-plot vintage split. v220826/v250826/
v280826 are PRE-FIX — stale for the inner-GC band.
**Verified 2026-08-28: re-rendering P115–P119 from v280826 (read stored mg0/bprp0,
no `_derive`) reproduces the v220826 figures with IDENTICAL n_points and 0–11/255
max pixel diff (0.0000% px changed) — safe to use v280826 for new subset/Sgr plots.** CRITICAL routing fact (cost 4 failed renders, 2026-08-25): a plot
that lists `ruwe2` in `SPEC.columns` (**RAW**) — P107/P108/P109, all titled
"(v250826)" — reads it as a STORED column, which only exists in **v250826**.
Running them on v220826 fails at the read with
`ArrowInvalid: No match for FieldRef.Name(ruwe2)`. So the pre-fix full-402M bundle was
**108 plots on v220826 + P107/P108/P109 on v250826** (same 402M rows, different
vintage per plot). POST-AVFIX that split is gone: P107–P109 read ruwe2 from
v260926 exactly like every other plot. `ruwe2` as a *derived* column (`derived=["ruwe2"]`, e.g. P100)
works on v220826 — `_derive` computes it from `ruwe`+`l`+`b`; only the stored
(`columns`) plots need v250826. **P90/P91 (per-star t-SNE/UMAP) are NOT
batch-renderable at 402M** — opt-in by design — so a full bundle is **109/111,
not 111**; don't chase the last two.
**Rerendering the ENTIRE registry on a NEW vintage** (stitch-vintage build,
nnewl3 deploy route, two-wave launch, post-fix n_points anchors):
`references/full-registry-rerender-revintage.md`.

**POST-AVFIX 127-plot campaign (2026-09-19/20, v260926) — pitfalls added:**
(1) **External-data plots silently skip if their input file is missing:**
P114–P121 (Sgr/Ramos) read `data/ramos_sgr_2022.parquet`; deploying campaign
source with a `data/` dir exclusion made the whole P114–P121 block render
EMPTY sidecars without failing the wave. Audit every campaign for
sidecar-missing plots, and copy external parquet inputs into the deployed
tree (MD5-verify against local) before launching. (2) **PDF page-count
verification:** `grep -c '/Type /Page'` undercounts on compressed xref PDFs
(120 vs true 127) — verify with `pdfinfo` or a real PDF parser BEFORE
committing/sending a bundle (this caused a stale 120-page file to be
committed once; fixed by re-pull + pdfinfo check). (3) **Before/after
old-vs-new comparison figure recipe** (`scripts/avfix_before_after_p127.py`):
read the SAME converged columns from both vintages (old v220826, new
v260926), render P101-layout density + median-[M/H] per SHBOOST branch,
LOCK the colorbar scales old↔new so the delta is visible, star counts in
titles, numeric old/new counts in a JSON sidecar. The SHBOOST=True row MUST
come out byte-identical (control proving the patch didn't touch it) — verify
by sidecar count equality, not pixels (titles differ). (4) P90 t-SNE / P91
UMAP on the 3.4M 1%-rest subsample take HOURS on nnewl3 CPU (UMAP ~3.7 h,
t-SNE 6 h+ and still running) — user prefers keeping them running at full
subsample ("we have time"); deliver the other plots first, send embeddings
as a 2-page addendum on completion. (5) Deliverables: repo-root
`sh26_all_figures.pdf` = 127pp v260926 bundle; `sh26_all_figures_with_comparison.pdf`
= 128pp with the before/after as page 1 (pypdf PdfWriter.append order).

Metallicity-dip diagnosis in heliocentric Cartesian maps ("Sauron's eye", S-series ad-hoc figures, 2026-09-20): verified findings (SH26-solution calibration drift at R_GC ≳ 8–10 kpc — NOT an AVFIX artifact, NOT a population, NOT a distance error; GSPH flat control, +0.9…+1.4 dex met50 offset in the eye zone), the staged methodology (radial profile → giant/dwarf + Δr split → azimuthal asymmetry → independent-solution control → GSPH calibration), and the S-series plot conventions: `references/sauron-eye-diagnosis.md`.

## Run patterns

All 50M runs: `--no-cuts --threads 16 --memory 64GB`.

**50M runs go FOREGROUND in ~8-plot chunks** — never background:

```
cd /home/hermes/projects/SH26
PYTHONPATH=src python3 -m sh26 plots -p 43-50 \
  --data data/sh26_joined_50m.parq --no-cuts --outdir paper/figures \
  --threads 16 --memory 64GB
```

Chunks ≈ 25–100 s each (warm page cache). 200k: single foreground call,
`--threads 8 --memory 8GB`.

Rebuild combined PDFs after each suite:

```
python3 scripts/combine_figures.py -i paper/figures -o sh26_all_50m.pdf
```

Param override without code edits: `--param pNN.key=value`
(`cli.parse_params` coerces int/float; P90 uses it for `subsample`).

## Adding a new figure

1. Write `src/sh26/plots/pNN_<name>.py` defining module-level
   `SPEC = PlotSpec(id=NN, name=..., title=..., columns=[raw parquet cols],
   derived=[...])` and `def make(df, ctx)`.
2. `ctx.save(fig, SPEC, n_points=...)` is the only save path — it injects
   the red `PNN` tag, rasterizes dense collections, writes
   PNG + PDF + JSON sidecar.
3. Verify: `PYTHONPATH=src python3 -m sh26 list` (registry auto-discovers),
   smoke-run `-p NN` on `data/sh26_cache_200k.parq --no-cuts` (the 2000-row
   fixture must also render — keep skip-guards at <10 rows, not <100).
   XY-map design conventions: `references/p113-xy-4recipe-boxes-20260827.md`.
4. Execute the requested catalogue scope and verify the PNG/PDF/JSON outputs. Refresh the existing complete PDF by verified page replacement or append, preserving other sections; do not reconstruct it blindly from standalone figures. Complete the standing verify → scoped commit → normal push workflow unless the user explicitly restricted Git operations; verify the remote hash before reporting success.

**Cross-solution plots (P129, 2026-09-01):** for a figure built purely on
the SH21 (or other) solution, add `_sh21`-suffixed derived columns
(`XGal_sh21`/`YGal_sh21`/`ZGal_sh21` exist) — two edits: `DERIVED_DEPS` in
`src/sh26/columns.py` + a block in `lazy_catalog._derive` reusing the same
rotation with `dist50_sh21`. Then the plot just swaps `columns` to the
`*_sh21` raw cols and `derived` to the `_sh21` names; the rest of the
layout is copyable verbatim. Quick coverage check before promising a
cross-solution plot: `*_sh21` columns are jointly finite on 96.2% of
converged historical 50M (39.18M/40.72M); unavailable matches drop out via the finite-position mask. Inspect nulls and sentinels explicitly: the full audited release represents unavailable SH21 model counts as null, not zero, and the reference table contains successful solutions only.

## Hard convergence filter (2026-08-16)

`LazyCatalog.get()` (and legacy `dataio.Catalog`) ALWAYS filter
`MISSING == False` (converged rows) FIRST — before quality cuts, dist
cuts, and derived columns. `MISSING` is always included in the column
pushdown; there is no CLI flag to disable it. Log line:
`converged (MISSING == False): N -> M rows`. Consequence: P63/P64
(SHBOOST True/False panels) now show only converged stars — the
"non-converged" population is excluded by construction from all figures.
On 50M: 50,000,025 -> 40,719,146 converged.

## Critical pitfalls (all hit in production)

Full rule set: [references/critical-pitfalls.md](references/critical-pitfalls.md).

Topics: Host RAM pressure from other tenants; Background terminal jobs die at ~P12 on full 42+ plot runs.; Deredden per-selection, not per-catalog; Never pass `--memory 4GB`; Unit trap; `np.searchsorted` join: the SEARCH array must be sorted; Ramos+2022 `DistWGBPRP`/`Vlos` are SPARSE; Sentinels, not NaN; `l` ∈ [0,360); Keep convergence and SHBoost availability independent.; Template-generated plot modules; `mollweide_map`'s default colorbar is FIGURE-level horizontal; nnewl3 git source is a STALE local mirror — git-based deploys can fail; Artifact relay over two SSH hops: tar PIPING doesn't work — use base64 file; Two-hop SSH pitfall; One SSH hop per tool call; Model-typed base64 corrupts silently; Open-ended histogram bins swap easily; matplotlib fill_between/plot have no `step` kwarg; pyarrow 25 filter API; Star count in every figure title; This sklearn build's `QuantileTransformer` (1.9.0) has NO `n_jobs` kwarg; Boolean-mask length mismatch; `pkill -f <pattern>` can match the tool call's own command line; Consistent colormap across a multi-panel figure; Naive "red pixel" QA false-positives on magma; One canonical figure per plot number in the bundle.

## QA pattern (programmatic, no vision dependency)

After each run, before committing:

```python
import json, glob
from PIL import Image
import numpy as np
for f in sorted(glob.glob('paper/figures/sh26_p*.png')):
    meta = json.load(open(f[:-4] + '.json'))
    im = np.asarray(Image.open(f).convert('L'))
    print(meta['plot_id'], meta['n_points'], round((im < 240).mean(), 3))
```

Check: sidecar `n_points` sane vs expected class sizes (converged-only
sample since 2026-08-16: 50M -> ~40.7M rows; RC ~3.8M, SMR ~44.7k);
non-white fraction > 0.05 (no blank canvases). `vision_analyze` may be
flaky (timeouts; fails on full-res >5000px images) — downscale with PIL
`thumbnail((1100,1100))` before vision; treat it as spot-check, not gate.
It can also be fully unavailable (aip-best model: HTTP 400 "At most 0
image(s) may be provided" on EVERY call, 2026-08-27) — when so, rely
entirely on programmatic QA (n_points, non-white fraction, per-quadrant
color-band density) and tell the user which checks were skipped.

## AVFIX finished-star Galactocentric projection (on demand)

- Use only published/successfully finished AVFIX v5 output TXT rows. The columns `glon`, `glat`, and `dist50` are the output-star longitude/latitude in degrees and StarHorse median distance in kpc; preserve `ID` as exact int64 (never round-trip Gaia IDs through float64).
- Follow the canonical SH26 frame: `XGal = -8.19 + dist50*cos(glat)*cos(glon)`, `YGal = dist50*cos(glat)*sin(glon)`, `ZGal = dist50*sin(glat)`, with angles converted to radians. For the `large` projection, select `|ZGal| < 50 kpc` and set both XY axes exactly to `[-50,50] kpc`; do not pad the range.
- Refresh the published tile snapshot before plotting. Read output tables one tile at a time; retain a per-tile/output-row audit and write calculated per-star positions to Parquet rather than holding all input columns in memory. Require the plotted hexbin sum to equal the number of in-window rows, and store the snapshot time and exact included tile list in metadata.
- Distinguish all finished output rows from positive-distance rows and displayed rows; report rows excluded by the vertical cut and by XY limits separately. The partial AVFIX sky footprint can occupy only one side of the XY plane until the opposite-longitude tiles finish—do not imply this is a full-sky Galaxy map.
- This is a separate on-demand diagnostic; do not add it to the two-hour progress cron unless explicitly requested.
- Reproducible full-published workflow: `/lustre/arm2arm/hermes/avfix_recovery/avfix_xy_published_20261005.py` runs `init`, `batch START END`, `render` on idle nnewl3, with durable per-tile XY arrays and sidecar under `/lustre/arm2arm/tmp/hermes/avfix_xy_20261005/`. The frozen snapshot resolves each publication manifest to `private_science_archive` when present, otherwise `v5_retry_clean/packages/results<T>.tar.gz`; hash-check against the published manifest, parse canonical TXT `glon/glat/dist50` by header, and count exclusions. Parallel batch launcher `/lustre/arm2arm/hermes/avfix_recovery/avfix_xy_parallel_20261005.sh` splits 875 tiles into seven 125-tile ranges; serial 200-tile shell execution exceeded the SSH/tool limit after 126, but per-tile `.npy`+`.json` makes restart idempotent. For the 2026-10-05 frozen snapshot: 875 tiles, 47,086,477 successful output rows; 47,075,685 displayed; 32 excluded by |Z| and 10,760 by XY limits; hexbin sum matched exactly. The figure and JSON are `AVFIX-XY-01_published_XGal_YGal.*`. A single long footer overflowed the right canvas edge; split it into two short figure-text lines and visually QA before delivery. Refresh the snapshot directory name for a new vintage, never silently reuse old tile arrays against changed manifests.
- For the user's corrected `AVFIX-MAP-05` (XGal/YGal coloured by **median met50**, not l/b), `/lustre/arm2arm/hermes/avfix_recovery/avfix_xy_met50_20261005.py` reads each same pinned archive's `glon/glat/dist50/met50`, verifies row count and byte-identical float32 XY against the earlier 875-tile snapshot, and stages per-tile three-column arrays. Parallel seven-range runner `avfix_xy_met_parallel_20261005.sh` completes before `render`. Use Matplotlib `hexbin(..., C=met50, reduce_C_function=np.median, gridsize=512, mincnt=1)` on ALL finite metallicities, fixed [-1.75,+0.5] dex `RdYlBu_r`, neutral grey empty cells, exact ±50 kpc XY and |Z|<50. The 2026-10-05 snapshot has 47,075,685 in-window rows, zero nonfinite met50, 36,654 occupied hexes. The dated PNG+JSON are registered in `~/.hermes/scripts/avfix_figure_registry.json`; retain the older l/b image under its dated filename but do not call it the current MAP-05.

## Exact full-catalogue median hexbins (P128 three-panel revision)

- P128 now intentionally means **ALL / SHBOOST=True / SHBOOST=False XY median SH26 met50**, not the historical two-panel SH21-prior map. Preserve its compatibility slug `sh26_p128_cartesian_met_map_sh21`, but use the current title/spec. Defaults: gridsize=512, exact inclusive ±50 kpc XY, RdYlBu_r [-1.75,+0.5], N≥1, no Z or metallicity-uncertainty cuts. Derive XY from l/b/dist50 in float64; do not read stored old coordinates. Null SHBOOST belongs only to ALL.
- For exact medians at hundreds of millions of rows, stream narrow Arrow batches, compute Matplotlib-compatible hex IDs, and spool structured `(hex:int32, met:float64, flag:int8)` records into `hex_id % nshards` disk shards. Every hex lives in one shard; use pandas groupby median on each shard, never a median of partition medians. Retain a compact NPZ aggregate for no-catalogue rerendering. `scripts/run_p128_threepanels_full.py` and `tests/test_p128_threepanels.py` are the tested SH26 implementation; 128 shards held peak RSS near 2.2 GiB for the full v091026 run.
- Validate lattice assignment against Matplotlib's own offsets and medians at several gridsizes, including corners, singleton/even cells and empty input. Matplotlib pads X by 1e-9 of the width and uses strict d1<d2 for lattice ties. Enforce the exact XY window before binning. Require ALL=TRUE+FALSE+NULL at every count stage and per hex; independently verify selected real full-catalogue cell medians against NumPy from raw shard values.
- In registry-wide smoke tests, external-data plots may read full shared data even when the supplied frame is a tiny fixture (P136 is one such case). Do not assume all smoke tests are lightweight: inspect actual plot dependencies or deselect unrelated external full-data renderers. An isolated source deployment without `.git` predictably fails tests requiring a Boolean git_dirty; report this environment limitation rather than altering science/provenance code.

## P80 RV-only refresh and count semantics

- For appearance-only revisions, verify the retained full-selection cache's vintage, selection and provenance, then rerender from that cache without resampling or rescanning the parent catalogue. Preserve the original scan receipt and record the new renderer hash separately; changing colour normalization does not constitute a new catalogue scan.

- Preserve P80's established science cuts and one-sided hot criterion `V_pec,los > 50`; do not silently substitute `abs(V)>50` or introduce RV-error cuts. Distinguish finite Gaia DR3 RV coverage, the science-selected sample, local inclusive 6<=R<=9, and each plotted window. P80's RV comes from `gaiadr3/GaiaSource.float32.parq` via source_id; proper motions exist but this diagnostic does not use them.
- For a narrow full-catalogue refresh use `analysis/p80_rv_update/run_full.py`: stream 131072-row Arrow batches through project `_derive`, keep the original native-dtype selection and spool selected rows; pass full parent/finite-RV counts via frame attrs. Count display clipping separately, enforce the hex extent before hexbin and assert its sum. Embed `n =` in each panel title to suppress PlotContext's automatic parent-count suffix. Label the actual sigma bin, not a maximum over preceding bins.
- For a P80 display-only change, use `analysis/p80_rv_update/rerender_density.py` on the SHA-256-verified full selected cache, not another catalogue scan. Panel (a) is a 512-grid number-count hexbin with `LogNorm`, mincnt=1 and labelled stars-per-hex colourbar; preserve panel (c)'s separate grid and science values. Assert panel (a)'s bin sum equals its in-window count and compare every prior science field. `integrate_density.py` replaces existing P80 findings in place (no repeated addenda), preserving detailed TOC and verifying text/dimension/raster identity on every untouched page.
- Verify with the synthetic test, unchanged-selection comparison against the pre-fix module, and independent streaming selected-cache audit. Preserve the full bundle rather than rebuilding from stale canonical singles; `analysis/p80_rv_update/add_to_full_pdf.py` replaces one page and appends findings while comparing every untouched page's text, dimensions and raster and preserving detailed bookmark destinations/styles (ignore regenerated xrefs). Matplotlib may extract an em dash as a newline in PDF text: identify a figure by its stable distinctive title substring, not exact punctuation.

## v091026 campaign lessons (2026-10-09)

- Current post-AVFIX vintage = **v091026** (v220826 + fresh 940-tile AVFIX lookup from verified archives: scripts/build_lookup_v091026.py + merge_v091026.py). v190926/v260926 above are SUPERSEDED: only 147/940 of their tiles had correct input (stale final/results/splits/ snapshot). Runner/launchers: scripts/run_plot_full_v091026.py, launch_paper_full_v091026.sh (4-way) and _heavy.sh (strictly sequential); outputs in /lustre/arm2arm/hermes/sh26_full/paper_full_out_v091026.
- UMAP/tSNE plots (p72-75, p90, p91) need ~150-180 GB RSS each at 402M. Run concurrently with other jobs on nnewl4 they were silently OOM-killed (p72/73/74: log stops after 'converged', no traceback). Run them one at a time on idle nnewl3.nnew (user OK'd using nnewl3 as a second interactive node): solo p72 ~26 min, p73 7, p74 9, p75 14, p90 >35 min. p90/p91 are the backlog.
- Killing a launcher can also lose light children (p92 vanished); check ps and the PDF list, kill by PID.
- Log 'done' counts mix nodes (shared lustre); count PDFs in the out dir for real bundle size. User wants ready plots delivered as a partial PDF while heavy ones still run (combine_figures.py on nnewl4 with sh25 env; fitz present, pdfinfo absent).
- External-catalogue validation plots P130-P134 (El-Badry+21 wide binaries; Kallimanis+26 open clusters): pre-join catalogue x SH26 with scripts/elbadry_join.py / kallimanis_join.py (24 procs, per-part searchsorted, ~20 s), plots read the joined parquet (`find_data()` searches repo data/, then /lustre/arm2arm/tmp/hermes). TAP tables: J/MNRAS/506/2269/catalog (BinType, R), J/A+A/713/A82/tableg1+tableg2 (ClDetRate). Verify units through the producing code, not plausible stellar values: `tools/openiso.py` converts `age = 10.**(logAge - 9.)` to Gyr; `calc/posterior.py` forms age quantiles from model `age`, and `tools/saveresults.py` writes them. For mass comparisons, trace `Mass`→`mass` separately from `Mini`→`mass_ini`; the inspected posterior uses model `mass` for `mass50`. Recheck these bindings against the source snapshot of the catalogue being analysed. VizieR TAP quirks: `SELECT *` from the exact `J/..../name` table works, `TAP_SCHEMA.columns` returns nothing (use a `TOP 3 *` query for the schema); background curl needs `terminal(background=true)`, not `nohup`.
- Run-list drift: the deployed `/lustre/arm2arm/tmp/paper_full/src` only knew plots up to P123, so a wave built from its registry silently omitted P124-P129 (and any later plot). Before a full-registry campaign, diff the deployed `ls src/sh26/plots` against the repo, or build the id list from the repo registry. Fix used: tar the repo `src/` to a fresh dir (`paper_full_head`), sed-clone the runner to point at it, and render the missing ids (3-way xargs) into a separate out dir; then merge PDFs in the bundle.
- Bundle assembly across several out dirs: symlink every `sh26_p*.pdf` into a stage dir and run `combine_figures.py -i stage` (it sorts by P number); verify page count with PyMuPDF (`fitz`, `pdfinfo` absent) and check for ONE page per P number.

## Convergence-gap and archive-ingestion audits

- Treat `MISSING=False` as catalogue solution availability until ingestion completeness is verified; do not describe `MISSING=True` as failed scientific inference merely because it agrees with an absent/nonpositive model count. Both fields can inherit the same missing result-table join. Route convergence-deficit investigations through `references/full-catalog-migration.md` → “Archive-to-catalogue completeness audit” before considering inference reruns.
- When ingestion loss is demonstrated, revise the interpretation of earlier convergence maps and quality summaries explicitly: their existing-subset statistics remain measurements of that vintage, but missingness correlations no longer establish inference-failure mechanisms or full-population representativeness. Preserve historical reports with the correction recorded; do not silently change their denominator or claim the recovered population was already validated.
- For a requested clean S3 convergence count, use the `s3-minio-utilities` full-byte census workflow and report physical result rows, exact unique successful IDs, conflicting duplicates and current-manifest replacement counts separately. Do not label catalogue-success plus omitted-archive-success arithmetic as a certified S3 total or repaired release. Match live object hashes to audited archives before extending local findings to S3, and keep old-input successes inside replaced AVFIX scopes excluded from current recovery claims.
- Before interpreting SH21→SH26 coverage losses as failed inference, reconcile the exact same-ID population and trace successful archive rows through the split tables into the final join. `MISSING` was constructed from result-table presence, so it does not identify a scientific failure mechanism. In v091026, unmatched `nummodels_sh21` is nullable, not zero; verify each vintage instead of repeating the older sampled-catalogue convention. A success-only reference catalogue cannot distinguish an absent match from a true failed fit.
- Inspect every TXT member in result tarballs before accepting a converter's selection. The defective historical REANA `r2parq.py::read_txt_from_tar` selected `txt_members[0]`; inspect the current deployed source before assuming this defect remains. Resumed archives can list a `_backup_.../` TXT before the complete root TXT. Reproduce that function read-only against an actual split, checking exact IDs and every column, then census root-success IDs omitted from splits and crosswalk them to the current catalogue. Validate the selected member's branch-specific basename and required header/schema as well as IDs: a headerless one-row TXT from the other branch can be interpreted as column names, return an empty frame and silently skip the split. Do not union arbitrary backup posteriors into a release or repair inputs during an audit.
- Separate later replaced-input scopes before assigning archive omissions a current causal label. Old successful WITHOUT_SHBOOST results inside the 940-tile AVFIX scope may have been superseded; use the actual merge-items manifest and producing journals, not only the old success archive. Keep full-catalogue ingestion counts separate from a small, geographically selected journal trace and never extrapolate that trace's scientific/numerical failure fractions globally.
- Validate published v5 outcomes using the pinned archive hash, commit-frame checksums, latest-event agreement with the journal, successful TXT IDs, and input/attempt hashes. A generic `not_converged` event does not uniquely prove no admissible models: `post.good` can also become false in GMM summarization. Conversely, a GMM finite-value validation exception with finite posterior support is a demonstrated numerical/output failure, not evidence that the star had no supported posterior.

## Clean tile-parallel release rebuilds

- Rebuild successful-only catalogues from the frozen canonical archive rowsets, not from the previous parent catalogue. Left-enrich each branch with unique original-source keys before concatenation, quarantine all conflicting posterior IDs, and require exact source-set reconciliation before promotion. Keep model vectors atomic and recompute flags/derived fields against the final stored precision.
- Apply the user's approved keep-first policy to duplicate enrichment/parent lookup IDs: define first by frozen source-file order and original row index, retain the whole first record with `drop_duplicates('source_id', keep='first')`, and retain duplicate/conflict counts and alternatives in audit sidecars. Never let worker completion order decide the winner or use `groupby.first()` to synthesize a record from different rows. This enrichment policy does not override the separate scientific-posterior conflict quarantine. Test row-set conservation, no fan-out and invariance to worker scheduling before resuming a blocked join.
- Make the user's final sanity report a post-write acceptance gate: independently scan all final tile Parquets for rows, exact unique IDs, branch totals, solution availability, schema and tile ownership; reconcile the exact output ID set to accepted S3 IDs minus explicit quarantine. Report enrichment match/finite-value counts for Gaia PM/RV, SH21, SHBoost, BJ21 and Weiler without dropping stars lacking comparisons. Compare old and new ID sets for common, recovered and old-only sources, and changed posteriors; a net count increase is not the recovered-source count. Expected totals are assertions to test, not numbers to force.
- Scope enrichment uniqueness checks to retained scientific IDs: input duplicates belonging exclusively to already quarantined posterior IDs must not block unrelated retained rows. If the user explicitly authorizes keep-first enrichment, define first by the frozen source-file index and original row order, retain the entire first record including nulls (never `groupby.first`), and audit all alternatives and differing columns. Preserve deterministic order through stable coarse/tile partitioning and test shuffled worker-completion order. Do not extend this permission to conflicting scientific posterior vectors unless explicitly authorized.
- Treat the actual post-write catalogue as the acceptance target: scan every final Parquet, prove exact int64 source-set/branch/row-count preservation and derived consistency, independently counter-check enrichment values, and report old/new unique-ID overlap, recovered and old-only sets separately. Net count gain is recovered minus old-only, not the recovered count. Compare retained posterior vectors against every distinct old version and report ambiguous old duplicates instead of silently choosing one.
- Inspect source-ID ordering before selecting partition granularity. Fine partitioning randomly ordered SH21 files can create millions of tiny fragments; use a bounded coarse partition followed by exact-tile reduction, while preserving already verified ordered-source partitions. Do not rescan each global enrichment source independently for every tile.
- Parse posterior TXT floats with pandas `float_precision='round_trip'` when comparing to Python-float scientific digests. The default C-parser conversion can change the last float64 bit and correctly fail a frozen digest comparison. Keep Gaia IDs explicitly int64 throughout.
- Fix the original archive converter as well as a replacement release reader when authorized. Preserve a hash-verified original, inspect active callers and repository tracking, test backup-first/wrong-branch-first/headerless/ambiguous members, and compare every canonical column on real archives before atomic deployment. Never regenerate historical split files merely to validate the converter repair.

## Bounded full-catalogue quality-atlas checks

- Structure broad quality investigations in this order: freeze vintage and processing lineage; reconcile parent/converged/unique-ID populations; audit field availability and posterior intervals; compare identical stars with SH21 and SHBoost; stratify by magnitude, parallax S/N, sky and stellar regime; then synthesize external benchmarks. Deliver many numbered multi-panel evidence figures with explanatory PDF pages, compact statistics and reproducible code, not only a gallery or optimistic headline.
- When synthesizing catalogue quality, start with a qualified verdict, then separate measured gains, degradations, integrity findings and untested mechanisms. Distinguish new catalogue-validation findings from novel astrophysical discoveries; neither many diagnostic plots nor convergence establishes global accuracy. Report exact full-catalogue counts separately from benchmark-subset results, and retain display-conditioning/binning qualifications when quoting approximate atlas medians in chat or paper prose.
- Keep capability, precision, external consistency and independent accuracy separate in every release comparison. Resolve release names through their publication identifiers before treating SH21 and an author-year SH22 citation as different baselines. Compare usable, equivalently selected populations rather than parent-row totals when claiming greater coverage; verify the older magnitude limit before claiming greater depth.
- Identify a named patch by its actual code change, consumed inputs and producing-run provenance before attributing a gain. Distinguish Weiler photometric calibration from arbitrary-S/N magnitude/distance inference; neither a citation nor a newer catalogue filename proves which rows consumed which implementation. Separate observational release comparisons from controlled patch-on/off tests; obtain authorization before new inference reruns.
- When progress is requested, report verified milestones separately: scan, aggregation, rendering, numerical checks, visual QA and packaging. Give measured row/part/figure counts where available rather than an invented overall percentage. A successful scan or scheduler exit is not a finished atlas; notify completion only after checking final artifact handles and deliver the PDF directly.
- Reconcile progress checkpoints with fresh `squeue` and `sacct -j <ids> -n -P -o JobID,State,ExitCode,Elapsed` before describing a build as running. Empty squeue output requires terminal-state inspection, not reliance on the last JSON checkpoint. On cancellation or failure, record the reason, last durable tile/row counts and replacement job IDs in the status artifact; label retained files as written, not release-validated. Do not publish an ETA from mixed preparation/build phases or a stale running flag.

- Stream narrow Arrow batches inside a bounded Slurm allocation and retain additive count histograms plus explicit per-branch count/tail ledgers. For exact uniqueness at hundreds of millions of rows, shard non-null source IDs as int64 to disk and count multiplicities per shard; do not assume a joined catalogue has unique IDs. Label plots row-weighted if duplicates are retained.
- Validate rectangular-bin assignment against `numpy.histogram2d` on an actual float32 catalogue part as well as synthetic fixtures. Multiplication-based float32 cell indices can round a near-edge value into the neighbouring bin while preserving total counts. Promote coordinates and use explicit-edge `searchsorted(side='right')`, special-casing the inclusive rightmost endpoint; test float32 neighbours of edges. Quantiles from histograms must carry bin bounds and explicitly state whether they are conditional on displayed windows, with disjoint tails counted.
- Audit prediction availability by explicit population and column, not finiteness alone. In v091026, the full SHBOOST=False branch stores `xgbdist_av_mean=float32(-0.1)` and sentinel atmospheric means; the AV constant is an unavailable-input filler, not a SHBoost prediction. Restrict primary SHBoost comparisons to explicit True and retain False/null availability counts. Do not globally remove negative SH26 AV50: finite negative posterior extinction remains valid.
- Inspect the flag-producing source and compare its recipe against current columns before labelling stored SH_OUTFLAG stale or copied from SH21. `sh26_add_shoutflag.py` constructs SH26 flags and `merge_v091026.py` refreshes patched rows; the last digit flags ANY failed floor criterion (negated AND), despite the historical docstring saying ALL. Exact reconstruction agreement tests implementation consistency, not scientific quality calibration.
- Count zero-span q16/q50/q84 intervals separately from nonfinite or unordered triplets. An ordered triplet can still have zero width; report these cases by parameter and input branch, exclude them from divisions/log-width ratios with explicit denominator accounting, and never call them perfectly precise measurements.
- When zero spans coincide with a retained-model threshold, test the exact boundary in a full narrow scan and inspect the actual summarization branch. `nummodels` can count model-distance-extinction cells, not independent stellar models or ESS, and can be recomputed after an earlier acceptance cut. Exercise the complete inspected marginal-summary method on labelled synthetic support rather than testing its quantile helper alone: a histogram branch can change widths above its threshold. Compare available raw TXT float64 values with float32 casts before blaming serialization; state the retained file's row scope instead of calling it a complete tile. Do not promote one producing-attempt hash match to all-source provenance.
- Distinguish requested Slurm memory from measured accounting. Preserve anomalous MaxRSS values and investigate their semantics before claiming a bounded-memory result; a successful allocation request does not verify actual peak usage. For repeated-ID extraction spread across every part, prefer bounded batch filtering even when all output rows fit in memory.
- Check final PDF text bounding boxes as well as Matplotlib canvas bounds. Font metrics can put PDF titles/y-labels outside the page even when PNG renderer checks pass; increase constrained-layout outer padding and rerender the retained aggregates rather than rescanning the catalogue.

## Style conventions (user rules, non-negotiable)

- White background; hexbin (user prefers plain hexbin over smoothed
  approaches — speed). For crowded number-density panels, including P80's first RV-versus-|Z| panel, use star-count hexbins with logarithmic colour normalization, not opaque scatter. Use `gridsize=512`, `mincnt=1`, `cmap='viridis'`, `norm=LogNorm(vmin=1)` and a labelled stars-per-hex colourbar; leave coordinate axes linear unless separately requested. Preserve the existing selection and display limits, prefilter the exact window, and assert the bin-count sum equals the displayed star count. Do not confuse counts per hex with probability density or physical volume density.
- **Axis labels carry the actual column name** (`(col: <name>)`, derived
  cols labeled by derived name).
- Every figure carries the `[PNN]` plot number (injected by `ctx.save`).
- One numbered file per figure + JSON sidecar; full catalog, `--no-cuts`.
- CMD/Kiel diagrams: invert axes only, no xlim/ylim changes beyond data.
- **Galactic XY map box selections (user spec, 2026-08-27, P113):**
  large = |ZGal|<50 → xy [−50,50]²; medium = |ZGal|<5 → [−20,0]×[−10,10]
  (X asymmetric, as given); inner = |Z|<3, |Y|<3.5, |X|<5 → [−5,5]×[−3.5,3.5].
  **Axis range = the selection cut exactly — user rejected padded ranges**
  ("wrong ranges", 2026-08-27). Selections apply on the SH26 solution; 4-recipe X–Y comparisons (BJ /
  Weiler / SH21 / SH26) select ONE star set and propagate each recipe's
  own distance through the same (l, b) — full design + per-recipe column/
  unit table: `references/p113-xy-4recipe-boxes-20260827.md`.
- English, concise.
- **Ad-hoc diagnostic plots (S-series, 2026-09-20):** each ad-hoc diagnostic figure gets its own S?? number, and the badge must be baked into the IMAGE itself (corner text, bold, `path_effects=[pe.withStroke(linewidth=4, foreground="black")]` outline) so the user can reference panels by number; multi-panel figures get per-panel sub-labels (S11a/S11b).
- **LOCKED color scale across comparison panels:** paired panels (all-stars vs filtered, old vs new vintage) must share the same vmin/vmax — for met50 the user-standard is **[−1.75, +0.5] dex**; per-panel percentile auto-scaling was rejected ("image is wrong… keep the scale as before for both plots").
- **All-stars diagnostic maps:** unless the user explicitly asks for quality cuts, the default binning is ALL converged stars (MISSING/SHBOOST filter only), cell = median of ALL stars in cell, N≥1, no σ<0.3 / N≥4 cuts — the quality-cut variant is "not the same plot" to the user.
- **Sun-centered window spec:** "−8.2 + [−10:10] around the sun" = X_Gal ∈ [−18.2, 1.8], Y ∈ [−10, 10]; X_Gal = −8.19 + dist·cos(b)·cos(l), RSUN_KPC = 8.19.
- Large ML embeddings: user prefers **subset-first** (1% → 10% → full),
  seeded (42), reproducible; "stop watching" = no continuous watchers,
  status on request only — see P90 + `references/p90-long-embeddings.md`.
