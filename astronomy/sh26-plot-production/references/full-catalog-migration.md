# Full catalogue migration and ingestion verification

## Archive-to-catalogue completeness audit

Use this sequence when a newer catalogue appears to have fewer successful solutions. Audit read-only before changing conversion code or starting inference reruns.

1. **Freeze the population and semantics.** Pin the current catalogue, original reference table, converter and merge manifests. Read parent data directly rather than using a converged-only plotting loader. Inspect how `MISSING` is constructed and whether the reference is success-only. Build the four same-ID availability cells, with separate row-weighted and exact unique-ID totals; call absent entries “unavailable” unless a failure record exists. Keep availability accounting on all unambiguous IDs separate from covariate plots that quarantine science-conflicting duplicates.
2. **Enumerate archive members without extracting over production.** Use `tarfile.open(path).getmembers()` and `extractfile(member)` to inventory every candidate TXT path, size, header and branch identity. Archive order is not provenance: a backup may appear first, and a wrong-branch headerless row can be silently parsed as an empty table. Require exactly one expected canonical member with the correct schema; ambiguity is a failed gate, not permission to choose the first, newest or largest file.
3. **Reproduce the existing ingestion path.** Invoke the actual converter read-only on a representative bad archive and a clean control; compare its returned split with the on-disk split by exact source IDs and every column. Establish a concrete chain from successful per-star log → canonical result row → omitted intermediate row → final missing entry before naming an ingestion cause.
4. **Census the effect, not just examples.** For each pinned archive, retain complete-result successes, actual split IDs, omitted successful IDs and archive hash. Validate positive model support and finite positive distance. Join candidate omissions by exact int64 ID and branch to the entire current parent; count unique IDs, duplicate rows, final successes and final absences separately. Persist per-archive receipts and batch progress so a long archive census resumes safely.
5. **Apply replacement precedence before causal attribution.** Crosswalk candidates against the actual later-rerun input scope and merge-items manifest. Older successful results in a superseded scope are not automatically valid recovery candidates. Separate demonstrated baseline ingestion omissions, superseded old solutions and unexplained current absences; never union arbitrary backups to maximize the success count.
6. **Trace residual failures through terminal outcomes.** Check archive hashes, input/attempt identities, commit-frame checksums, latest journal events and successful TXT IDs. Distinguish unprocessed/missing outcomes, recorded non-convergence, computational/output-validation failures and successful outputs lost downstream. A generic `post.good=False` can arise during support selection or GMM summarization; finite posterior weights with nonfinite GMM parameters support a numerical-summary diagnosis, not “no stellar model fits.” Report traced denominators and do not extrapolate geographically selected tiles to a global cause fraction.
7. **Present evidence with explicit denominators.** Deliver an availability accounting plot, sky/observable diagnostics and a cause-breakdown plot, with ALL/True/False counts. State whether each plot uses all unique IDs or a conflict-quarantined subset. Describe current successes plus demonstrably omitted successes as a counterfactual availability total, not a repaired or accuracy-certified release. Revise earlier convergence language when the ingestion mechanism invalidates it.
8. **Keep repair separate from diagnosis.** Seek approval before rebuilding production. A proposed repair must use explicit member selection, preserve superseding rerun precedence, retain conflicting-source quarantine, write a new vintage and verify archive→split→final conservation. Restore already-computed valid results before proposing expensive inference reruns; successful audit reproduction does not itself validate an unexecuted repair.

## Tile-local clean-release procedure

Use this architecture after approval to rebuild from an audited result inventory. Validate the implementation with a pilot before describing it as production-proven.

