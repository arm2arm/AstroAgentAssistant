# Full-registry rerender on a NEW full-catalog vintage

Class task: "make the whole project's plots again with the new data" →
re-render the ENTIRE P registry (P01–P129) on a freshly built 402M/3032-part
vintage. Verified recipe from the 2026-09-19 v26 campaign (data = v260926).
~3 min/plot sequential, two waves of ~66 ids at MAXPAR=8.

## Successful-only release campaigns

- Re-discover the registry and all supplementary analysis assets rather than trusting this reference's historical P129 ceiling. Persist one task manifest plus independent PDF/page and analysis-folder inventories; do not mistake package duplication or narrative pages for distinct scientific figures. Match narrative filenames exactly: a substring `cover` also matches the real science figure `sample_coverage`.
- On a successful-only release, block old parent-convergence/coverage plots until the full-input exact-ID denominator is joined. Rendering a trivial 100% solution-present fraction is not a completeness result. Current posterior/precision diagnostics can run separately with their successful-only scope explicit.
- Inspect inherited dedicated runners for hard-coded provenance prose and commit IDs even when their `--data` and expected counts are configurable. Preserve original receipts, correct metadata from the executed manifest, assert the aggregate hash is unchanged, and rerender from verified aggregates rather than repeating the full scan.
- Queue completion and figure rendering do not satisfy scientific completion. Persist independent numerical, visual and findings gates; carry named ML, cached-external-join and missing-schema blockers forward. Verify new-vintage reusable external reports by matching every consumed release tile hash and their output artifact hashes, not the report filename.
- Pin immutable source bytes and release tile hashes in an isolated campaign. Use a full real-catalogue canary before dependency-gated waves, and a one-shot afterany checkpoint for durable final scheduler/artifact reconciliation. Treat run-time memory accounting anomalies separately from requested memory and measured in-process RSS.

## 1. Vintage routing: fit the WHOLE registry on ONE data path

Before launching, find plots that read STORED-only columns (they fail at
read with `ArrowInvalid: No match for FieldRef.Name(...)` on a vintage
lacking them):
`grep -l '"ruwe2"' src/sh26/plots/p*.py` → P107/P108/P109 list ruwe2 in
`SPEC.columns` (raw, not derived). If the new vintage lacks such a column,
build a STITCH vintage (step 2) instead of running two data paths — one
vintage for the whole registry keeps sidecar provenance uniform.

## 2. Build a stitch vintage (append N columns from an old vintage)

Rule: only stitch columns whose SOURCE columns are untouched by whatever
produced the new vintage (ruwe2 = f(ruwe, l, b) — untouched by a
StarHorse-column patch). Per part:
- read A (new vintage, fully) + B (old vintage, `[col, source_id]` only)
- **assert source_id arrays element-equal** — cheap row-alignment guard
- append the column: `pa.Table.from_arrays(ta.columns + [rb["ruwe2"]],
  names=[f.name for f in ta.schema] + ["ruwe2"],
  metadata=ta.schema.metadata)`
  Pitfalls: `Table.append` is ROW-concat (wrong tool, errors on mismatched
  schemas); `from_arrays` REJECTS passing `schema=` and `names=` together —
  infer types from the arrays, pass only names (+metadata).
- 16 parallel part-chunks under tmux (3032 parts ≈ 4 min).
- VERIFY the stitched column is bit-identical to the source vintage on
  sampled parts (`pc.equal` + type equality) — this doubles as proof the
  new-vintage patch preserved everything outside its scope.

## 3. Deploy the registry to nnewl3

- **nnewl3 has NO DNS for gitlab.aip.de** — `git clone`/`git fetch` from
  nnewl3 fails ("Name or service not known"). Do NOT rely on git-based
  deploy from nnewl3; deploy from the agent host:
  `tar czf` of `src`+`scripts` (exclude `.git`, `paper/figures`, `data`)
  → scp agent→Newton /tmp → scp Newton→nnewl3 /tmp → untar under
  `/lustre/arm2arm/tmp/paper_<tag>/`. Md5-verify the runner at each hop.
