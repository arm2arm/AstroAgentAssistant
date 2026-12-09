# AVFIX fleet live-report table — all running tiles, sorted by tile + resume

The user's standing fleet-status request: a table of EVERY running tile with
its live per-star progress and how much of each tile was banked (resume).
Deliverable = CSV attached via MEDIA (too many rows for inline) + a short
inline highlight list (biggest tiles, GPU wave, anomalous tiles).

## The three per-tile files (do NOT conflate them)

1. **Per-star LIVE REPORT** — `logs/avfixv4_<HP>_<task-jobid>.log`.
   Format (one line per star, stderr of the v4 runner):
   `[160187/212109] Star idx 160186 | 109473 OK, 50714 Fail | 54408s | Avg: 0.34s/star | ETA: 1h45m31s`
   The `<task-jobid>` part is the per-task Slurm job ID (`sacct` JobID, e.g.
   `534416` for array task 3 of head 534365), not the array head. Resume line
   earlier in the log: `RESTART/RESUME: 57870 stars already done (35099 via h5, 22771 via txt); 164739 remaining`.
2. **Results data** — `results<HP>/gaiaedr3_sh_input_healpixlevel5_hpno<HP>.{txt,h5}`
   (reana TOP-level `results<HP>/`, not `starhorse/results<HP>/`). Append-only;
   `wc -l *.txt` (minus header) = banked rows; h5 keys grow in parallel.
3. **SBATCH `.out`** — `logs/<jobname>_<A>_<a>.out`: wrapper header + S3 pull
   lines ONLY. No per-star progress. (I mispointed the user at this file once
   — it is the exact anti-pattern.)

## Recipe

1. `sacct` RUNNING set: default pipe-delimited output is the only reliable one
   here — `--format=ArrayTaskId` returns EMPTY columns in this Slurm build.
   Parse: `line.split("|")`, `jid=f[0]` contains `head_task`, state =
   `f[5]`, skip `.`-suffixed substeps (`.batch`, `.extern`). Map task → tile
   via the wave's id-list file (task index = line N of the list).
2. Per running tile: newest `logs/avfixv4_<HP>_*.log` → regex the LAST
   progress line (done/total, OK, Fail, s/star, ETA) + the resume line.
3. Node: `squeue -j <head>_<task> -h -o %N` (per task, fine at ~130 tasks).
4. Sort by tile; write CSV + JSON (`/tmp/live_table.json`); pull CSV back
   base64-inline (`ssh newton 'base64 /tmp/live_table.csv' > l.b64` → decode
   local) and attach via MEDIA.

Reusable script: `scripts/live_table.py` in this skill (takes the wave config
JSON as argv[1]). Deploy pattern: base64-inline over ssh → run with the
sh25 conda python on Newton (sacct needs the cluster; the agent host has no
sacct).

## Pitfalls

- **sacct is pipe-delimited here** — `awk '{print $2}'` on default output
  returns garbage; always `split("|")` in Python.
- **JobID substring trap:** matching a task id with an unanchored regex like
  `534365_3` inside a log filename hits `534365_30` too (task 30 of the same
  wave). Use full `head_task` membership on the filename, or a lookaround.
- **Progress lines lag the load phase:** a RUNNING tile whose log has no
  progress line yet is in the ~15-20 min v4 startup (model load + GC-prefix
  non-convergence) — show `—` / resumed-only, never "0"; do NOT declare a stall
  from an empty table (see the zero-rows-startup rule in SKILL.md).
- **`resumed` is parsed from the log, not from file size** — the banked
  partials (txt + h5 union) exist on lustre before the new run's log mentions
  them; a tile mid-load shows `—` even though its done-set is already on disk.
- **Wave config drifts:** the monitor's list surgery (tile removal, new
  dedicated waves) changes task→tile mapping. If the table looks wrong
  (tile counts off, node mismatches), refresh `waves` from the current
  job/wrapper list files — do not trust the config across days.
- **squeue `-j` takes `head_task` for a specific array task**; querying the
  bare head lists all tasks — don't conflate when mapping nodes.

## Config refresh protocol

`avfix_live_table_config.json` (same dir as the script when deployed to
/tmp): `{"REANA": "/lustre/arm2arm/ipython/SH2025/reana", "waves":
[{"head": 534434, "tasks": 154, "label": "hmemt big", "list":
"av940_hmemt_ids.txt"}, …]}`. `tasks` = number of array tasks in that job
(sacct shows the max task index + 1); `list` = the id-list the wrapper reads
(task N → line N+1… actually line N of 0-indexed SLURM_ARRAY_TASK_ID+1 = line
N+1 of the file; the script reads line `task+1`). Verify once after any
surgery: `sacct -P -j <head> | head` + `head -5 <list>`.