1. **Freeze authority and output scope.** Pin the live-S3 inventory, object hashes, canonical member names and publication replacement manifest. Decide whether output contains successful solutions only or the entire parent population. Keep the old release immutable and write a new staging version. Replacement authority covers the complete rerun input scope, including later failures; never recover an obsolete success over a newer terminal outcome.
2. **Prepare enrichment once.** Inspect the actual source schemas and producing join recipe. Partition Gaia, SH21, SHBoost and distance-reference metadata into the same tile convention, or use verified compatible lookups. For Gaia level-5 NESTED ICRS, compute `hp = source_id >> 49` using integers and verify against existing input tiles; do not use Galactic-coordinate HEALPix. Preserve nullable IDs without a float conversion. Validate right-hand uniqueness before joins; quarantine conflicting metadata or expose it explicitly rather than multiplying science rows.
3. **Construct one task per sky tile.** Extract the correct canonical WITHOUT_SHBOOST member, using its authoritative replacement where required, and separately extract WITH_SHBOOST. Validate branch/header/schema, hashes and posterior columns. Collapse scientifically identical duplicates, retain provenance, and quarantine conflicting solution IDs according to a global conflict list. Identical field values with different provenance are not the same problem as conflicting posteriors.
4. **Enrich branch tables, then concatenate.** Left-join each successful branch table to its input and external metadata with unique-key validation, assert unchanged source-ID sets and row counts after every join, stamp the branch flag, then concatenate the branches. Reject unexplained cross-branch overlap. Missing external measurements remain null and must not delete a successful posterior. Keep the complete posterior vector together; recompute flags and stored derived coordinates/photometry from that vector rather than inheriting stale values or stale consumed-input claims.
5. **Pilot before scale-out.** Include a clean control, backup-first archive, wrong-branch/headerless-member case, authoritative replacement and dense tile. Test adjacent large IDs, identical/conflicting duplicates, absent enrichment and interrupted/resumed writes. Verify independent parser agreement and measure peak memory plus S3 throughput. Reuse cached archives only when their bytes match the frozen S3 hashes.
6. **Run bounded parallel tile workers.** Use scheduled allocations on the preferred node pool. Feed immutable tile identities through a shared claim queue or immutable shards, start large tiles early, cap workers by measured memory and CPU allocation, and limit concurrent S3 transfers. Avoid editing submitted scripts or line-indexed task lists. Write each tile to a temporary path, validate, atomically rename to `hpNNNNN.parquet`, and publish a receipt with source hashes, counts and output checksum. Write schema-valid empty tiles. Resume only receipts whose input identities and output checksums still match.
7. **Reconcile before promotion.** Require exactly the expected sky-tile set and one final file per tile, schema equality, correct tile membership, global unique IDs and exact conservation of the authoritative conflict-free success set. Compare missing/extra ID sets independently: a net count difference is not proof of the number or identity of missing stars. Reconcile rejected/conflicting IDs separately; do not force output to an expected count by dropping unexpected rows. Preserve branch counts, outcome completeness where available and unmatched enrichment counts.
8. **Publish evidence with the release.** Produce before/after coverage and posterior diagnostics, manifests, checksums and a reproducible build recipe. Mark old reports with their original vintage rather than silently assigning them to the repaired population. Complete verified scoped commit/push for code and reports; keep bulk data and backups out of Git. Promote the default only under the agreed approval gate.

## Converter repair and release-parser equivalence

1. **Preserve the audited original.** Hash and back up the deployed converter before editing; retain immutable source evidence used to reproduce the ingestion defect. Inspect active callers and preserve the existing callable/CLI and output schema rather than making unrelated interface changes.
2. **Select by identity, not order.** Require exactly one canonical member matching tile, expected branch-specific basename and immediate result-directory identity. Permit a validated leading archive path instead of assuming the member sits at tar root. Validate the header before parsing; reject missing/ambiguous members and headerless files. Never fall back to the first, largest or newest TXT.
3. **Verify numeric parsing before duplicate classification.** Parse source IDs directly as int64 and parse scientific fields at reference precision before casting for storage. Where pandas' C reader must match the census's float64 representation, use `float_precision='round_trip'` and compare with an independent parser; tiny parser differences can change posterior digests and falsely create duplicate conflicts. Test difficult decimal strings and large adjacent IDs, not only ordinary values.
4. **Prove both parsers agree.** Test backup-first, wrong-branch/headerless-first, clean-control, repeated canonical member, absent canonical member and nested-path fixtures. Compare all columns and exact IDs on real high-risk archives. Preserve duplicate rows in converter-equivalence tests; apply the release's explicit collapse/quarantine policy separately so parser tests do not hide losses.
5. **Deploy only the verified fix.** Check for active converter users, replace safely, and read back the deployed hash. Record original, backup and deployed identities plus regression receipts. Do not run the converter over existing production split directories as part of deployment testing. A new reader that bypasses the bug does not establish that the legacy converter has been repaired.

## Build-stage progress and handoff

