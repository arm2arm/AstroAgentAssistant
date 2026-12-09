# Disk thin/thick decomposition — status, method, pitfalls

## v2 (2026-10-09, v091026) — SUPERSEDES the P76 method below
- Old P76 on v091026 is unphysical (h_thin 0.13-0.15 kpc, f=0 in annuli, placeholders at R<6):
  selection-uncorrected profile dominated by nearby dwarfs. Keep only as before/after.
- Gold selection `src/sh26/selection.py` (tested): t0 converged -> t1 nummodels>=30 & AV95>0 ->
  t2 SH_OUTFLAG d3=d4=0 & sigma_d/d<0.2 -> t3 ruwe<1.4; gold_age = t3 & subgiant/RGB/RC &
  sigma(log t)<0.25. Counts: 347.4M/343.6M/240.2M/229.6M/35.1M.
- **Only gold_age ages are usable**: open-cluster age bias t0 +0.56+-0.39 dex -> gold_age
  +0.09+-0.13 (216 clusters; young <1 Gyr +0.70 -> +0.11). Never age-cut dwarfs.
- t2/t3 do NOT tighten wide-binary distances (3.7% -> 3.9%) — digit-4 cut may remove precise
  nearby stars; open item.
- Working table: `scripts/build_disk_working_table.py` -> /lustre/arm2arm/tmp/hermes/sh26_disk_v091026
  (74 GB, 162 s with 32 procs) + CompletenessGrid npz (HEALPix16 x G x BP-RP, f=N_tier/N_all).
- Fitter `src/sh26/disk_v2.py`: SH26 height errors are MULTIPLICATIVE (z=d sin b): additive
  Gaussian deconvolution with sigma_z∝|z| drives h_thin->0 (verified). Use lognormal error via
  Gauss-Hermite, bin stars in (|z|, sigma_frac) for speed, EXACT window truncation with errors
  (error-free normalisation biased h_T +10%), multistart NM with restarts (5-D NM stalls).
- Test pitfall: never reuse the mock's RNG seed for the selection draw — it replays the
  thin/thick membership uniforms and deletes the thick disk (looked like a weighting bug).
- 2-exp fit of the total profile must use GIANTS (dwarfs visible only to ~3 kpc); even then it is
  degenerate outside R=5-8 kpc (h_T -> 10 kpc bound) — flag, don't report.
- Results: young (<3 Gyr) giants h_z 0.19-0.29 kpc V-shaped (min R~7.5); old >9 Gyr ~1.3-1.5 kpc
  (> literature 0.8-1.0; [M/H]>-1 cut barely changes it — unexplained). P137: h_z rises with age
  at fixed [M/H]; metal-rich flare (+0.05..+0.12 /kpc), [M/H]<-0.5 anti-flare. P138: SH26 ages
  plateau at 10-11 Gyr above |Z|~0.9 (grid ceiling) -> fit gradients at |Z|<1 only.
  P139 warp panels are selection-dominated (old stars -100..-700 pc) — exploratory only.
- Plots P135-P139 render via `scripts/run_disk_plot.py <id>` from /lustre/arm2arm/tmp/sh26_disk
  (deploy with `scripts/deploy_disk.sh`); outputs /lustre/arm2arm/hermes/sh26_full/disk_v2_out.

## N/S asymmetry + warp (P139 v2) — selection lessons (all verified on mocks)
- NEVER use a median Z after a symmetric volume cut as warp height: removing a slab symmetric about
  Z=0 biases the centroid of an off-centre (warped) layer (mock: truth 0.136, median 0.389 kpc).
- Sightline AV masks (median observed AV per HEALPix x distance) are NOT exactly N/S symmetric:
  partially obscured cells look transparent because hidden stars are absent (mock ratio 0.92).
  Use them only as a diagnostic to pick b_min (real sky: both-transparent ≥50% only at |b|≥8-10°
  for d>2 kpc, ~75% at 14-16°).
- Estimator: symmetric |b|>=b_min cut + joint asymmetric-Laplace ML (z0, hN, hS) with per-star
  truncation |Z|>=d sin b_min (`disk_v2.fit_asym_laplace_truncated`). Separate per-hemisphere
  window fits run to the h bound for distant old tracers -> fake ratio 1.00.
