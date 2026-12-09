# StarHorse Work-Stealing Runner: 25× Bottleneck Diagnosis + Fix Plan (2026-09-03)

## Context

The AVFIX 940-tile rerun (Zucker+24 region, 69.9M stars) runs `run_job.sh` → `starhorse/run_starhorse.py`. The Jan-2026 rewrite of that file introduced a work-stealing runner that is **~25× slower** than the proven Dec-2025 `Pool.imap_unordered` batched runner.

**Measured rates:**
- Serial (`OMP_NUM_THREADS=1`): ~22.9 s/star (774 h ETA for big tiles)
- 32 threads + work-stealing: ~2.5–3.6 s/star (still 25× too slow)
- GPU batch (various configs): ~0.16–0.4 rows/s (threading not the fix)
- Proven Dec-2025 (`Pool.imap_unordered`, chunksize≈49, 32 threads): ~0.1 s/star, ~4.3 h/tile

**GPU is NOT a StarHorse accelerator.** StarHorse is CPU-bound (MCMC/GMM per star). GPU nodes just provide less-contended 48-core boxes. Do NOT submit 10 jobs × 48 CPUs on 5 GPU nodes = oversubscribed (96 CPUs per 48-core node).

## Root-Cause Diagnosis (dsh DeepSeek Harness analysis, 2026-09-03)

The file `starhorse/run_starhorse.py` (7,165 lines) has the work-stealing logic at lines 351–433 + `worker_process` at 293–319. Despite the name, it is NOT work-stealing (no per-worker deques). It is a **single global FIFO** with these pathologies:

### Ranked bottlenecks

1. **R1 (DOMINANT) — Parent is a 1-core serial chokepoint.** Per star the parent must unpickle the result (L392) AND write all outputs (L400-402) AND print (L405) — while its own feeder thread spends the whole run pickling all N tasks. All GIL-shared in one process. Workers out-produce in seconds → the 64 KB result pipe fills → ALL N workers back-pressure-block on `put` → the whole farm runs at the parent's ~0.2–0.4 rows/s. This is why 16 vs 32 workers barely matters.

2. **R2 — Every record pickled 4× per star.** Parent→task (L365-367), worker→unpickle, worker→result (L313 sends `data_line` BACK), parent→unpickle. The full photometry dict (~12 filters × 1000-element mag/error arrays + coords + parallax + RV) is sent back though the parent only needs `str(data_line['ID'])` (L393). On the 590k-star tile: ~0.3–1 TB of pickle traffic, half of it on the parent.

3. **R3 (diagnostic pending) — Posterior may embed the GB-scale `model`/`PhotoDict` tables by value.** If true, every result message carries them = seconds/star on the parent. Stage 0 diagnostic measures this.

4. **R4 — chunksize-1 round-trips:** 2 blocking condition-variable waits + 2 pipe writes per star; 32 feeder threads convoy on one pipe lock.

5. **R5 — Unbounded queues → O(N) memory backlog** (workers push ~K/s, parent drains ~0.3/s) → big tiles fall into swap, an emergent superlinear collapse.

6. **R6** — O(N) restart scan (L51), no worker liveness check (a dead worker hangs L390 forever).

### Scaling classification

- **Survives infinite cores** (purely serial on parent): per-star unpickle + save + task-feeder → NO amount of CPU removes this ceiling
- **Superlinear (emergent):** swap/backlog (R5), pipe-lock convoy (R4), restart-scan × #restarts (R6)
- **Threshold bites:** swap cliff is why it's merely slow on 15k tiles and crippled on 590k tiles; more workers make it WORSE

## Fix Plan (staged, git-traceable)

### User mandate (verbatim): "always git commits to trace and if necessary recover version, add now current version tag before speed optimize"

### Stage -1: Git overlay (COMPLETED 2026-09-03)

The reana dir is NOT a git repo (100k+ logs/results). Created an **overlay git repo** at `reana/.git-overlay` via `git init --separate-git-dir=.git-overlay` (in-place, tracks only the ~10 scripts we modify). Tag **`pre-optimization-workstealing`** = full pre-speedup state. Recoverability verified: `git show tag:file | diff` = MATCH.

