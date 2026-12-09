# StarHorse fast runner `v4` — ID-based checkpoint resume (2026-09-04)

Context: AVFIX rerun. The v1–v5 waves (jobs 531383–87) were cancelled with **0 fresh
S3 tarballs**; evening A/B benchmarks on ngpu nodes hit the 4 h wall. But the A/B
itself revealed the fastest runner and left usable per-star checkpoints. This file is
the recipe for CONTINUING the most-advanced tile from those checkpoints with the fast
`run_starhorse_v4.py` runner.

Repo: `/lustre/arm2arm/ipython/SH2025/reana` (login 141.33.4.144 / `nnewl4`; reana dir
also visible from 141.33.4.143 / `nnewl3`). Runner + all `run_starhorse_*.py` variants
live in the `starhorse/` subdir. sh25 conda env: `/lustre/arm2arm/SOFTWARE/conda/sh25`.

## Which runner is fastest

| runner | result (tile 7206, 32 procs, 4 h) | note |
|---|---|---|
| `run_starhorse_v4.py` (work-stealing `mp.Process` pool) | **18,007 stars** in 4 h ≈ **4.4 stars/s** | WINNER. GPU is NOT an accelerator — CPU-bound MCMC; just needs many cores. |
| `run_starhorse_fast.py` (Pool.imap_unordered) | rows=0 in A/B | the “fast-runner regression” — DO NOT use |
| pre-rewrite `run_starhorse.py.01.09.2026` (proven sequential) | ~5.6 rows/s but 4 h stall on ngpu | the git recovery anchor (overlay repo `6947a41`) |

A/B wrapper `ab_v4b.sh` sets `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
BLIS_NUM_THREADS=1 SH_NUM_THREADS=32` and runs `python run_starhorse_v4.py <param>`.

**rows=0 misread:** the A/B wrapper computes `R=$(grep -vc "^#" out.txt)`. For v4 the
per-star results go to the **`.h5`** (GMM) + the stream **`.txt`** next to it — the
`out.txt` it counted was NOT the results file, so “rows=0” was wrong for v4b (it had
18,007 rows in the h5). Judge progress by `len(h5py.File(out.h5))` + `wc -l out.txt`.

## The two v4 bugs that block “continue”

1. **`restart` flag is a no-op.** Original: `start_index = 0; if restart_mode: start_index = 0`.
   Always starts at index 0. Combined with work-stealing (tasks pull from a shared
   queue in arbitrary order) progress is NON-CONTIGUOUS — so even a correct
   “skip first N” restart would redo interleaved-done stars. Resume must be ID-based.
2. **`save()` / `saveGMM_h5()` TRUNCATE at `ii==0`.** Both do `if ii==0: open(...,"w")`.
   The original v4 passed the loop counter `idx` (which is 0 for the first star) → any
   re-run that processes a star with index 0 opens the file "w" and **wipes 18k rows**.
   Fix: pre-create the outputs in the MAIN process and always call with `ii=1` (append).

## The patch (applied to `starhorse/run_starhorse_v4.py`)

Backup first: `cp run_starhorse_v4.py run_starhorse_v4.py.bak_$(date +%Y%m%d)`.

1. Add `import h5py` after `import hashlib`.
2. Worker save — always append:
   ```python
   saveresults.save(outputfile, 1, data_line, post, savepdf=savepdf)
   if statistics[:3] == "GMM":
       saveresults.saveGMM_h5(outputfile[:-3]+"h5", 1, data_line, post)
   ```
3. ID-based resume (replaces the no-op `start_index` block):
   ```python
   start_index = 0
   remaining_indices = None
   if restart_mode:
       ids = [str(data[i]["ID"]) for i in range(len(data))]
       base = os.path.splitext(outputfile)[0]
       done = set()
       for tf in glob.glob(base + "*.txt"):
           for line in open(tf):
               if line.startswith("#") or not line.strip(): continue
               done.add(line.split()[0])                 # star ID = source_id
       for hf in glob.glob(base + "*.h5"):
           with h5py.File(hf, "r") as f: done.update(f.keys())   # h5 groups are star IDs
       if done:
           remaining_indices = [i for i in range(len(data)) if ids[i] not in done]
           print(f"RESTART/RESUME: {len(done)} already done; remaining {len(remaining_indices)} of {len(data)}")
   ```
4. Pre-create outputs + enqueue only remaining (before spawning workers):
   ```python
   if os.path.exists(outputfile):
       print("Appending to existing results: " + outputfile)
   else:
       with open(outputfile, "w") as _hf:
           _hf.write("#ID glon glat ... nummodels\n")   # header (see a real .txt)
       if statistics[:3] == "GMM" and not os.path.exists(outputfile[:-3]+"h5"):
           h5py.File(outputfile[:-3]+"h5", "w").close()
   indices_to_run = remaining_indices if remaining_indices is not None else list(range(len(data)))
   for i in indices_to_run: task_queue.put(i)
   for _ in range(num_cpus): task_queue.put(None)
   ```
5. Counters + early-exit — **the `n_to_process==0` check MUST come AFTER `n_to_process` is
   defined** (first attempt hit `NameError: name 'n_to_process' is not defined`):
   ```python
   processed = converged = failed = 0
   n_to_process = len(indices_to_run)
   if n_to_process == 0:
       print("All stars already processed! Nothing to do."); import sys; sys.exit(0)
   ```