- After untar: `git init && git add -A && git commit` in the deploy dir so
  sidecar `code_fingerprint` shows a real SHA and `git_dirty: False`.
  Commit the wave files BEFORE launching (else they dirty the tree and the
  fingerprint reads dirty).
- Sed-clone `scripts/run_plot_full.py` for the new SRC/DATA/OUTDIR paths;
  never edit the committed original in the agent repo for a campaign.

## 4. Launch: smoke plot first, then two waves

- **Smoke-render P01 alone BEFORE any wave** — validates data path, runner,
  env, and prints the new converged-row anchor in its log.
- Split the registry into two wave files (~66 ids each, one per line).
- Launcher: one pyarrow-direct python process per plot, MAXPAR=8 (plots
  are I/O-bound on the read; works fine even on a low-core login-style
  node), per-plot log `<out>/logs/pNN.log`, `wait -n` throttle, final
  `WAVE_DONE` marker. Waves do NOT auto-chain — launch each wave file
  explicitly after the previous settles.
- **tmux rule (silent death):** `tmux new-session -d -s name bash script
  arg` with an UNQUOTED multi-word command dies immediately ("no server
  running", nothing logged) because tmux treats the args as session
  options. Always pass the command as ONE quoted string WITH redirection
  inside the quotes:
  `tmux new-session -d -s waveA "bash launcher.sh waveA.txt > launchA.log 2>&1"`.
- Agent-side background watcher: poll json count in outdir + per-plot
  `done` lines; a crash leaves a log without the `P<NN> done` line — flag
  those per plot, don't trust the json count alone.

## 4b. Embedding-heavy plots: isolate them (OOM lesson)

- Plots that run UMAP/t-SNE on the full converged set (P72-P75, P90, P91) hold
  ~150-180 GB RSS each. Launched inside the 4-way wave next to other plots they
  are SIGKILLed by the kernel OOM killer: the log simply stops after the
  `converged:` line (no traceback, no `done` line, no output file, process gone).
  The wave launcher's `wait -n` frees the slot and carries on, so the loss is silent.
- Detect: per-plot log lacks `P<NN> done`, PDF missing, no live PID. Don't count
  `done` lines for bundle size when several nodes write one shared log dir — count
  PDFs in the out dirs.
- Fix: drop the heavy ids from the concurrent wave and run them strictly one at a
  time (`launch_..._heavy.sh`: sequential loop, no `&`) on an otherwise idle node
  (second interactive node nnewl3.nnew via `ssh nnewl4 'ssh nnewl3.nnew ...'`;
  shared lustre means the same code/out paths work). Solo timings at 402M:
  P72 ~26 min, P73 ~7, P74 ~9, P75 ~14, P90 >35 min (never finished).
  Running them solo on the same node as the light wave still got P73 killed —
  isolation means a different node, not just a different queue.
- User preference: when the embeddings are slow, deliver the finished plots as a
  partial PDF immediately, park the rest as a named backlog (P90/P91), and
  "stop all current runs" means kill by explicit PID and then verify with `ps`
  (`pkill -f` missed a survivor).
- Killing a launcher bash loop does not kill its children, and killing the wrong
  PID can take out a light plot (P92 vanished); after any kill, re-list the out
  dir PDFs against the id list and re-run the casualties.

## 5. Anchors & QA

- **Converged rows: post-AVFIX vintages = 343,637,719** (v190926/v260926,
  superseded) and **347,390,710** for the archive-verified v091026 (pre-fix
  v220826/v250826/v280826 = 327,477,457). The delta is the recovered-star
  count. Sanity-check n_points against the anchor matching the rendered
  vintage — the old anchor gives a false-alarm on post-fix figures.
- Everything else in SKILL.md applies: programmatic QA (n_points, non-white
  fraction), one page per plot number, `combine_figures.py` bundle rebuild,
  commit + push, MEDIA delivery.
