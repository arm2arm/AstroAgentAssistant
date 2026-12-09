# AVFIX 940 rerun — OMP=1 walltime blocker (2026-09-03)

Status as of 19:10 CEST: **RESOLVED — user approved, fix applied, v3 run
live.** v1 jobs 531383–531387 + retry 531499 cancelled; v3 waves
**533452–533456** (`av940c_w<N>`) running, 32 workers verified, resuming from
~1.1 M checkpointed rows. Measured new per-star rate **2.5–3.6 s/star**
(vs 22.9). First tarballs expected ~2 h; all 940 done ~11:00–14:00 CEST
2026-09-04. Completion signal unchanged: fresh S3 tarball dated 2026-09-04
(`mc ls --recursive mci/starhorsereana/arman/results/WITHOUT_SHBOOST/`).

**UPDATE 2026-09-04:** v3 waves cancelled 18:51→19:25 CEST 09-03 before any
tarball landed — 0/940 fresh S3 objects. Evening A/B benchmarks all hit the
4 h wall limit on ngpu nodes; the fast-runner variants that did finish wrote
`rows=0`. See "Completion audit protocol" and "A/B runner benchmarks" at the
end of this file, and the recovery anchor at git tag 6947a41 in the overlay
repo.

## Fix applied (what actually landed in run_job.sh)
1. Thread block replaced with:
   `export SH_NUM_THREADS=${SH_NUM_THREADS:-32}` / `export OMP_NUM_THREADS=${OMP_NUM_THREADS:-32}`
   (old `OMP_NUM_THREADS=1` line deleted; backups `run_job.sh.bak_20260903_threadfix`,
   `mymc.sh.bak_20260903`).
2. `RESTART=true` **hardcoded** (was `RESTART=false` + `--restart` arg parsing).
3. `mymc.sh`: `mc alias set` guarded behind `mc alias list` (shared-config
   write-race fix from earlier in the day).

## Resubmission traps hit THIS afternoon (all real, all silent)
- **`--restart` positional arg = the MODE.** run_job.sh does
  `mode="${2:-}"`; passing `--restart` as $2 sets mode=`--restart` →
  `pathmode=WITH_SHBOOST` (any non-empty $2). ~90 v2 tasks started running
  the WRONG pipeline before I noticed and cancelled them (0 S3 damage — they
  died at the input download; audit: no WITH_SHBOOST objects dated 2026-09-03,
  no stray `params/gaiaedr3--restart*` left). LESSON: never pass flags
  positionally to run_job.sh; force behavior INSIDE the script, and after any
  resubmit, `head` the first task log and verify `pathmode=WITHOUT_SHBOOST`
  + `Restart mode detected` before trusting the wave.
