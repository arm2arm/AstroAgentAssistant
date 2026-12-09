# AVFIX 939-tile v4 scale-out (2026-09-04)

Context: after the 7206 resume validated the patched v4 runner end-to-end (27,957/30,257, S3-verified), the remaining 939 AVFIX tiles (940-criterion set minus 7206) were resubmitted as one SLURM array. Reana dir: `/lustre/arm2arm/ipython/SH2025/reana` (nnewl4 login, 141.33.4.144).

## Cluster facts (verified 2026-09-04, re-check per run)

- **No `himem` partition.** `sinfo -h -o "%P"` partitions: a100, ansys, debug*, fast24 (2d), gpu (1d), huge (12h), many (1d), normal, rtx800, sp48 (2d), taurus*, test24*, tiny (1d), **wrap (12h max)**. High-mem nodes `hmemt1057-1065` (96 CPU, 770 GB) are members of `wrap` (and tiny); several were `down*` on 2026-09-04 (1060-1065) — the submit lists only hmemt1057-59.
- `ngpu050-055` (48 CPU, 380 GB, A100) are members of BOTH `gpu` and `wrap` partitions.
- "Run on gpu and himem queues using wrap" (user) ⇒ `--partition=wrap --nodelist=ngpu050,ngpu051,ngpu052,ngpu053,ngpu054,ngpu055,hmemt1057,hmemt1058,hmemt1059`.
- **Account = `erebos`** (sacct history: all arm2arm jobs run under erebos). `--account=wrap` fails: `Invalid account or account/partition combination` — omit the flag entirely (default is erebos).
- wrap partition MaxTime = **12:00:00** (hard). gpu = 1-00:00:00, fast24/sp48 = 2-00:00:00 — available headroom for a big-tile second pass if desired.
- wrap pool ≈ 53 up nodes / ~56 concurrent 48-CPU tasks.

## Pre-submit verification (do all four, in order)

1. **Input bug signature** on sampled LARGE tiles (the bug lives in the big GC tiles, not the small ones): `pq.read_table(f, columns=["AV_3Dmap","AV_merged"])`; `AV_3Dmap==0` fraction ≤0.4% = fixed; ~100% = buggy. On 2026-09-04: tiles 7216/7195/7198/7217/5188/8000 all ≤0.4% ⇒ fixed. Also `mc stat` the S3 input Date (should be the upload day, 2026-09-03) and, if paranoid, `md5sum` local vs `mc cp` S3 (single-part ETag == MD5).
2. **Local input availability:** `comm -12 <(sort av940_v4_ids.txt) <(ls params/*hpno*.parq | sed …)` — on 2026-09-04: 716/939 present, 223 missing (wrapper pulls them from S3; mc S3 is flaky from nnewl3 but fine from nnewl4). The wrapper also regenerates the `.parq.config` from `templates/config_template.ini` if absent — v4's `opendata.anydata()` HANGS (EOFError non-interactive) without it.
3. **Partial checkpoints:** `ls -d results<HP>/` for tiles with existing `.h5`/`.txt` (104 of 939 on 2026-09-04) — v4's ID-based resume continues them; nothing to pre-merge unless progress is split across TWO dirs (the 7206 case).
4. **Size tiers** (sets expectations for pass count):

| bucket | tiles | worst-case wall @1.25 stars/s |
|---|---|---|
| <20k | 65 | 1-4 h |
| 20-50k | 290 | 4-11 h |
| 50-100k | 177 | 11-22 h |
| 100-200k | 140 | 22-44 h |
| 200-400k | 34 | 44-89 h |
| >400k | 10 | 93-154 h (max 7216 = 693,109 stars ≈ 154 h) |

343 tiles exceed the 12h wrap limit ⇒ timed out pass-1, resumable pass-2, etc.

## Submission (job 533645)

```bash
# reana dir, nnewl4
sbatch --partition=wrap \
  --nodelist=ngpu050,ngpu051,ngpu052,ngpu053,ngpu054,ngpu055,hmemt1057,hmemt1058,hmemt1059 \
  --ntasks=1 --cpus-per-task=48 --time=12:00:00 \
  --array=0-938 --job-name=avfixv4 \
  --output=logs/avfixv4_%A_%a.out --error=logs/avfixv4_%A_%a.err \
  --wrap="bash /lustre/arm2arm/ipython/SH2025/reana/avfix_v4_tile.sh"
```

