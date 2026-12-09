# AV-prior healpix rerun — infrastructure + plan (2026-09-01, planning only)

## 2026-09-02 status update (verified live)

- **Legacy rerun list is DONE — do not resubmit it.** `list_failed.csv` in the
  reana dir = 1,222 failed healpix IDs (Oct 2025; 1,160 blank-mode + 63 withshboost).
  S3 `results/WITHOUT_SHBOOST/` and `results/WITH_SHBOOST/` each contain the full
  **12,288** tarballs; set-difference of the 1,222 against S3 = **0 missing in both
  branches** (e.g. results3106.tar.gz rewritten 2025-10-20, after the list date).
  The only outstanding rerun is the AVFIX set (579 px, `avfix_hpix_gc.txt`).
- **Smoke run submitted 2026-09-02**: JOBID 530798 (`smoke_wo_3106`),
  `sbatch -p wrap --nodelist=hmemt1058 --ntasks=1 --cpus-per-task=48 --time=11:00:00
  --wrap='export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK; bash run_job.sh 3106'`
  (run from the reana dir; logs `logs/smoke_wo_3106_530798.{out,err}`). 48 CPUs,
  NOT 96 — the lua cap rejects 96, so `many.sh` as-is still cannot submit. Run
  verified: mode=WITHOUT_SHBOOST, input parq pulled from S3, no .err output.
  **Side effect (user-approved): overwrites S3 results/WITHOUT_SHBOOST/results3106.tar.gz.**
- **Verification traps hit today (count comparisons over SSH + mc):**
  - `./mc` prints `The TERM environment variable is unset!` and misbehaves
    (empty output) without `export TERM=xterm` in the remote shell.
  - `./mc` requires a fresh `./mc alias set mci <host> <key> <secret>` in each
    fresh shell — `mymc.sh` does this itself, but bare `./mc ls` does not.
  - `comm -23` on files sorted with `sort -n` FAILS ("file is not in sorted
    order") — comm expects lexicographic order; numeric id lists give a false
    "all missing" count. **Do set comparisons in Python**
    (`set(map(int, open(f)))`) — that is what produced the correct 0-missing.
  - `squeue -f` is invalid on this Slurm 23.11 — use `--format` (already in the
    slurm skill's quirks table).

## 2026-09-03 status update (smoke verified + S3 quarantine done)

- **Buggy results quarantined** (user decision: rename folder + put new runs back
  at the original path): `results/WITHOUT_SHBOOST/` → `results_buggy_202510/WITHOUT_SHBOOST/`,
  full 12,288/12,288 mirror, spot-ETag verified (results3106 old = e2f79a8 preserved).
  `results/WITH_SHBOOST/` untouched (not AV-bug-affected).
  **How the move actually ran:** `./mc mv --recursive SRC DST` **nests a duplicate
  subfolder** when DST's parent prefix already exists (landed in
  `.../results_buggy_202510/WITHOUT_SHBOOST/WITHOUT_SHBOOST/`) — killed it and
  redid with **`./mc mirror SRC DST`** (idempotent, resumes after the single 504
  gateway timeout mid-run; add a retry loop, no `--remove` so SRC stays intact
  until fully copied). NEVER launch a clobbering rerun while a backup mirror is
  still in flight — the smoke job's new results3106.tar.gz uploaded to the SRC
  path mid-mirror; the mirror's copy of that one tile is the OLD buggy one
  (it copied before the overwrite landed), which is why the backup is still
  correct — but do not rely on that ordering.
- **Smoke 3106 COMPLETED (JOBID 530805, 4:40:11, exit 0), 14,259/14,881 converged.**
  32 effective threads (48 requested for the lua cap; `export OMP_NUM_THREADS=32;
  export SH_NUM_THREADS=32` inside `--wrap`) — the 48-thread run (530798) was
  user-killed at 33 min for RAM. Throughput ~**1.23 stars/s per tile at 32 workers**
  → 1,159 WITHOUT tiles ≈ 2,200 core-h.
- **⚠️ SMOKE VALIDATED THE PIPELINE, NOT THE FIX.** NEW vs OLD medians identical to
  3 dp (dist50 2.633/2.632 pc, AV50 0.369/0.369, Teff 5391/5390 K) because the
  S3 INPUT `IN_SH_2021_RERUN/WITHOUT_SHBOOST/hpno3106.parq` is still the
  **2025-09-12 original** (Date + ETag 963f807...; AV_3Dmap==0 in only 0.2% of
  rows — this tile is NOT in the dustmap-footprint bug region). A rerun reads
  whatever input is at the path; unchanged input ⇒ unchanged output. **Before
  claiming the AVFIX rerun "works", verify the fixed inputs were actually
  uploaded** (`./mc stat` Date/ETag per affected parq + confirm AV_3Dmap==0
  fraction dropped). The plan's step-2 (regenerate + upload to a NEW prefix
  `IN_SH_2021_RERUN_AVFIX/`) is the safe path; the user's chosen alternative
  (overwrite inputs in place) is only safe after the quarantine above proves the
  old results are preserved.
