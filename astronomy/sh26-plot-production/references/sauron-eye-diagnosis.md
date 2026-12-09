# Sauron's-eye metallicity dip — diagnosis + S-series conventions

The "Sauron's eye" = a [M/H] dip at R_sun ≈ 3–5 kpc around the solar
neighborhood in the P127/P128 Galactic-Cartesian median-metallicity maps.
Diagnosed 2026-09-20 with ad-hoc S-series figures (scripts /tmp/sauron0–11.py
on nnewl3, outputs /lustre/arm2arm/tmp/paper_v26_out/sauron_*).

## Verified findings (v260926 new vs v220826 old)

- Dip present in BOTH vintages (−0.40…−0.42 dex at R≈4–5) → NOT an AVFIX
  artifact.
- NOT red giants: dwarfs outnumber giants 10–100× in the ring zone
  (5.2M vs 48k at R=4–5). Δr (dist50 − dist50_sh21) peaks −1.26 kpc at
  R=4–5 for dwarfs but is a secondary signature, not the cause.
- The "ring" is NOT azimuthally symmetric: 84% of ring-zone stars are
  GC-facing (frac(−X)=0.141 vs frac(+X)=0.001). It is a GC-facing SECTOR at
  R_GC ≈ 3–5 kpc projected into heliocentric coordinates.
- Sector medians (NEW, disk): GC-facing R_sun 3–5: −0.24…−0.31;
  anti-center: +0.20…+0.30.
- R_GC gradient has the WRONG SIGN vs literature: [2,4) −0.217 →
  [12,14) +0.296 (inner disk should be MORE metal-rich).
- Independent GSPH photometric [M/H] (mh_gspphot) is FLAT over R_GC 4–14
  (−0.35…−0.41) while SH26 met50 swings −0.25 → +0.39; median
  (met50 − mh_gspphot) = +0.9…+1.4 dex in the eye zone vs +0.6…+0.9 dex
  locally → the eye is an SH26 metallicity-SOLUTION calibration drift at
  R_GC ≳ 8–10 kpc (low-parallax regime), not a real gradient.
- `met50_sh21` is ALL-NaN for SHBOOST=False — cannot be the independent
  control for that branch (only populated on the SHBOOST=True branch).
  Use GSPH (`mh_gspphot`, `distance_gspphot`) instead.
- ±10 kpc window (Sun-centered): window median [M/H] = −0.21, p99 = −0.02,
  max = +0.20; only 8 of ~10k window pixels have median > +0.1, clustered at
  X_sun ≈ −10…−7 (GC/bulge direction). In the full 50 kpc box, met > +0.1
  pixels span R_GC 6.8–68.5 kpc (outer disk / halo) — the ±10 kpc window
  simply crops them out; they do not "disappear" from the fix (OLD and NEW
  have the same 8 in-window pixels).
- Filtering to met50 < 0.1 removes 10.8% of window stars (135.8M of 152.3M)
  and leaves the structure unchanged → the eye is a property of the full
  population median, not a coherent metal-rich sub-population.

VERDICT: the "Sauron's eye" is the SH26 solution's calibration drift at
R_GC ≳ 8–10 kpc, projected heliocentrically as a GC-facing dip. Not a
population, not a distance error, not AVFIX.

## Staged diagnosis method (reusable for any map-structure question)

One stage = one hypothesis = one script = one figure. pyarrow column-pruned
read of 402M rows takes ~10–60 s; each stage is minutes on nnewl3.

0. Schema/inventory: which independent solutions exist for the quantity
   (met50, met50_sh21, mh_gspphot, AV50, dist50, dist50_sh21, flag_bj21)
   and their NaN coverage PER BRANCH before promising any control plot.
1. Radial profile (quantity vs R_sun) in OLD + NEW vintage → vintage
   artifact or persistent?
2. Population split (giants vs dwarfs via logg50) + Δr displacement field
   (dist50 − dist50_sh21) → population/distance-bias hypothesis.
3. Azimuthal asymmetry (36-bin counts in the ring zone) → ring vs sector.
4. Sector × R table + same-stars independent-solution map (check NaN
   coverage FIRST — an all-NaN control renders as an empty map that looks
   like "the structure disappeared").
5. Calibration test: per-star difference vs the independent photometric
   solution binned by R_GC and parallax S/N; AV chain + parallax flags as
   confounders. Decisive: if the independent solution is flat while the
   primary swings, it's a solution calibration issue, not physics.

## S-series plot conventions (user-mandated, 2026-09-20)

- S?? number badge baked into every image (bold corner text, gold fill +
  black withStroke outline); per-panel sub-labels for multi-panel figures.
- Fixed color scale across comparison panels; met50 standard [−1.75, +0.5].
- All-stars binning (no quality cuts) unless asked; white background;
  512×512 cells; Sun marked (+) with kpc circles at 2/4/6/8.
- Sun-centered ±10 kpc window: X_Gal ∈ [−18.2, 1.8], Y ∈ [−10, 10];
  X_Gal = −8.19 + dist·cos(b)·cos(l), Y_Gal = dist·cos(b)·sin(l).

## Code pitfalls (hit in these scripts)

- Boolean masks must be full-length: subset-derived mask applied to a
  full-length array → IndexError (size mismatch). Build from the raw array.
- `np.median` poisons on a single NaN: use `np.nanmedian` (or finite-mask)
  when the control column has partial NaN — the sector table silently goes
  NaN otherwise (this once made met50_sh21 look 100% empty when it was
  95.8% filled on the other branch… verify coverage before interpreting
  an "empty" map).
