# AV-fix rerun: affected healpix list (2026-09-02)

Computed list of healpixes affected by the AV_3Dmap=0±0.2 prior bug
(see `sh26-run-code-review-av-prior-bug-20260828.md`).

## Scope (rerun = SHBOOST=False inner pixels only)

- **GC quadrants: |b| < 15°, l ∈ [330°,360°) ∪ [0°,30°) → 579 pixels**
  (nside=32 NESTED)
- Wider safety scope (full band |b| < 15°, all l) → 3,412 px (~2.3 days on
  wrap queue, ~120 concurrent 48c jobs)

## List files

- `/home/hermes/projects/SH26/avfix_hpix_gc.txt` (repo, with provenance
  header) — 579 pixels, one per line
- `/lustre/arm2arm/hermes/SH26/avfix_hpix_gc.txt` (nnewl4, ready for the
  `avfix_inputs/WITHOUT_SHBOOST/` workflow from
  `healpix-rerun-plan-20260901.md`)

Structure: contiguous core block 7168–7335 (incl. GC=7207), sparse 7341–7596
wings, 7748–7945 far-|b| edge, then 10499–10743 + 11818–12026 (the l→360°
wraparound quadrant).

## How it was computed (reusable recipe)

healpy + astropy on the **agent host** (both installed locally, healpy 1.20 —
no need to run on the cluster; an earlier attempt on nnewl4 via
base64-via-ssh came back empty due to a grep-filter mistake, not a missing
healpy):

```python
import numpy as np, healpy as hp
from astropy.coordinates import SkyCoord
l = np.arange(0, 360, 0.25); b = np.arange(-15, 15.001, 0.25)
LL, BB = np.meshgrid(l, b)
pts = np.column_stack([LL.ravel(), BB.ravel()])
c = SkyCoord(l=pts[:,0], b=pts[:,1], unit='deg', frame='galactic')
pix = hp.ang2pix(32, c.icrs.ra.deg, c.icrs.dec.deg, nest=True, lonlat=True)
m_gc = (LL.ravel() >= 330) | (LL.ravel() <= 30)
gc_set = np.unique(pix[m_gc])
```

**Always validate the scheme against known reference pixels before trusting
the output:** galactic (0,0)→7207 (GC), (0,+5)→7300, (0,−5)→7181,
(0,+20)→7681. All four matched — this proves the nside=32 NESTED +
`lonlat=True` convention matches the run inputs
(`IN_SH_2021_RERUN_with_SHBoost/gaiaedr3_sh_input_healpixlevel5_hpno{N}.parq`).

**Pitfall:** do NOT hand-roll HEALPIX ang2pix (a manual IAU-1959 rotation +
pixel formula attempt produced NaNs/garbage; healpy+astropy is 10 lines and
verified). Also note l∈[330,360)∪[0,30) is a DISJOINT-union mask — write it
as `(LL>=330) | (LL<=30)`, never `330 <= LL <= 30`.

## State / next steps (as of 2026-09-02)

- Planning only — nothing submitted. User drops updated per-pixel inputs at
  `/lustre/arm2arm/ipython/SH2025/reana/avfix_inputs/WITHOUT_SHBOOST/...`
  (one parq per hpno).
- Pre-flight audit per pixel before submission: file exists, row count ≈ old
  input count, and the smoking-gun check — `AV_3Dmap==0` fraction for
  non-boost stars must DROP vs the old input.
- Rerun wrapper = minimal copy of `run_job.sh` pointed at local inputs
  (see `healpix-rerun-plan-20260901.md` for the full 6-step plan).