- **StarHorse result CSV parse gotcha:** each result `.txt` header row starts with
  `#ID glon glat ...` (leading `#`). `pd.read_csv(..., comment="#")` drops that
  header row (it's treated as a comment), so `comment="#"` alone yields a
  frame with NO column names → `rename(columns={"ID":...})` KeyError. Correct:
  `pd.read_csv(path, sep=r"\s+", comment="#", names=["source_id","glon","glat",
  "age05",...])` with the full 31-col name list explicit. (`.h5` = one group per
  source_id; `.txt` = the human-readable rows — both are the per-star results.)
- **Rerun launch state:** lists split in the reana dir — `rerun_wo_ids.txt`
  (1,159) / `rerun_with_ids.txt` (63). 32-thread launchers written:
  `many48_wo.sh <ids>` (WITHOUT) / `many48_with.sh <ids>` (WITH) — both request
  48 CPUs (lua cap) with `OMP/SH_NUM_THREADS=32` inside, `--array=0-N%CONC`.
  **BLOCKED on fixed inputs arriving on S3** (see warning above).

Companion to `sh26-run-code-review-av-prior-bug-20260828.md`. User asked to
PLAN (not run) a rerun of affected healpixes on Newton's **wrap** partition.
All facts below verified live 2026-09-01; plan NOT yet approved/executed.

## StarHorse per-healpix run infrastructure (verified)

Base dir: `/lustre/arm2arm/ipython/SH2025/reana/` (on Newton, 141.33.4.144).

- **Runner**: `bash run_job.sh <hpno> [withshboost]` — one healpix per job.
  mode arg `withshboost` → branch WITH_SHBOOST (model cache
  `model_72abc65...pickle`); no arg → WITHOUT_SHBOOST (`model_90b3b97...`).
  Per job: fetches 2 cache pickles + input parq from MinIO into `params/`,
  renders `params/`+`configs/` from `templates/{param,config}[_withshboost]_template.ini`
  (sed `{ID}` substitution, ID = `gaiaedr3[withshboost_]sh_input_healpixlevel5_hpno<HP>`),
  runs `starhorse/run_starhorse.py`, tars `results<HP>/` and uploads to MinIO,
  then deletes local results dir. `starhorse/` repo = branch `weiler25`
  (gitlab.aip.de/stahorse/starhorse, head d73610a, dirty worktree).
  Both param templates ship **`restart = true`** already.
  `--restart` flag just re-sets it. **TRAP: the local early-exit guard is BROKEN by a path mismatch** (2026-09-02
 code read): it tests `[ -f "results/results${HP}.tar.gz" ]` (under `results/`
 subdir) but the tarball is written to `$BASE_DIR/results${HP}.tar.gz` — wrong
 path, so the early-exit never fires; a rerun re-does work the S3 check can
 only PRINT (its `exit 1` is commented out, "informational"). The separate
 `results<HP>/` non-empty check DOES work (and needs `restart = true` to
 pass) — a rerun script must still remove/point the stale-dir check elsewhere.
  Env in runner: `SH_NUM_THREADS = SLURM_CPUS_PER_TASK` (StarHorse's own
  parallelism) while `OMP/MKL/OPENBLAS_NUM_THREADS` are pinned to 1 (last
  export wins). `many.sh` (the reana-dir array launcher, hardcoded
  `bash run_job.sh "$ID" withshboost`) submits `--cpus-per-task=96` —
  **rejected by the 48-CPU Lua cap**, so it cannot submit until edited to 48
  (or a mode arg is added for the WITHOUT branch).
- **Inputs (MinIO)**: `s3:starhorsereana/arman/IN_SH_2021_RERUN/{WITH,WITHOUT}_SHBOOST/<ID>.parq`
  (51 cols incl. AV_3Dmap, AV_3Dmap_error, AV_merged, AV_merged_error,
  xgbdist_*_mean/std; WITH_SHBOOST sentinels: xgbdist_av_mean = −0.1 no-match).
  Local mirror of WITH_SHBOOST inputs: `/lustre/arm2arm/ipython/SH2025/IN_SH_2021_RERUN_with_SHBoost/`
  (12,289 parq, 58 GB). Old FITS inputs: `IN_SH_2021_RERUN/` (12,290 .fits, 154 GB).
- **Results (MinIO)**: `s3:starhorsereana/arman/results/{WITH,WITHOUT}_SHBOOST/results<HP>.tar.gz`
  (HEAD-verified live: results7207 present in BOTH branches).
  **Already joined locally** — `final/results/splits/*.parq` (12,288 files, 23 GB,
  keys 0..12287) and `final/results/shboost_splits/*.parq` (12,287, 33 GB) exist on
  /lustre → the papermill join does NOT need MinIO; a rerun only needs the
  affected parqs written into a NEW results dir (join notebook paths C/D).
- **MinIO**: endpoint `https://s3.data.aip.de:9000`, bucket `starhorsereana`,
  user `sh-reana` / key in `run_job.sh` (MC_SECRET_KEY; also in `mymc.sh`).
  sh25 conda env has **boto3** — use it for listing/head (worked live).
  **TRAP: `/usr/bin/mc` on Newton is Midnight Commander 4.8.19, NOT the
  minio client.** The real minio client is the local `./mc` binary inside the
  reana dir (30 MB ELF, Sep 2025). A bare `mc stat s3:bucket/...` with the
  Midnight Commander binary treats `s3:starhorsereana/...` as a RELATIVE PATH
  under cwd ("Unable to list folder ... reana/s3:starhorsereana...") — silent
  nonsense. Use `./mc` from inside reana, or boto3.
- **History**: `/lustre/arm2arm/ipython/SH2025/joblog.txt` (tab-sep:
  Seq Host Starttime JobRuntime Send Receive Exitval Signal Command) —
  3,928 runs, 4 failures; **runtime p50 ≈ 18 min, p90 ≈ 36 min, p99 ≈ 79 min,
  max ≈ 4.2 days (outlier)**. Use p99≈1 h for per-pixel time budgeting;
  submit with `--time=4:00:00`+ as the original run_many.sh did (it used 4 h,
  p99 fits with 6× margin; wrap MaxTime is 12 h).
- **Prior wrap submission pattern** (run_many.sh):
  `sbatch -p wrap --nice=10000 --ntasks=1 --cpus-per-task=48 --time=4:00:00
  --array=0-N --output=logs/job_%A_%a.out --wrap='... bash run_job.sh <hpno>'`.
  `submit_jobs.sh <file.txt>` exists for multi-partition round-robin
  (tiny/normal/gpu — does NOT use wrap).
- **wrap partition (live 2026-09-01)**: nodes hmemt[1057-1065]+ngpu[050-051,053-055]
  +nnew[001-048,086-113]+nnewl3 (91 nodes, 5,712 cpus); QoS `wrap_low_prio`
  (MaxWall 12 h, MaxJobsPU 1000); MaxTime 12:00:00; **job_submit.lua hard-cap:
  exactly 48 CPUs per job** (24 or 96 rejected); at check time ~13 idle 48c
  nodes + hmemt1057/1058 partly free → ~60–120 concurrent 48c jobs plausible.
  `squeue -u arm2arm` was empty. 2026-09-02 correction: ALL sampled wrap nodes
  are **96-core** (nnew001-007/032/033/088/103/109, hmemt1057+) → a 48-CPU job
  gets **2 slots per node**; same day 11 fully-idle nodes (hmemt1058/1059,
  nnew001-007, 032, 033), 10 DOWN (hmemt1060-1065, ngpu051/053-055),
  66 allocated.
- **hpix.list** (reana dir): 12,288 lines, full sky lvl5 ids (one per line) —
  but it's a legacy ordering list, not a filter. Legacy list files
  (torun.txt, tofill.txt, wrapall.txt, to_fast24_999.txt, ...) = historical
  per-wave pixel lists; `selected.sh` shows an array-submit pattern that
  sorts by star count from counts.csv.

## Affected-pixel sets (nside=32 NESTED, computed 2026-09-01)

| criterion | pixels |
|---|---|
| full sky | 12,288 |
| \|b\|<20° | 4,212 (34.3%) |
| \|b\|<15° | 3,174 (25.8%) |
| \|b\|<10° | 2,144 (17.4%) |
| \|b\|<15° ∧ l∈[330,360)∪[0,30) (GC quadrants — measured-bug region) | 530 (4.3%) |

GC-neighbor ids (nested, from galactic (l,b) via ICRS): GC=7207, (0,+5)=7300,
(0,−5)=7181, (0,+20)=7681, hpno0 = anticenter l≈175°. Recipe:
`hp.pix2ang(32, arange(12288), nest=True, lonlat=True)` → SkyCoord icrs →
galactic → mask. (Healpy available in sh25 env.)

## The 6-step plan (agreed framing; NOT executed)

1. **Pixel list + empirical audit**: generate candidate list from (l,b)
   criterion, then per-pixel scan input parqs for `AV_3Dmap==0` fraction among
   SHBOOST=False stars → confirmed list.
2. **Rebuild affected inputs**: fix AV_3Dmap 0→NaN + Drimmel/SFD fallback +
   merge guard in the input builder; regenerate only affected parqs; upload to
   a NEW MinIO prefix (`IN_SH_2021_RERUN_AVFIX/...`) — old inputs untouched.
3. **Rerun script**: copy of run_job.sh reading AVFIX inputs, results →
   `AVFIX_{branch}/results<HP>.tar.gz`, local results dir
   `final/results/AVFIX_{splits,shboost_splits}/`; remove local-tar early-exit.
4. **Smoke**: 2 pixels (7207 + 7681 control), both branches; verify AV50 sane
   for SHBOOST=False before full submit.
5. **Submit to wrap**: per-branch arrays, `--cpus-per-task=48 --time=8:00:00
   --array=...` (chunked ~90–110 pixels per array); expected ~5–6 h for 530-set
   at ~120 concurrent; 2,060 pixel-runs ≈ 110k CPU-min.
6. **Re-join + validate**: papermill join pointed at AVFIX result dirs, NEW
   vintage dir (v220826/v250826/v280826 untouched); validate inner-window
   SHBOOST=False AV50 p50 ≈ 1+ mag (was 0.11), 97%-<0.5 fraction collapses,
   per-pixel row counts vs old results.

Decision points left with user: scope (530 GC quadrants vs 3,174 full |b|<15
band) and whether to also apply the two secondary code fixes (pre_extinction
coords_max; priors.py flat-age Athick/Ahalo/Abulge copy-paste) in the same
pass — including them changes results beyond the AV prior (clean A/B vs one-shot).
Interim masking option: `AVPRIOR_BAD = SHBOOST==False & AV_3Dmap==0 & |b|<15`
(already implemented as a P126 diagnostic).