- **`$(( ... ))` inside a single-quoted --wrap string is evaluated by the
  SUBMITTING shell** (the outer bash of the submit script), not at job time —
  with unexpanded variables it produced `sed: -e expression #1, char 2:
  unknown command: '('. Working pattern: precompute `IDS=$(awk -v s=$s -v n=$n
  'NR>=s && NR<s+n {printf "%s ", $1}' av940_ids.txt)` in the submit script,
  inline the literal list into `IDS=(...)` in the wrap, and index with
  `${IDS[$SLURM_ARRAY_TASK_ID]}` — NO arithmetic in the wrap. (Per-wave
  sub-scripts /tmp/av940b_wave.sh on Newton implement this; wave sizes
  200/200/200/200/140, afterany chain, --cpus-per-task=48, wrapper
  OMP/SH_NUM_THREADS=32, 12 h.)
- **/tmp is NOT shared between login and compute nodes.**
  `sbatch --wrap="bash /tmp/smoke1.sh"` failed with 127 (file exists on
  login, not on the wrap node). Smoke-test bodies must be inline in --wrap,
  or staged on /lustre.
- **Dependency chain can be silently unattached:** `scontrol update jobid=X
  dependency=afterany:Y` printed only via a filtered grep → waves 2–5 started
  concurrently with wave 1 (~90 wasted minutes). ALWAYS `scontrol show job X
  | grep Dependency=` for EVERY chained job right after update; if a job's
  array tasks already ran, the update is rejected ("Job has already
  finished") and the chain is broken.
- Inline `python3 -c` with f-string backslashes over ssh breaks the remote
  shell (SyntaxError on `{d[2]:.0f}`) — write QA python to a /tmp file via
  heredoc, or avoid f-strings inside inline -c.
- Direct `ssh newton nnewXXX` is blocked (host-key conflict / no route from
  some nodes) — per-node diagnostics must go through a 1-task wrap sbatch that
  `ssh $SLURM_NODELIST` from inside (probe pattern), or via mtime/progress-log
  sweeps from the login node.

## Smoke-then-submit protocol that caught the mode bug
1-tile 1-task sbatch (inline --wrap, `--time=00:06:00`), then `head` the job
log for `pathmode=` + `Restart mode detected`, then submit the waves. Cost
one extra call; saved ~90 wrong-mode tasks.

## Root cause
`run_job.sh` (Newton `/lustre/arm2arm/ipython/SH2025/reana/`) exports, after the
wrapper's env:

```
export SH_NUM_THREADS=$((${OMP_NUM_THREADS:-1} * 1))   # 32 from wrapper
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1                                # ← starves the pool
```

StarHorse's work-stealing pool drops to 1 core. The compute log still prints
"Running WORK-STEALING algorithm with 32 worker processes" (workers ≠ threads —
the banner is misleading).

## Evidence (measured)
- Per-star progress lines (`logs/gaiaedr3_sh_input_healpixlevel5_hpno*.out`):
  `Progress: 160/122028 stars ... Average time per star: 22.891 sec ...` +
  `Estimated time remaining: 774:54:12` (tile 7300).
- Cluster-wide stream growth, two-sample 300 s row count over all
  `results<HP>/gaiaedr3_sh_input_healpixlevel5_hpno*.txt`: 546,021 → 550,435
  rows = **14.6 stars/s** with 105 jobs running (16:19→16:24 CEST).
- Median region tile ≈ 74.5 k stars ⇒ ~28 h at that shared rate; one 122 k-star
  tile alone ≈ 80 h at 22.9 s/star.
- Wrap partition MaxTime = 12:00:00 (hard). run_job.sh tar+uploads only AFTER
  compute completes ⇒ **0/940 tiles can finish** at this pace.
- Dec-2025 baseline (32 threads, same tiles): results7168 .txt mtime
  2025-12-18 10:29 with backup dirs Dec 10–12 ⇒ ≈ 4.3 h/tile — comfortably
  inside 12 h. This is the confidence anchor for the fix.
- Secondary: transient `MemoryError: Unable to allocate 61.0–183.0 MiB` in 8
  GC tiles (7181:15, 7193:3, 7213:1, 7230:8, 7232:1, 7234:31,
  7300:30,
  7310:1; 90 lines total) — 32-worker burst contention; harmless under restart
  semantics (the erroring star simply isn't counted as completed).

## Stall diagnosis: what looked like stalls (and wasn't)
- The .txt streams **flush in bursts (~10 min cadence)** — mtime sweeps
  misclassify. At 14:58: "134 fresh streams, only 46 writing in the last 5
  min" — the gap was burst cadence + smoke-3106 residue, NOT ~88 dead jobs.
- True liveness signals: the per-task progress log line (`grep "Progress:"
  logs/gaiaedr3_sh_input_healpixlevel5_hpno<HP>.out`) and ROW-COUNT deltas over
  a time window — not file mtime alone.
- Smoke job 3106 (09:30–11:30) left ~88 `results<HP>/` dirs with partial .txt
  + `_backup_20260903_0951*` siblings — treat any dir with a backup sibling as
  restart-mode residue, not a live run.
- `sacct MaxCPU` field requests returned empty on this cluster — don't rely on
  it for CPU-burn checks; the progress-log rate is the reliable proxy.

## Restart semantics (why the fix loses nothing)
run_starhorse.py: `find_last_completed_index()` scans existing .txt rows (star
ID → input index map), `backup_existing_results()` copies them to
`<name>_backup_<ts>/`, the run starts at last_index+1. So scancel + resubmit
with `--restart` re-runs only the last partial item per tile (~1.1 M rows
already checkpointed as of 16:30).

## Working rows/s measurement recipe (SSH-safe)
Inline `python3 -c "..."` over ssh mangled the glob/quotes (printed
`0 "16:14:00"`). Working pattern — script file + nohup + poll in a later call
(5-min measurement outlives SSH drops):

```
ssh newton 'cat > /tmp/rate.py <<"EOF"
import glob, time
BASE="/lustre/arm2arm/ipython/SH2025/reana"
def rows():
    return sum(sum(1 for _ in open(f)) for f in glob.glob(
        BASE+"/results[0-9]*/gaiaedr3_sh_input_healpixlevel5_hpno*.txt"))
