# SH26 release and project-status audit

Answering "what is the status of SH26" means auditing three things from disk — the
released catalogue, the figure bundle built from it, and the open work threads —
and separating each into *verified now* versus *remembered*. Never answer from a
previous summary, a bundle filename, or a directory date.

## Access

- All SH26 state lives on Newton. The agent account is **`arm2arm`**:
  `ssh -o BatchMode=yes arm2arm@141.33.4.144` (nnewl4 is the login/SLURM host).
  The agent's own `hermes` key is not authorized for `hermes@nnewl4`, and
  `nnewl3`/`nnewl4` short names resolve but only carry the user key.
- Cluster Python for footer/page probing:
  `/lustre/arm2arm/SOFTWARE/conda/sh25/bin/python`.
- Live queue: `squeue -u arm2arm -o "%.10i %.14j %.8T %.10M %.6D %R"`.
  An empty queue is a real status datum — report it rather than implying work is running.
- Quota/inodes: `lfs quota -h -u arm2arm /lustre`. **Inodes bind before TB** on this
  filesystem; report the inode headroom next to the byte usage.

## Canonical roots (verify the nesting, do not assume it)

- Releases: `/lustre/arm2arm/ipython/SH2025/reana/final/combined/`.
  Note the `reana/` level: `SH2025/final/combined` does not exist. `ls` of a
  guessed path returns empty and reads exactly like "nothing published".
- Figure campaigns, bundles, per-plot output dirs: `/lustre/arm2arm/hermes/sh26_full/`.
- Git mirror (plot sources, `SESSION_STATE.md`): `/lustre/arm2arm/hermes/sh26_repo_full`.
  Useful for `git log --oneline` and for what was committed, **not** for what rendered.
- Deployed registry actually driven by the full-run launcher:
  `/lustre/arm2arm/tmp/paper_full_head/src/sh26/plots`. It carries more plots than the
  mirror; diff both before claiming a plot id exists.

## Release anatomy

A release directory holds `README.md`, `RELEASE.json`, `SCHEMA.txt`, `SHA256SUMS`,
`tiles/`, and `provenance/` (`summary.json`, `FINAL_RECEIPT.json`, `plan.json`,
`tile_receipts.tar.gz`). `RELEASE.json` is the authority for its own tiles, rows, columns, new columns,
source path and parent release — read it, do not restate remembered numbers. It is
**not** authority for lineage: it does not record whether the input sample differs
from the previous run, so bind that separately (next section).

## Verifying a release (do this before quoting it)

`SHA256SUMS` lists paths **relative to the release root with a `tiles/` prefix**
(`<sha>  tiles/hp00000.parquet`). Verify by feeding matching lines to `sha256sum -c`
from the release root — never by extracting hashes yourself and comparing strings:

```bash
cd <release-dir>
awk 'NR%307==1' SHA256SUMS > /tmp/_sub.sum        # evenly spaced subset
sha256sum -c /tmp/_sub.sum 2>&1 | awk '{print $NF}' | sort | uniq -c   # expect all "OK"
```

- **A hand-extracted expected hash that comes back empty means your pattern missed the
  path prefix, not that the tile is corrupt.** A `grep " $name$"` against a manifest
  whose entries read `tiles/<name>` matches nothing; reporting that as MISMATCH is a
  false corruption alarm. If you extract by hand, print the expected value and assert
  it is non-empty before judging.
- Build-time logs (`logs/*_check_*.out`) usually carry a whole-manifest verdict
  (`SHA_ALL_OK`, row and file counts). Quote it as *build-time* evidence, then add the
  fresh spot-check as *now* evidence; the two are different claims.
- `provenance/summary.json` fields worth quoting verbatim: `status`, `tiles`, `rows`,
  `all_columns_verified`, `old_fields_exact`, `first_two_mismatches`,
  `final_full_disk_rescan`, `promoted`.
- `promoted: false` means the release still sits under its versioned name only — say so,
  and do not describe it as the canonical/current release without checking.
- Selection counts: read the README "Selections" block. Do not recompute them, and do not
  silently substitute a different mask (converged vs `sh26_out_new=='0000'` vs
  `SH_OUTFLAG_SH21=='0000'`) when quoting an N — every quoted N must name its mask.

## Which run does the paper describe

A release's `RELEASE.json` states its own manifest, never how its input sample
relates to the previous run. "Does this release reprocess the same sample or apply
different cuts" is answerable only by walking provenance upward — and the statement
separating a *clean rebuild* from a *patch* often exists in exactly one file, the
parent staging root's `README.md`.