(`sbatch: warning: can't run 1 processes on 9 nodes, setting nnodes to 1` is harmless.)
Per-task SLURM job IDs are sequential (533646, 533647, …); the array head is 533645.

### avfix_v4_tile.sh (canonical per-tile wrapper, in reana dir)

Key steps (full file on lustre):
- `HP=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" av940_v4_ids.txt)` — id list = `av940_ids.txt` minus the completed 7206.
- `set -euo pipefail`; MC_* creds inline (same as run_job.sh).
- Pull `params/${ID}.parq` from S3 `IN_SH_2021_RERUN/WITHOUT_SHBOOST/` only if missing; generate `params/${ID}.parq.config` from template only if missing.
- Param from `templates/param_template.ini`: `sed s|{ID}|$ID|`, then `s|../results/|$RD/|`, then force `n_cpus = 32`.
- Env: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 SH_NUM_THREADS=32` (wrap lua caps at 48 requested CPUs → 32 worker procs).
- `python run_starhorse_v4.py params/${ID}.parq.param` (cwd = starhorse/) → `results${HP}/…{.txt,.h5}`.
- On rc==0: `tar -czf results${HP}.tar.gz results${HP}` → `mymc.sh results${HP}.tar.gz s3:starhorsereana/arman/results/WITHOUT_SHBOOST/` → `rm -rf results${HP} results${HP}.tar.gz`. On rc!=0: **exit non-zero, keep the partial dir** (resumable).

## Monitoring pattern (cron, hourly)

`sacct -P -j <arrayid> --format=State --noheader | sort | uniq -c` for task states; `squeue -j <id> -h | wc -l` for running; completion signal = **fresh S3 tarball dated today** in `results/WITHOUT_SHBOOST/` (NOT sacct COMPLETED alone). FAILED tasks: `sacct -j <id> --format=JobID,State,ExitCode | grep FAILED`, then read `logs/avfixv4_<A>_<a>.out/.err` (common causes: S3 pull timeout from a flaky node, mc config race — see newton-s3-minio-ops). Cron: report only, no auto-resubmit, deliver to origin chat.

## Pass-2 procedure (when pass 1 clears)

1. `sacct -j 533645` → collect TIMEOUT + FAILED task IDs → map to HP via `sed -n "$((a+1))p" avfixv4_ids.txt`.
2. Sanity: `ls -d results<HP>/` for each — timed-out tiles should have partial `.h5`/`.txt` (v4 appends, so nothing lost). Confirm the partial count < tile total (row count vs `pq.ParquetFile(…).metadata.num_rows`; converged fraction typically ~80-92% on GC tiles, lower where the non-converging GC prefix dominates).
3. Write `avfixv4_pass2_ids.txt`, new array with `--array=0-<N-1>`; same wrapper (it re-reads its own id list — point the wrapper at the new list or copy the script with the new list name).
4. Repeat until the incomplete set is empty or shrinks only by genuinely non-converging stars (compare done-counts across passes: a tile whose count stops growing is converged-complete at its achievable fraction — stop re-running it and mark it done, same treatment as 7206's 92.4% final).

## Pitfalls hit this session

- `--account=wrap` ⇒ submission rejected (see cluster facts above).
- Heredoc Python through SSH with f-strings + escaped quotes ⇒ SyntaxError (line continuation). Write the Python to `/tmp/xxx.py` via `write_file` locally, `scp` to nnewl4, run with the sh25 conda python. (Recurring, third time.)
- Shell one-liners that embed Python reading shell vars (`T=$((…))` then `python3 -c "…$T…"`) ⇒ NameError when the var is a short name python re-parses — pass values via `python3 - "$A" "$B" …` argv, not interpolation.
- **Zero rows at startup ≠ stall** (v4 index-order + non-converging GC prefix). 15-20 min of 100% CPU with 0 rows is expected on GC tiles. Confirm via node load avg + random-sample convergence bench before touching anything.
- **mc upload "Insufficient permissions" is unreliable**: the copy can have landed anyway. Always verify with `mc stat` (Date/Size/ETag) + MD5 round-trip (mc cp back, md5sum). The "DIFF" false-alarm: when comparing local md5 vs mc ETag in one nested-quoting shell line, the conditional silently doesn't run — print both hashes and eyeball them.
- squeue shows fewer running tasks than sacct RUNNING count (array head vs tasks); use `sacct -P` for authoritative per-task states.
- Do NOT submit the same array twice for overlapping tiles: two v4 writers on one `results<HP>/` dir = interleaved appends (corrupt h5). The post-upload cleanup makes double-submission safe-ish but never rely on it.
- **`mc ls --json` field casing (hit 2026-09-04):** the date field is lowercase `lastModified` (keys: `key`, `etag`, `size`, `lastModified`) — code that reads `LastModified` (MinIO-API style) silently counts 0 fresh uploads forever, breaking a monitor's completion trigger AND the auto-resubmit loop's "all done" detection. Parse both: `o.get("lastModified") or o.get("LastModified") or ""`. Smoke-test the parser against one real `mc ls --json` line before trusting a count.
- **Fleet throughput ≠ per-tile rate (measured 2026-09-04):** ~118 concurrent 48-core tasks → ~61 stars/s SAVED fleet-wide (~220k/h) but only ~0.52 stars/s per task, vs the 1.25 stars/s single-tile number. Cause: the mix shifts to dense GC tiles where a large fraction of stars don't converge (they burn full MCMC CPU but save no row), plus 1-2 min model-load per task dilutes short windows. Measure the fleet by sampling `cat results*/*.txt | wc -l` over ~2 min, NOT by extrapolating per-tile rates. Full-region ETA at this rate: ~10-13 days for 70M stars (user accepted the low-priority tradeoff).

## Wave-2 relaunch (2026-09-04, job 533699) — idle-pool + low-priority + auto-loop

Mid-run, user changed the rules: (1) use IDLE nodes, (2) LOW priority, (3) 48 cores/split, (4) 8h → then accepted 12h for weekend, (5) restart-to-finish (auto-loop). Execution order that worked:

1. **Patch v4 with an h5 corruption guard BEFORE cancelling** (scancel kills can corrupt an h5 mid-append; without the guard the next resume scan dies). Wrap the per-file h5 read in try/except so a corrupt file just falls back to the `.txt` done-list (txt col 1 = source_id for every saved star, so nothing is lost). PITFALL HIT: a regex replace that spans the existing `for hf: … with h5py.File:` block consumed the OUTER `except Exception: pass` line, leaving an orphan `try:` → `py_compile` SyntaxError. After ANY sed/regex patch to run_starhorse_v4.py: `/lustre/arm2arm/SOFTWARE/conda/sh25/bin/python -m py_compile run_starhorse_v4.py` is mandatory, and `sed -n '150,180p'` to eyeball the block boundaries. Backups: `run_starhorse_v4.py.bak_<date>`.
2. `scancel <array>` — safe with v4: per-tile checkpoints stay on lustre, every tile resumes from its done-set; the 79%-done tile just re-joins with a small remainder.
3. Resubmit: `sbatch --partition=wrap --exclude=ngpu050,ngpu051,ngpu052,ngpu053,ngpu054,ngpu055,hmemt1057,…,hmemt1065,nnewl3 --priority=1 --ntasks=1 --cpus-per-task=48 --time=12:00:00 --array=0-938 --job-name=avfixv4b …` — EXCLUDE (not nodelist) so the array also takes other wrap nodes that free up, while permanently protecting the GPU/hmemt pools and nnewl3 (user's reserved node). `--priority=1` is the floor (default 5000) — job only fills gaps; expect throughput to dip when other users submit, that's the chosen tradeoff.
4. **Auto-loop wrapper**: `sed 's|av940_v4_ids.txt|av940_v4b_ids.txt|' avfix_v4_tile.sh > avfix_v4_tile_loop.sh` (reads the remaining-tiles list instead of the full list). Monitor cron (hourly) computes, when the current wave has 0 running AND 0 pending: remaining = av940_v4_ids.txt minus tiles whose `results<N>.tar.gz` on S3 is dated today → write to `av940_v4b_ids.txt` → resubmit the same sbatch line with the loop wrapper and `--array=0-<N-1>`. Repeat until remaining is empty. This is what makes "restart to finish" hands-free over a weekend.
5. Result: wave 2 started at 210 RUNNING tasks (vs 24 in wave 1) on the 1,344 idle wrap cores (~28 concurrent 48-core tasks). Low priority means waves may idle between allocations — normal, don't diagnose it as a fault.

## Wave 3/4 (same day) — multi-wave split + dynamic node pickup

When the user asked why excluded-pool nodes (ngpu053-055) were sitting idle, the fix pattern that worked:

1. **Split into a second concurrent wave with a DISJOINT id list** — no cancel needed for the running wave. Carve the next-biggest NOT-STARTED tiles (no `results<HP>/` dir yet, and not already assigned to another wave) into `av940_gpu_ids.txt` (5 biggest: 10537/10540/10418/10622/10407, 212k-238k stars), then resubmit the main array shrunken to 934. Wrapper clones: `sed 's|av940_v4_ids.txt|av940_gpu_ids.txt|' avfix_v4_tile.sh > avfix_v4_tile_gpu.sh`. Final: main 533831 (934, nnew pool), GPU 533830 (5, `--partition=gpu --nodelist=ngpu051-055`).
2. **Rationale for giving the biggest tiles the dedicated nodes:** the 200k-693k-star tiles crawl at low priority on the shared pool; dedicated 48-core slots + 12h are the single biggest throughput win available.
3. **Dynamic pickup of RECOVERED nodes (wave 4):** hmemt1060-1061 were `down*` at submit time, came back up hours later, and sat idle until manually checked. On pickup: next-4-biggest not-started tiles → `av940_hmem_ids.txt` → wrapper clone → `sbatch --partition=wrap --nodelist=hmemt1060,hmemt1061 --array=0-3 --priority=1 --time=12:00:00 …` (job 533892, 4/4 RUNNING). Standing rule: on multi-day runs, re-scan `sinfo` for down→idle transitions in excluded pools and fold them into a new small wave; re-verify any node that was `drained` (ngpu050 stayed excluded per user).
4. **Monitor must track ALL waves:** the cron's done-set = union of all wave id lists minus S3-today tarballs; status line reports running/pending per wave. Three waves reached ~177 concurrent tasks / 5,664 cores (83% of the 6,784-core cluster); the fleet self-balloons as low-priority gaps appear.
5. **User communication pattern that worked:** voice reports for the team (`text_to_speech` + `[[audio_as_voice]]` → Telegram voice bubble, ~2 min plain-English summary of status/numbers/next steps); concise numbers for the user directly ("how many stars finished?" → single count + delta since last check, 2-3 lines). Status requests answered with one table + one line, no re-derivation.

**Idle-core accounting recipe (unique-node dedup — naive sinfo double-counts):** nodes appear under MULTIPLE partitions, so `sinfo -h -o "%P %N %c %T"` sums a node once per partition. Authoritative: `sinfo -N -h -o "%N %c %T" | awk '!seen[$1]++ && $3=="idle" {c+=$2; n++} END{print n, c}'` (2026-09-04: 20 idle nodes / 1,344 idle cores: nnew003-007 @48c, nnew086-089/095-100/102-105 @72c, nnew113 @96c). Cross-check with `sinfo -s` (NODES(A/I/O/T) columns) and remember wrap node sizes are MIXED (48/72/96 c) — never assume one size per partition.

## Three-wave monitor (2026-09-04/05) — main + gpu + hmem, and the overlap trap

THREE concurrent waves, all 48-core / 12h / priority 1 on `wrap` (gpu wave on `gpu`):

| wave | array id | wrapper | id list | tiles | node pool |
|---|---|---|---|---|---|
| main avfixv4b | **533831** (array 0-933, 934 tasks) | avfix_v4_tile_loop.sh | av940_v4_ids.txt (934) | the 939-criterion set minus 7206 minus the 5 gpu tiles | nnew pool (EXCLUDE ngpu050-055 + all hmemt* + nnewl3) |
| gpu avfixv4g | **533830** (array 0-4) | avfix_v4_tile_gpu.sh | av940_gpu_ids.txt (5) | 10537,10540,10418,10622,10407 (212k-238k) | `--partition=gpu --nodelist=ngpu051-055` |
| hmem avfixv4h | **533892** (array 0-3) | avfix_v4_tile_hmem.sh | av940_hmem_ids.txt (4) | 10363,10366,10367,10536 (186k-207k) | `--partition=wrap --nodelist=hmemt1060,hmemt1061` |

Logs: main `logs/avfixv4b_%A_%a.out`, gpu `logs/avfixv4g_%A_%a.out`, hmem `logs/avfixv4h_%A_%a.out`.

### THE OVERLAP TRAP (measured 2026-09-05, cost of not checking)
The 4 **hmem tiles are NOT disjoint from main** — 10363/10366/10367/10536 are ALSO in `av940_v4_ids.txt` (main array tasks **556,559,560,707**). The "disjoint" assumption is false on the hmem side (the 5 gpu tiles ARE cleanly disjoint from main). Because the id lists are NOT mutually exclusive, a tile can be assigned to two active waves = **two v4 writers on one `results<HP>/` dir = corrupted h5** (v4 appends; interleaved appends break the done-set scan).
- Detected via per-tile `grep -cx <tile> <list>` (each of the 4 hmem tiles showed `main=1 hmem=1`). `comm -12` silently fails with "not in sorted order" on these lists — **use `grep -cx` per tile, not `comm`.**
- **Action taken 2026-09-05 01:05 UTC:** hmem 533892 was already writing all 4 tiles (RUNNING, rows growing, mtimes live) while the 4 main tasks were still PENDING → `scancel 533831_556 533831_559 533831_560 533831_707` (rc=0, tasks → CANCELLED). No work lost: the hmem wave still completes those tiles on the dedicated high-mem nodes.
- **Standing rule (monitor must enforce):** a tile is never in two active waves. When carving a NEW wave (hmem or gpu), either (a) remove those tiles from `av940_v4_ids.txt` too, or (b) `scancel` the overlapping PENDING main tasks. If the overlapping main task is already RUNNING, do NOT scancel mid-write — instead let it finish and rely on the h5 corruption guard (v4 falls back to the `.txt` done-list), then dedupe.

### Status line (report ALL three, per run)
`sacct -P -j <id> --format=State | sort | uniq -c` per wave is authoritative for RUNNING (squeue under-reports big arrays). Report `running / pending` per wave, e.g.:
- main 533831: N running / M pending (nnew)
- gpu 533830: N running / M pending (ngpu051-055)
- hmem 533892: N running / M pending (hmemt1060-1061)
`sacct` undercounts pending on big low-priority arrays, so "pending" = tasks not yet RUNNING that still have work; treat sacct RUNNING as the floor.

### Done-set (auto-resubmit basis) — union of ALL THREE lists
`done_tiles` = tiles whose `results<HP>.tar.gz` on S3 is dated **today** (case-safe: `lastModified` lowercase — see the pitfall above).
`not_done` = ( `av940_v4_ids.txt` ∪ `av940_gpu_ids.txt` ∪ `av940_hmem_ids.txt` ) − `done_tiles`.
The hmem 4 tiles count in `not_done` exactly like any other (they must show a fresh S3 tarball before they're "done"). **939 = all unique tiles done** (939 = 940 minus 7206). Do NOT count 943 or 940 — the union is 939.

### Auto-resubmit (unchanged main loop + optional hmem refill)
1. **Main wave loop (existing):** when main 533831 has 0 running AND 0 pending, recompute `not_done` (from the union), write the next pass list, resubmit the same main sbatch with `avfix_v4_tile_loop.sh`, `--array=0-<N-1>`. Repeat until `not_done` is empty.
2. **hmem refill (NEW, OPTIONAL, do not force):** when `sinfo` shows hmemt1060 AND hmemt1061 as `idle` (available) AND `not_done` still has ≥4 not-started tiles, resubmit a hmem wave: next-biggest 4 remaining not-started tiles (no existing `results<HP>/` dir) → rewrite `av940_hmem_ids.txt` (or a new list the hmem wrapper reads) → `sbatch --partition=wrap --nodelist=hmemt1060,hmemt1061 --array=0-3 --priority=1 --cpus-per-task=48 --time=12:00:00 --job-name=avfixv4h --output=logs/avfixv4h_%A_%a.out --wrap="bash …/avfix_v4_tile_hmem.sh"`. **Before doing so, apply the overlap rule** (remove those 4 from the main list / scancel their pending main tasks). If hmemt1060/1061 are `allocated` (busy), do nothing — no hmem refill this cycle.

### Verified 2026-09-05 01:05 UTC (baseline after hmem wave added)
- main 533831: 330 running / 111 in-queue (nnew); 4 overlapping pending tasks cancelled.
- gpu 533830: 5/5 running (ngpu051-055).
- hmem 533892: 4/4 running (hmemt1060-1061); tiles at ~29k rows each and climbing.
- S3 `results/WITHOUT_SHBOOST/`: 12288 objects, **0 fresh today (2026-09-05)** — weekend waves ~3-4h in, all big-tile, first completions not yet expected. No 10-tile milestone yet.
- No FAILED/TIMEOUT in any wave. hmemt1060/1061 both `allocated` (busy) ⇒ no hmem refill this cycle.