`data_to_process` legacy reference: set `data_to_process = data` (fresh) or
`data[remaining_indices[0]:]` (resume) — it is only used by the worker’s
`data_to_process[idx - start_index]` fallback, which never fires in practice.

## Merge checkpoints from two output locations (star-ID union)

A tile’s progress may be split (e.g. tile 7206: `results7206/gaiaedr3_..._hpno7206.h5`
= 13,168 from the cancelled v1 wave + `abtest2/v4b/out.h5` = 18,007 from the A/B =
**union 18,051** / 30,257 = 59.7%). Merge into ONE working dir `results7206r/` so the
resume scan (`base*.txt` + `base*.h5`) sees both:

```python
# merge_h5.py  (run with the sh25 python)
import h5py, os
dst = "/lustre/arm2arm/ipython/SH2025/reana/results7206r/gaiaedr3_sh_input_healpixlevel5_hpno7206.h5"
if os.path.exists(dst): os.remove(dst)
out = h5py.File(dst, "w")
def copy_group(src, parent, name):
    if isinstance(src, h5py.Group):
        ng = parent.create_group(name)
        for k in src: copy_group(src[k], ng, k)
    else:
        parent.create_dataset(name, data=src[()])
with h5py.File("/lustre/.../abtest2/v4b/out.h5","r") as a, \
     h5py.File("/lustre/.../results7206/gaiaedr3_sh_input_healpixlevel5_hpno7206.h5","r") as b:
    for k in a: copy_group(a[k], out, k)
    for k in b:
        if k in a: continue
        copy_group(b[k], out, k)
out.close()
```

Merge the `.txt` the same way: take the `#` header from one file, then union data rows
deduped by col 1 (star ID), preferring the newer (v4b) file. Result: canonical-named
`.txt` (18,051 rows) + `.h5` (18,051 groups) in `results7206r/`.

**Key fact:** h5 group keys and `.txt` col 1 are the **star `source_id`**, not the row
index. `pyarrow` the tile `.parq` column `source_id` to build the full ID list in input
order; `remaining = [i for i,sid in enumerate(ids) if sid not in done]`.

## Picking “most advanced”

Scan every tile dir for a live (non-`_backup_`) `.h5`, count keys, and divide by the
tile’s total star count (`pq.ParquetFile(...).metadata.num_rows`) — pick by **fraction**,
not absolute. For the 105 checkpointed tiles, 7206 was 59.7% (18,051/30,257); 7205
looked “most done” by raw count (20,837) but was only ~4% of its 487,586 stars.

## Resume smoke test (do this BEFORE the real tile)

1. `pq.read_table(tile_parq).slice(0,200)` → `resume_smoke/subset.parq`.
2. **Copy the real tile’s `<id>.parq.config` next to the subset** — without it
   `opendata.anydata()` prints “What is your ID column?” and, non-interactively,
   raises `EOFError: EOF when reading a line`.
3. Point `data` at an ABSOLUTE path (`subset.parq` relative fails: runner cwd is `starhorse/`).
4. Phase A `restart=false`: fresh run of all 200 → 178 converged (22 not-converged, expected),
   178 in both `.txt` and `.h5`.
5. Phase B `restart=true`, `file` pointed BACK at the same out.txt: log shows
   `RESTART/RESUME: 178 already done ... Remaining 22 of 200`, enqueues 22, appends,
   count stays 178 (the 22 are `post.good=False` → write no row). Proves no truncation.

## Submit (tile 7206, job 533616)

Wrapper `av940_7206_resume.sh`:
```bash
export TERM=xterm
cd /lustre/arm2arm/ipython/SH2025/reana/starhorse
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 SH_NUM_THREADS=32
python run_starhorse_v4.py /lustre/arm2arm/ipython/SH2025/reana/results7206r/resume.param
```
`resume.param` = the tile’s `.parq.param` with `data` → absolute `results7206r/...hpno7206.parq`,
`file` → absolute `results7206r/gaiaedr3_sh_input_healpixlevel5_hpno7206.txt` (canonical name,
so the finished result is a consistent txt+h5 for the S3 upload), `n_cpus = 32`, `restart = true`.

```bash
sbatch -p gpu --ntasks=1 --cpus-per-task=48 --time=12:00:00 \
  --job-name=avfix7206 --output=logs/avfix7206_%j.out --error=logs/avfix7206_%j.err \
  --wrap="bash /lustre/arm2arm/ipython/SH2025/reana/av940_7206_resume.sh"
```

ETA: ~12,206 remaining stars @ ~4.4/s ≈ ~4.7 h → comfortably inside 12 h.

## SSH-heredoc / tooling pitfalls (hit this session)

- Writing Python through `ssh '... <<"PYEOF" ...'` mangles things: unquoted shell vars
  get interpolated, and triple-quoted Python anchors inside a bash heredoc break
  (`anchor=for i in ...` → SyntaxError). **Reliable:** write the patch/merge as a real
  `.py` file (`cat > /tmp/patch_v4.py <<"PYEOF" ... PYEOF`) then run `python /tmp/patch_v4.py`.
- Use `assert s.count(old)==1` in every string-replace patch so a no-op or double-hit is
  loud, not silent. `py_compile` after each edit.
- The `sed` to rewrite `data`/`file`/`n_cpus` in the param file is fine (line-anchored
  `s|^data.*|...|`).
- Completion signal for the rerun = a FRESH S3 tarball (`mc ls ... | grep <today>`), not
  sacct COMPLETED, not stream growth (see avfix-omp1-walltime-blocker-20260903.md).
