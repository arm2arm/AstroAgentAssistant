# SH26 project orientation (status recall / project switch)

Use when the user switches to "SH26 paper and plots" or asks where things stand.

## Layout
- Repo `/home/hermes/projects/SH26`, branch `main`, remote `git@gitlab.aip.de:akhalatyan/SH26.git`.
- Paper and plots share the repo: manuscript is A&A LaTeX in `doc/` (`main.tex`, `chapters/{abstract,introduction,method,results,bulge,discussion,conclusions,appendix}.tex`, `aa.cls`, `bibliography.bib`).
- Plot code: `src/sh26/plots/pNN_*.py`; campaigns/standalone figures: `analysis/<name>_v1/` each with `RESULTS.md`, `SPEC.md`, receipts.
- Bundles at repo root: `sh26_all_figures*.pdf` (check dates; the newest is not always the one named plainly).

## Recall procedure (order)
1. `git remote -v; git status -sb; git diff --stat | tail -3; git log -10 --date=short --format='%h %ad %s'`.
2. `grep -n '^## ' findings.md | tail` and read the newest sections (bottom) plus the uncommitted `git diff findings.md` — `findings.md` is the live log.
3. Check `SESSION_STATE.md` date before trusting it; it can be months stale.
4. `git log -1 -- doc` to see when manuscript text last moved.

## Pitfalls
- Standalone campaigns are often deliberately left uncommitted ("no Git operations" scope); report them as uncommitted work, do not commit on recall.
- The release row count used by recent plots may differ from the vintage in memory notes (merged paper vintage vs later flag-augmented release); report the discrepancy and which one each artifact used, instead of picking one.
- Several four-digit flags coexist; for flag formulas/code see the `sh26-summary-quality-core` skill (Flag inventory).