- Thin+thick shape mismatch biases z0 by ~+22 pc -> quote ±25 pc systematic floor.
- Results (v091026 gold_age, b10 & b15 agree to R~11): young (<6 Gyr) mid-plane rises ~-80 pc
  (R=6.5) -> +100..+180 pc (R=10.5-11.5) in |phi|<30; 6-9 Gyr +30..+65 pc; 9-14 Gyr noise.
  hN/hS ~1 inside 10 kpc for all ages; young stars hN/hS 0.56-0.87 at R>=10.5 (b15 weaker,
  0.77-0.91): southern young disk thicker (cf. Uppal+24 southern flare). Old ~1.
  Per-phi slopes at fixed R are noise-dominated (consistent with 0) with |phi|<30 coverage.

## Age-|Z| coupling (P140 diagnostic, 2026-10-09) — CHECK BEFORE ANY AGE-SELECTED DISK RESULT
- R=7-8 kpc, [M/H]<-0.4 t3 giants: SH26 median age 6.4 Gyr at |Z|<0.15 -> 10.0-10.1 Gyr above
  0.8 kpc, with SMALLER sigma(log t) (0.17 -> 0.07) at similar G. Pile-up at 10.0-10.1 suggests the
  StarHorse spatial (thick-disk) age prior sets ages at high |Z|. An age>8 cut then selects by
  height: old/metal-poor gold profile peaks at |Z|~0.8 kpc, single-exp h = 1.4-5 kpc (meaningless).
  Explains P136 'old h 1.3-1.5 kpc'. P137/P138 age trends and P139 age splits are partly prior-
  driven until tested (e.g. ages vs APOGEE/asteroseismic, or prior-free age proxy).
- P140 = P76 lower row before/after (all converged vs gold_age). Gold young h(R7-8)=0.20 kpc
  [0.19,0.21] vs P76 0.14; gold [M/H] R-Z map shows thin metal-rich layer + flaring outward,
  no dwarf-dominated R=6-10 blob.

# (historical) Wave 1 notes

Session: 2026-08-16. User asked for thin/thick disk structure analysis;
workflow: research → written plan → explicit "go" → implement wave by wave,
pausing between waves. Wave 1 scope: P76 (scale heights), P77 (metallicity
decomp), P79 (per-star P_thick GMM). **STATUS: P76–P79 NOT implemented.**
`src/sh26/plots/_disk_helper.py` exists; validated for the parts below, but
has one known pending cleanup (MCMC walker-init clamping) and the
constrained subsample fits are NOT yet validated end-to-end on synthetic data.

## Data facts (200k cache probe)
- Converged (MISSING==False): 163,374 / 201,057 rows (~81%).
- met50, age50, dist50 → XGal/YGal/ZGal/RGal: **100% finite** on converged.
  met50 range −2.28…+0.56, median −0.21; (met84−met16) median 0.32.
- radial_velocity: **only 8.8% finite** (14.4k) → kinematics is a
  consistency check, never the headline.
- Proper motions: **not in the catalog** (Gaia DR3 join needed for full
  U,V,W / nbody-style kinematics).
- Red clump (4500<Teff<6200, 2<logg<3.5): 15.3k on 200k → ~3.8M on 50M
  (standard candles; typical studies use 1e4–1e5).

## Literature anchors (verified 2026-08-16)
- Vieira et al. 2023 (Galaxies 11, 77): Gaia DR3, sech² fits + kinematic
  fast/slow split: h_thin ≈ 280 pc, h_thick ≈ 800 pc; 2-comp fits break at
  |Z|>700 pc (halo term needed).
- Bp/Rp spectra series part IV (MNRAS 2025/26, RC + MCMC two-sech²):
  h_thin V-shaped in R (bar heating inside R<6.4 kpc); h_thick 0.45→0.75
  kpc from R=2.5→8 kpc.
- Khanna et al. 2025 (A&A 701): old all-sky disk via red clump.
- Recio-Blanco 2024: bimodality in mono-metallicity RC sequences.
- Park et al.: thin-vs-thick-vs-3-component (old-thick) debate → do the
  BIC 2-vs-3 test.
- ESA 2022/23: thick disk formed ~13 Gyr ago (age anchor).
- Paper state: `doc/main.tex` "Improved Milky Way density maps" subsections
  are skeletons (Sgr/MCs/Inner Galaxy empty, Discussion empty) → high value.

## THE thin/thick degeneracy (verified, with numbers)
A two-component exponential TOTAL |Z| profile does NOT uniquely fix
(h_t, h_T, f): a 1e10-count (noise-free) Poisson draw from a true
(300, 800, 0.8) kpc profile over |Z|<3.5 kpc has MLE (268, 682, 0.70),
2.5e8 log-lik ABOVE the truth; the MLE profile still beats the truth on
total counts even though it's 31% off at |Z|=3.5 (most counts live
|Z|<1.5). NEVER present "2-comp fit of the total profile = the scale
heights" as a result — it is an overclaim.