- Freeze manifests and code before queued jobs consume them. Gate final production on successful enrichment preparation and a real end-to-end pilot, then gate release validation on all build shards; failed prerequisites must not release downstream publication.
- Report each stage in its own units: enrichment source files/rows, validated pilot tiles, final output tiles/stars, and verification checks. Enrichment rows can span multiple external catalogues and exceed the science population; do not label them newly processed SH26 stars.
- Combine per-shard progress programmatically and check scheduler state, checkpoint age and failure receipts. Distinguish submitted dependency-pending jobs from running workers and atomic validated outputs from temporary files.
- Retain job IDs, staging path, manifest hash and final success-marker requirements in the handoff. A completed helper agent or a passing parser test is not a completed data release. Use measured pilot/full-worker throughput for an ETA only after the relevant production stage starts.

## Historical architecture snapshot

The remaining dated paths and counts describe an older build, not the current release. Discover the current schema, scheduler availability and processing lineage before reusing them.

Authoritative continuation point: `doc/full_catalog_plan.md` in the repo
(commit f03cfb2, 2026-08-18). This file is the skill-side summary + the
non-obvious recipes. Dataset prep happens in a separate session.

## Full catalog facts (verified 2026-08-18)

- Path (Newton): `/lustre/arm2arm/ipython/SH2025/reana/final/combined/sh26_final_joined/`
- 402,121,784 rows, 4,094 parts (`part.NNNN.parquet`, ~50 MB each), 210 GB
- Schema: 129 cols = 50M schema (128) + `source_id` + 5 PSF phot error cols
  (`{g,r,i,z,y}_mean_mag_error_SH`). **No pmra/pmdec** — PM must be joined
  via `source_id`; no 402M PM file located yet, so P82/P90–P93 stay 50M.
- MISSING/SHBOOST semantics (from the build notebook below):
  base = A∪B inputs; `MISSING` = no match to split tables C/D. All
  downstream joins are LEFT → SH21/BJ21/W25/Gaia cols are NaN on
  unmatched rows **even for converged stars**.
- Expected converged (MISSING==False): ~327M (50M rate).

## Compute: reserved node nnewl3

- Reachable ONLY from Newton: `ssh arm2arm@141.33.4.144` → `ssh nnewl3.nnew`.
  Private IPs 192.168.111.203 / 192.168.119.203 (newton21 subnet); **NO
  route from the agent host** — Dask clients connect via `ssh -L` port
  forward, or run the client process on Newton/the node.
- 96 cores / ~754–770 GB RAM. Dask env:
  `/lustre/arm2arm/SOFTWARE/conda/sh25/bin/python3` (dask 2025.10.0, py3.12)
  — same env the June builds used.
- Node state 2026-08-18: stale **STOPPED** scheduler (PIDs 7770/7773, state T
  since Jun 10) holds :8786 — port accepts connections but never responds;
  kill before starting fresh. No workers; ~728 GB RAM free. CPU contention:
  another tenant's pluto job held ~80/96 cores at check time — **re-check
  before scheduling**.

## Architecture (decided 2026-08-18)

1. Served Dask table on nnewl3: pruned read (51 raw cols) → `MISSING==False`
   filter → derived (`mg0`, `bprp0`, `gj0`, `XGal/YGal/ZGal/RGal`) in
   `map_partitions` → `persist()` ≈ 327M × 60 cols ≈ 60–70 GB (float64)
   / ~35 GB (float32). Also dump a compact converged+derived parquet to
   `/lustre/arm2arm/hermes/sh26_full/` (crash-rebuild + non-server use).
   Watchdog restart; `server_info.json` (address, n_rows, git hash, columns).
2. Plots pull 1–4 columns per plot (never the full frame).
3. **bincount fast renderer**: hexbin/Mollweide/R–Z via `np.bincount` on
   quantized indices for N > ~5M (matplotlib.hexbin on 327M raw points is
   the real wall, not the read). GATE: per-bin sum identity + peak positions
   vs direct render on 50M (P01/P40/P65).
4. **Cost classes (user rule 2026-08-18)**: cheap plots run by default;
   expensive (per-star ML: P72 UMAP panel, P79 GMM full, P90, P91) only
   with `--include-expensive`. P73–P75 binned UMAP stay cheap (cost = cell
   count, not rows).

