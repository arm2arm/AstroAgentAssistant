# Catalogue snapshot fork — which dataset does the paper describe?

Check this before quoting any SH26 row count, converged count or box count.

## Same row count, different data

Every `sh26_final_joined_*` snapshot holds exactly **402,121,784 rows / 3,032 parts / 133 columns**,
yet the converged content differs by tens of millions. Counting finite `dist50`:

| snapshot | NaN `dist50` | converged | inner box |X|≤5, |Y|≤4 | box T / F |
|---|---|---|---|---|
| v220826 (2026-08-22) | 74,644,327 | 327,477,457 | 27,508,903 | 17,465,110 / 10,043,793 |
| v190926 (2026-09-19, post-AVFIX) | 58,484,065 | 343,637,719 | 33,747,078 | 17,465,110 / 16,281,968 |
| v091026 (2026-10-09) | 54,731,074 | 347,390,710 | 35,716,924 | 17,465,110 / 18,251,814 |
| **v121126 release** | 0 | 375,328,032 | 46,213,620 | 25,201,501 / 21,012,113 |

Rules:

- Equal row counts do **not** mean equal data. Never quote a converged count without naming the snapshot.
- The manuscript's 327,477,457 converged and 27.5 M inner-box numbers are **v220826's**, i.e. pre-AVFIX-complete.
  Verified: 402,121,784 − 74,644,327 = 327,477,457 exactly, and the box reproduces the P105 sidecar
  (27,508,904) to one boundary star.
- `SHBOOST=True` box counts are identical across v220826/v190926/v091026 (17,465,110) — the AVFIX band only
  touches the WITHOUT_SHBOOST branch, so that is the fingerprint proving the predicate is right.

## Galactocentric transform (needed for box counts)

`sh26_final_joined_*` stores no `XGal/YGal/mg0/bprp0`; they are derived in `sh26.dataio._add_derived`:

```python
XGal = -RSUN_KPC + d * cos(b) * cos(l)   # RSUN_KPC = 8.19, GRAVITY/SHBoost convention
YGal = d * cos(b) * sin(l)
```

Box bounds are inclusive. `sh26_successful_v121126` **does** store `XGal/YGal/ZGal/mg0/bprp0`; stored values agree
with the derived ones to ≤2.2e-4 kpc (float32), so either path is safe there.

## v121126 is a different dataset, not a re-cut

- 12,288 tiles, 375,328,032 rows, 150 columns, finite `dist50` on every row (converged = 100 % by construction).
- Its staging parent is a **clean rebuild from the live-S3 byte census (2026-10-12)**, not a patch of v091026.
- `DELTA_QUALITY.json`: no new ID lies outside the parent set; new = old successes − 6,064 + 28,044,838.
- Inner box grew **+68 %** versus the draft value. Do not silently renumber: the growth sits in the
  AVFIX-replaced scopes and needs a distance-scale check against SH21 before publication.

## Pitfall

`RELEASE.json` names only the staging parent; the "clean rebuild, not a patch" statement lives solely in that
staging root's `README.md`. When asked what a release contains, walk `plan.json` → `source` → the parent's
`provenance.json` → `entries[].source`, then read the README — do not infer from `RELEASE.json` alone.