## Method (user-approved 2026-08-16): break the degeneracy with chemistry
- h_thin(R): fit young/metal-rich subsample (age50<5, met50>−0.3,
  thin-dominated) with h_T FIXED (nuisance, default 0.80 kpc); h_t free.
- h_thick(R): fit old/metal-poor subsample (age50>9, met50<−0.5, |Z|>0.5
  kpc, thick-dominated) with h_t FIXED to the annulus value above; h_T free.
- f(R) (thin fraction; BOTH exp terms equal 1 at z=0 so f/(1−f) IS the
  midplane number-density ratio): fit the FULL profile with both h FIXED; f free.
- Model: n(z) = f·exp(−|z|/h_t) + (1−f)·exp(−|z|/h_T). Exponential (not
  sech²): curvature at z=0, no flat-bottom degeneracy; local approx to the
  sech² used by nbody fits.
- Volume weighting: per-star weight 1/σ_plx; R-Jacobian is constant in Z
  within an annulus → absorbed by normalisation. Clip
  σ_plx ≤ 0.05·max(|Z|, 0.3) + 0.02.

## _disk_helper.py (src/sh26/plots/) — validated state
- `exp_profile`, `volume_weighted_profile`, `fit_exp_mcmc(zc, n, fix_ht=,
  fix_hT=)` (ALL kpc: h_min=0.02, h_max=3.0), `gmm_2comp_noisy(X, S)`
  (EM with per-star obs noise), `gmm_responsibilities` (fast E-step for
  applying a subsample-fit mixture to the full catalog).
- **Single-component fits VERIFIED**: pure Exp(0.3 kpc) profile from 1e6+
  stars recovers h=0.300 exactly (1-comp ML scan); Exp(0.8) → 0.770.
- 2-comp full-profile MCMC reproduces the degeneracy (269/682/0.70) —
  consistent with the likelihood surface.
- **PENDING CLEANUP**: the walker-init clamping loop in `fit_exp_mcmc`
  (around `pos = pos0 + spread*…`) is convoluted for the mixed
  free/fixed-parameter cases; simplify before trusting constrained runs.
  Constrained (fix_ht/fix_hT) path is NOT yet validated end-to-end.

## emcee 3.1.6 pitfalls (all hit this session)
- `EnsembleSampler(nwalkers, ndim, log_prob)` — NO `seed=` kwarg; `run_mcmc`
  has no `rng=` kwarg. Seed via `np.random.seed(seed)` before the run
  (emcee uses the global numpy state); use default_rng for init spread.
- **Default RedBlueMove FREEZES (acceptance 0.0) when any initial walker
  has −inf log_prob** (init outside prior). Fix: clamp every walker inside
  prior support at init. With clean inits, affine-invariant moves are fine
  (Stretch/DE/DESnooker all agree to 0.1%).
- Moves available: DEMove, DESnookerMove, GaussianMove, KDEMove, MHMove,
  Move, RedBlueMove, StretchMove, WalkMove — NO SliceMove.
- `sampler.acceptance_fraction` is a PROPERTY, not a method.

## Unit / API traps
- z in **kpc** everywhere; h-prior and likelihood sanity checks must use
  the same units — a leftover `h > 1.0` check (pc-scale on kpc data) turns
  every proposal into −inf → walkers freeze silently.
- numpy 2.4: `np.trapz` removed → `from numpy import trapezoid`.
- Synthetic exponential |Z|: z = ±x (equal-prob sign); **NOT** x·(2U−1) —
  that halves the magnitude (mean|2U−1|=0.5) and fabricates a false
  "2× fitter bias".

## Planned figures (Wave 1 — NOT built)
- P76 `disk_scale_heights`: per-annulus (R edges 1.5/4/7/12) N–|Z|
  volume-weighted + fit overlay; h_thin(R), h_thick(R) ±1σ (16–84); f(R);
  BIC 2-vs-3; local zoom ±1.5 kpc.
- P77 `disk_met_decomp`: [M/H] vs |Z| RC hexbin; per-|Z|-bin metallicity
  distributions; h fits for met>0 vs met<−0.3 (tests that OUR photometric
  [M/H] independently separates the components).
- P79 `disk_gmm_prob`: GMM on (age50, met50) with per-star Σ from
  (age16/84, met16/84) → P_thick per star; R–Z hexbin colored by mean
  P_thick; f_thick(R), f_thick(|Z|); P_thick vs |Z| with RV-subset cross-check.