a=rows(); time.sleep(300); b=rows()
print(b-a, "rows/300s")
EOF
nohup python3 /tmp/rate.py > /tmp/rate_result.txt 2>&1 &'
# later: cat /tmp/rate_result.txt
```

## Completion audit protocol (added 2026-09-04)

The audit that proved 0/940 landed despite ~3 h of running v3 waves:

1. On Newton login node (141.33.4.144), from `/lustre/arm2arm/ipython/SH2025/reana`:
   `./mc ls --json mci/starhorsereana/arman/results/WITHOUT_SHBOOST/ > /tmp/res.json`
   with a retry loop (5×, 5 s sleep) — S3 DNS is flaky (see slurm-workflow-management notes).
2. **The output is NDJSON (one JSON object per line), NOT a JSON array** —
   `json.load()` dies with "Extra data: line 2"; parse line-by-line with
   `json.loads(line)`.
3. Cross-check the 940 id list: fresh = tarball present with
   `lastModified` date ≥ today; missing = no tarball; everything else is the
   2025 ORIGINAL. The folder holds all 12,288 tile tarballs from the original
   run, so "940/940 pre-existing present" is the BASELINE state, not progress.
   (One-off: results3106 dated 09-03 02:40 = the smoke tile, pre-run.)

## A/B runner benchmarks (2026-09-03 evening, ngpu051–055, all 4 h wall)

| job | name | runner | outcome |
|---|---|---|---|
| 533597/533598 | ab_fast/ab2_v3 | run_starhorse_fast.py (Stage-1 imap) | fast head-to-head finished but **rows=0**; full 7206 run TIMEOUT at 4 h |
| 533600 | ab2_v4 | v4 cache-fixed OMP/BLAS=1 | `V4_DONE elapsed=8s rows=0` on small test (proven baseline ≈0.17 s/star) |
| 533601 | abfast2 | fast OMP/BLAS/MKL=1 | cancelled by user after 16 min |
| 533602 | abv4b | v4 (PROVEN) cache-fixed | TIMEOUT 4 h, no output |
| 533603 | abpreopt | pre-rewrite proven runner OMP=1 SH=32 | TIMEOUT 4 h — log stops at the start banner |
| 533604 | abpreoptw | pre-rewrite on WRAP partition | TIMEOUT 4 h — log stops at the start banner |

Interpretation (2026-09-04): the runner REGRESSION is confirmed at the
benchmark level — even the proven 01.09.2026 version produced nothing in 4 h
on a 30,257-star tile that historically computes in well under the limit, and
the new fast variants emit zero rows. Whether the stall is node-specific
(ngpu vs wrap) is the open question — abpreoptw did run on wrap. Next step is
a single 12-h probe tile, not another 940-tile submission.