# SH26 run-code review: inner-Galaxy AV prior bug (2026-08-28)

Planning/review session (no changes made). User suspicion: P113 lower-right
(SH26 X–Y density) + P101 (super-metal-rich "halo" stars) indicate an
extinction-prior flaw in the inner MW, mostly SHBOOST=False. CONFIRMED.

## Where the run code lives
- Run code: nnewl4 `arm2arm@141.33.4.144:/lustre/arm2arm/ipython/SH2025/reana/starhorse`
  (git repo, branch weiler25, clones from gitlab.aip.de/stahorse/starhorse.git).
- Run inputs (per-healpix lvl5 parquet):
  `/lustre/arm2arm/ipython/SH2025/IN_SH_2021_RERUN_with_SHBoost/gaiaedr3_sh_input_healpixlevel5_hpno{N}.parq`
  (51 cols incl. AV_3Dmap, AV_3Dmap_error, xgbdist_*_mean/std, AV_merged, AV_merged_error).
- Config templates: `starhorse/examples/p4nrun/templates/config*_template.ini`
  → `av = AV_merged`, `av_err = AV_merged_error`; param: parallax=True,
  extinction=True, extlaw=schlafly, rv=3.32, distbins=5, avbins=5,
  priors=fieldbulgelocalgroup, mh_range −2.2..0.6.
- GC healpix numbers (nside=32 NESTED on ICRS of galactic coords):
  GC=7207; (0,+5)=7300; (0,−5)=7181; (0,+20)=7681; anticenter file hpno0 is l≈175.

## The bug (measured)
1. `AV_3Dmap` ≡ 0.000 exactly (err fixed 0.2) for ALL stars in inner-MW
   healpixes (7207, 7300, 7181) — the 3D dustmap's fill value outside its
   footprint was stored as 0, not NaN. Healthy at b=+20 (7681, median 1.39).
2. Merge rule: SHBOOST=False stars (xgbdist_av_mean = −0.1 sentinel, 41–50%
   of inner pixels) get `AV_merged = AV_3Dmap` → **0.00 ± 0.20** where true
   AV is 2–10 mag.
3. In `starhorse/calc/posterior.py` (parallax+extinction mode):
   `self.AV = np.random.normal(obs["AV"], obs["AV_ERR"], ...)` — with 0±0.2
   the sampled AV support is ±0.4 mag; the true solution is UNREACHABLE,
   not merely down-weighted.
4. Output confirmation (v280826, |l|<5, |b|<10, 239k sample):
   SHBOOST=False → AV50 p50 = 0.11 vs av50_sh21 p50 = 1.10; 97% have AV50<0.5.
   SHBOOST=True → AV50 p50 = 1.37 ≈ SH21 1.41 (clean).
   AV≈0 forces reddened giants to fit as intrinsically red → wrong distance
   → metal-rich edge of grid = the fake super-metal-rich "halo" stars (P101).

## Secondary bugs found in the run code
- `pre_extinction.py`: `Av_max = 3.32*drimmel(coords)` uses CENTRAL-distance
  coords, not `coords_max` → too-narrow AV bracket in model cutting.
- `starhorse/calc/priors.py` `ageprior="flat"` branch in thickdisk/halo/bulge
  sets `Athin=...` but multiplies stale `Athick`/`Ahalo`/`Abulge` (copy-paste).
  Harmless only if run used ageprior="gauss" (default).
- `AV_merged_error` outliers up to ~2160 mag (no cap in error merge).
- posterior.py photometric mode without AV_ERR: `uniform(AV/4, 4·AV)` —
  collapses to zero width at AV=0.
- Halo MDF prior is −1.6±0.5 (sane) — metal-rich halo stars are NOT a prior
  choice, they are misfit AV=0 stars.
- xgbdist sentinel differs by table: run INPUTS use −0.1; final catalog
  xgbdist_* uses −9999 (met) and −0.1 (av). Check per column.

## Recommended fixes (not implemented)
1. Rebuild AV_3Dmap treating 0-outside-footprint as missing; fall back to
   Drimmel/SFD (as SH21 `prepare/prepare_data_for_edr3_full_run.py`
   `add_extinction_priors` did).
2. Merge guard: never accept AV_3Dmap=0±0.2 at |b|<~10°, d>1 kpc; widen err
   near map boundary.
3. Fix coords_max + Athin copy-paste bugs.
4. Re-run only affected healpixes (|b|<15 inner quadrants, SHBOOST=False):
   ~10–15% of catalog.
5. Interim mask flag: `AVPRIOR_BAD = SHBOOST==False & AV_3Dmap==0 & |b|<15`.

## Diagnostic probe pattern (reusable)
- Write probe to local /tmp, `B64=$(base64 -w0 f.py)`, then
  `ssh 144 "echo $B64 | base64 -d > /tmp/f.py && python3 /tmp/f.py"`.
  (Heredoc piped through ssh silently produces no output — known pitfall.)
- Sample the 402M output by fragments: `ds.dataset(...).get_fragments()`,
  take every 40th fragment, filter inner window, concat — ~240k rows in <5 min.
- healpy pixel lookup for a galactic (l,b): convert to ICRS first
  (`SkyCoord(l,b,frame='galactic').icrs`, `hp.ang2pix(32, ra, dec, nest=True, lonlat=True)`).