Pitfalls hit:
- `sparse-checkout` does NOT work with `--separate-git-dir` (`.git/info/sparse-checkout: Not a directory`)
- `git add starhorse` (a subdirectory) creates a GITLINK (mode 160000) not the files inside — must `git rm --cached starhorse` then `git add` individual files
- A stale `starhorse/.git` file (gitlink pointer) from a previous partial init poisons subsequent inits — `rm -f` it first

### Stage 0: Diagnostic (IN PROGRESS at time of writing)

Measure on a GPU node: (a) per-star fit time, (b) `pickle.dumps(post)` size (R3 check), (c) `saveresults.save` + `saveGMM_h5` time. Output: 3 numbers confirming which parent costs dominate.

### Stage 1: Implement `run_starhorse_fast.py` (IN PROGRESS)

- Copy lines 1–350 VERBATIM (param loading, restart, data read — all verified working)
- Replace lines 351+ with `Pool.imap_unordered(chunksize=16)`
- Worker returns `(index, post, error)` — **posterior ONLY** (no `data_line` round-trip)
- Per-worker saves (chunked), progress every 100 stars
- dsh produces the file + diff; I review before cluster deployment

### Stage 2: dsh self-review (read-only)

dsh re-reads the new file: verify all variables defined before L350, save signatures identical, restart path honored, no shared-global mutation in workers.

### Stage 3: A/B tile test (on cluster)

Tile **7206** (15.5k stars, ~15–20 min at fast rate) on 1 GPU node, 48 CPU / OMP=32 / SH=32.
**Gate:** rows/s ≥ 5 (≥10× the 0.4 measured) AND output parity with old file (distribution match, not exact — convergence noise).

### Stage 4: Scale test

Medium tile (7303, 66k) + big tile (7198, 590k, 1-day limit) in parallel on GPU.
**Gate:** ≥5 rows/s sustained, no swap, big-tile ETA < 12 h.

### Stage 5: Full 940

Flip `run_job.sh` to `_fast` (backup kept), resubmit 5-wave chain on `wrap` (96 concurrent, proven config). First-tarball AV50 validation. ETA at proven rate: ~2 days.

## Rollback

Original `run_starhorse.py` untouched. Git tag `pre-optimization-workstealing` = exact pre-fix state. `run_job.sh.bak_20260903_threadfix` keeps the pre-flip version. S3 results untouched (restart mode resumes either runner).

## Candidate files on the reana dir

| File | Role | Status |
|---|---|---|
| `starhorse/run_starhorse.py` | Current slow work-stealing runner (7,165 lines, rewritten 2026-01-09) | TAGGED, do not modify |
| `starhorse/run_starhorse_v3.py` | Candidate fast batched runner (Dec-2025 design) | Crashes `KeyError: 'INPUT'` — param-loader drift, NOT drop-in |
| `starhorse/run_starhorse_optgem1.py` | Older variant | Reference |
| `starhorse/run_starhorse_fast.py` | TO BE CREATED (Stage 1) | In progress |

## Why v3 is NOT drop-in

`run_starhorse_v3.py` has the right `Pool.imap_unordered` design but its `readparams` returns `{}` for the same `.param` file the current runner reads successfully. The param-loading code (lines 1–350) in the current file is the WORKING version — copy it, don't copy v3's.

## Key operational facts for the rerun

- `run_job.sh` reads inputs from **S3** (`mc cp s3://mci/IN_SH_2021_RERUN/WITHOUT_SHBOOST/<id>.parq`), NOT local disk
- `RESTART=true` is hardcoded in `run_job.sh` — do NOT pass `--restart` as positional arg ($2 is the MODE and flips to WITH_SHBOOST)
- Proven config: 1 job per 48-core node, OMP_NUM_THREADS=32, SH_NUM_THREADS=32, 12h walltime
- `mymc.sh` patched (backup `mymc.sh.bak_20260903`) to guard `mc alias set` behind `alias list` (96 concurrent alias-set race)
- Wave chain uses `afterany` (not `afterok`) so one failure doesn't stall the rest
- 940 tile IDs in `av940_ids.txt` in the reana dir