## Required columns (audited from all 94 SPECs, 2026-08-18)

- 51 raw: core posteriors ×18 (teff/logg/met/mass/age/dist/AV × 50/16/84);
  sky/astro ×6 (l, b, parallax_lindegren2021, parallax_error_fabricius2021,
  radial_velocity, radial_velocity_error); phot ×5 (G_march2021, BP, RP,
  g_mean_psf_mag_SH, Jmag ← gj0); SH21 ×6 (`*_sh21`); W25 ×1
  (dist50_weiler_w25); BJ21 ×2 (r_med_{geo,photogeo}_bj21); SHBoost ×5
  (xgbdist_{teff,logg,met,av}_mean, SHBOOST); nummodels.
- + `MISSING` (always); `ruwe` only if quality cuts (we run `--no-cuts`).
- + 7 derived: X/Y/Z/RGal, mg0, bprp0, gj0 (deps in lazy_catalog.DERIVED_DEPS).
- PM (pmra, pmdec, pmra_error, pmdec_error) NOT in catalog — needed by
  P82, P90–P93; join via `source_id` once a 402M PM parquet is located.
- Per-plot map: re-sweep `SPEC.columns`/`SPEC.derived` over
  `src/sh26/plots/p*.py` with an importlib loop (5 s).

## Catalog build recipe — sh2026_join_executed.ipynb (the proven join)

Build notebook: `/lustre/arm2arm/ipython/SH2025/reana/sh2026_join_executed.ipynb`
(produced the 402M catalog; final readback verified len 402,121,784).

Inputs (all keyed on `source_id`):
- A = `SH2025/IN_SH_2021_RERUN/WITH_SHBOOST/` (SH26, SHBoost branch)
- B = `SH2025/IN_SH_2021_RERUN/WITHOUT_SHBOOST/` (SH26, other branch)
- C = `SH2025/reana/final/results/shboost_splits/`
- D = `SH2025/reana/final/results/splits/`
- Gaia = `SH2025/gaiadr3/GaiaSource.float32.parq` (9 cols: ruwe, RV±err,
  varflag, GSPPhot teff/logg/mh/distance/ag)
- SH21 = `SH2025/gaiadr3/STAGE3_FINAL_SH_2021/sh_edr3_2021_v1.2.parq/` (24 cols)
- BJ21 = `SH2025/gaiadr3/BailerJones2021/gedr3dist_512_split.dump.parq/`
- W25 = `SH2025/gaiadr3/weiler25_distances_small.parq`

Join chain: `A⋈C` → `SHBOOST=True`, `MISSING=C.__matched_C.isnull()`;
`B⋈D` → `SHBOOST=False`, `MISSING=D.__matched_D.isnull()`; `base=concat`;
then LEFT `⋈Gaia ⋈SH21(→_sh21) ⋈BJ21(→_bj21) ⋈W25(→_w25)`; `to_parquet`.
All joins are LEFT from base, but LEFT does not guarantee one output row per source: repeated right-hand keys can fan out records. Reconcile parent rows, unique int64 IDs, multiplicities and solution-conflicting duplicates separately; retain the exact duplicate policy in every statistic.

**Key technique — CO-ALIGNED JOIN** (reuse for any 400M-row ID join,
e.g. the PM join):
1. `dd.read_parquet(path, engine="pyarrow", index=False)` — do NOT pass
   `columns=` at load (pyarrow `__index_level_0__` bug); select columns
   AFTER load; ensure the id col present; rename id → `source_id`.
2. EVERY input: `ddf.set_index("source_id", npartitions=1024, shuffle="disk")`
   → all tables partition-aligned on the key, so joins need NO hash-shuffle
   at join time (disk shuffle happens once per input).
3. Cluster used: nnewl3, 64 procs / 128 threads / 1.94 TiB.
4. `to_parquet` warns "Sending large graph 12 MiB" — harmless.
5. NOTE: the notebook's red papermill "Exception at In [6]" banner is
   STALE (older failed run); the saved notebook completed successfully.

Related notebooks (lineage, not yet read): `sh2026_join.ipynb` →
`_corrected` / `_out` / `_out.optimized` / `_out.safer` → `_executed` (final).
`sh2026_raw.ipynb` = earlier naive `read_parquet(...).persist()` attempt
(no pruning, no filter) — superseded by the architecture above.