Walk backwards from the release:

```bash
# hop 1: release -> the build run that produced it
jq -r .source <release>/RELEASE.json
# hop N: build run -> its parent, with that hop's own totals
python3 - <<'EOF'
import json; d=json.load(open(P+'/plan.json'))
print(d['version'], d['scope'], d['expected_totals'], d['source'])
EOF
```

When a hop has no `plan.json` (or the directory was pruned), recover the binding
from that run's `provenance.json`: `entries[].source` names every consumed tile and
`source_sha256` pins it. Chain the hops through the staging release, then read its
`README.md` for the rebuild statement and its census source.

Fingerprint coexisting cohorts — compute, never infer from directory names:

```bash
python3 - <<'EOF'
import glob, pyarrow.parquet as pq     # metadata only; tens of seconds to minutes
fs=sorted(glob.glob('<dir>/*.parquet'))
print(len(fs), sum(pq.ParquetFile(f).metadata.num_rows for f in fs))
EOF
```

- Several snapshot directories routinely share an identical row count and file
  count because they are re-snapshots of one table. Equal totals mean the same
  table, not shared lineage with a later release.
- A fingerprint is rows **and** file count **and** column count together. Rows alone
  let two different products look like the same cohort.

Decide "different cuts" versus "different accounting" from the delta receipt, not
the totals. A census/rebuild root carries `DELTA_QUALITY.json`:

- `new_not_old_parent: 0` proves every new ID already exists in the old parent — the
  input universe is unchanged and only success/validity accounting moved.
- Close the arithmetic: `old_success_unique − lost_success + gained_success` must
  equal `new_unique`. If it does not, the receipt and the row totals describe
  different builds and neither may be quoted.
- `old_success_unique` obeys that receipt's own predicate. Do not equate it with the
  manuscript's "converged" count; different predicates differ by tens of millions.
  Name the predicate before reusing any count.

Bind the manuscript, not only the release:

```bash
grep -rn '[0-9]\{5,\}' <doc>/chapters/*.tex        # every quoted N with its file
python3 -c 'import json;print(json.load(open("<fig>.json")).get("dataset"))'
```

- Each figure JSON records the `dataset` path it rendered from. Read it per figure:
  a current bundle and a stale figure dataset coexist easily.
- Chapter and directory mtimes are not lineage evidence. A draft untouched for months
  quotes whichever run it was written against.
- Report the mismatch as consequences: which quoted N belongs to which run, which
  derived counts must be recomputed, and the two framings as an explicit decision.

Pitfall: an unbounded `grep -r` across the release tree times out — hundreds of
thousands of tiles and receipts. Restrict with `--include='*.json' --include='*.md'`
under a named subdirectory, or read the known artifact directly.

## Figure-bundle completeness

A page count is not evidence of completeness: a rebuild that drops plots still produces
plausible-looking page totals. Diff the id sets:

```bash
S=.../sh26_full/bundle_<vintage>_stage
python3 - <<'EOF'
import os, re
ids={re.match(r'sh26_(p\d+)_',f).group(1) for f in os.listdir(S) if f.endswith('.pdf')}
allp={'p%02d'%i for i in range(1, <N_registry>+1)}
print('files',sum(f.endswith('.pdf') for f in os.listdir(S)),'ids',len(ids))
print('missing:', ' '.join(sorted(allp-ids)))
EOF
```

For each missing id, find its only render and read the mtime/vintage before deciding:
renders from a pre-AVFIX vintage were correctly excluded and must be **re-rendered**,
not re-staged. Renders that live in a side output dir (`ext_out`, `disk_v2_out`, an
external-validation dir) were accepted on their own but never merged into the bundle —
that is a bundling gap, not a rendering gap, and the fix is the merge.

Report the three figure states separately: rendered on the current vintage, rendered
only on a superseded vintage, and never bundled.

## Adjacent threads to check for a full status answer

- `gaiadr4_shboost_prep/` — the DR4 SHBoost plan/readiness/agenda docs and the
  pilot/inventory scripts. Their "Next step" line is the true pending work; verify
  nothing ran since by checking directory mtimes and the empty queue.
- `/lustre/arm2arm/hermes/sh26_full/paper_full_out*` — per-campaign render dirs; the
  newest mtime is the last figure-production activity.

## Reporting shape

Lead with verified headline numbers (tiles, rows, columns, integrity state), then the
gaps, then open decisions, then a short list of concrete next actions with a question
about which to start. Keep it to bullets; state explicitly which facts were re-verified
in this session versus read from stored metadata. No guessed ETAs.
