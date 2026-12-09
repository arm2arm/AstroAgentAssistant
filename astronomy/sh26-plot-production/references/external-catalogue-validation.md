# External-catalogue validation and compact-population distance diagnostics

Class task: test SH26 distance, metallicity, mass or age against external
catalogues, or develop a new paper analysis from such comparisons.

Before acquiring data, inspect the current manuscript, findings ledger, live
figure registry and actual combined PDF. Freeze the scientific questions,
comparison quantities, intended control samples and deliverable figure list;
reserve new IDs without replacing earlier plots. Distinguish completed analyses
from proposed tests and preserve the existing full book as a hash-pinned input.

1. **Fetch the catalogue slim** via VizieR TAP
   (`https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync`, `FORMAT=csv`,
   `MAXREC=2000000`). Find the table name with
   `SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%<bibcode part>%'`
   (names look like `J/MNRAS/506/2269/catalog`, quote with double quotes in ADQL;
   guessing `table1` fails). If `TAP_SCHEMA.columns` is empty, retrieve a
   `SELECT TOP 3 *` schema probe and the catalogue ReadMe; do not interpret an
   empty metadata query as an empty catalogue. Select only needed columns and
   preserve documented quality flags. Verify downloaded totals against a count
   query or published table size, inspect truncation/status indicators, and save
   queries, source documentation and checksums before analysing outcomes.
2. **Pre-join once** on an available analysis node: enumerate the actual input
   parts and stream narrow Arrow batches with bounded threads. For multiple
   benchmarks, union their exact unique source IDs before the scan rather than
   rereading the full catalogue for every figure. Use `np.searchsorted` on a
   strictly sorted int64 lookup and reject float-typed IDs before conversion.
   Test adjacent IDs above `2**53`, empty lookups, null flags and duplicates
   split across parts; cross-check membership with an independent hash/merge
   method. Retain matched non-converged rows until convergence-selection
   accounting is complete. Preserve originating part/batch/row provenance.
   On explicitly non-null NumPy int64 keys, quarantine every row of a repeated
   SH26 ID (`duplicated(keep=False)`) before applying convergence cuts unless a
   documented provenance rule resolves it; blind `drop_duplicates` can choose
   conflicting solutions. Quarantine an external ID associated with conflicting
   coordinates rather than choosing its smallest record number or best-quality
   row; reproducible tie-breaking does not establish a correct association.
   Report excluded rows and distinct IDs separately, then enforce one-to-one
   star joins or explicitly validated one-to-many pair/member joins.
   Keep `MISSING`, nullable `SHBOOST`, `nummodels` and posterior quantiles in
   the retained Parquet. Reconcile ALL = TRUE + FALSE + NULL at every count
   stage; null SHBOOST contributes to ALL only. Record input size/mtime
   stability, schema/code hashes and output checksums; size/mtime stability
   is not a claim that every input byte was hash-verified.
3. **Plot modules read the joined parquet** (SPEC `columns=["source_id"]`,
   `quality_cuts=False`, data path in `params`), run through a tiny driver
   `make(None, ctx)` with a `PlotContext`) — no 402M read. Titles must embed
   `n = ...` so `ctx.save` does not append a duplicate count. Bind sidecar paths
   and hashes to the input actually consumed. If a renderer is intentionally
   frozen to one verified cache, reject alternate `joined_path` overrides before
   reading/rendering rather than emitting the default cache's provenance for
   different data; add a regression test for this refusal.
4. QA: downscale PNG with ImageMagick `convert -resize 1500x1500` for vision;
   long per-panel titles overlap in 5-column grids — keep titles to
   `med X lit Y (n = N)` and put the object name in the row label.

## Exact nullable-ID ingestion and denominator preservation

1. Verify the source column is stored as Arrow int64 and read it without a float intermediate. Use `pq.read_table(path).to_pandas(types_mapper=pd.ArrowDtype)` or pandas' `dtype_backend='pyarrow'`.
2. Filter null and documented invalid IDs first, then assign `frame['source_id'] = frame.source_id.to_numpy(dtype=np.int64)` on the valid subset before deduplication, hashing or joining. Nullable Arrow Series operations can otherwise coerce keys through float64; distinct large IDs may be reported as duplicates even when scalar inspection shows exact integers.
3. Check a synthetic fixture containing two distinct large IDs that round to the same float64, one null and a genuinely repeated ID. Require exact retained values and duplicate counts. Check the real count against the independently verified source-table ID count before scanning SH26. Reread original integer data after any float conversion; casting rounded values back cannot restore identity.
4. Retain the raw table and exceptional rows. Quarantine a conflicting-ID group as a whole; if a separately justified repeat-observation rule chooses a representative, attach it by the original catalogue record ID, not source-ID membership, which reintroduces the discarded rows.
5. Left-join the complete unique external population with `validate='one_to_one'` and an indicator. Distinguish absent-from-SH26, quarantined duplicate, nonconverged, missing convergence flag and converged outcomes. Reconcile their sum to the external denominator; an inner join alone hides both matching and convergence selection.

## Dependency-aware spectroscopic and seismic comparisons

1. **Bind physical definitions.** Read the actual metadata and producing model→posterior→writer chain. Confirm Gyr versus log years and current versus initial mass; the presence of both model fields is not proof of the output binding. Keep SH26 met50 and reference [Fe/H] distinct; an alpha/Mg conversion is an explicit sensitivity calculation, not observed total metallicity.
2. **Audit dependence before claiming validation.** Separate shared observations, training stars, training labels and stellar-model/calibration families. SHBoost's main targets are Q23 StarHorse posteriors, including GALAH DR3/APOGEE DR17, and its features include Gaia position/parallax/PM and infrared photometry. A new release or absence from one parent survey does not establish holdout. Without an exact label-specific training audit, keep overlap unknown and call the result external-catalogue agreement. New seismic observables can still test familiar stars without constituting an entirely held-out experiment.
3. **Freeze masks before outcomes.** Use documented benchmark quality recommendations and reference-defined stellar regimes; retain baseline and stricter sensitivity samples. Report ALL/TRUE/FALSE with NULL separate. Compare branches within common observed magnitude, colour, astrometric-quality and reference-regime support; disclose unsupported stars and effective sample size for weighted comparisons.
4. **Measure paired improvement.** On SHBOOST=True stars with valid input, posterior and reference, compute `abs(posterior-reference) - abs(input-reference)` per star; negative means improved agreement. Use identical masks, explicit ties and a paired bootstrap or appropriate field-block bootstrap. A stored input column does not prove it was consumed, posterior-input agreement is not predictive improvement, and branch differences are not causal ablations.
5. **Report errors with their assumptions.** Give median offset, quantile spread, robust scatter, interval width, outlier rate and denominator together. Exclude missing/nonpositive reference errors only from error-normalized diagnostics, not silently from raw residual tests. Label q16/q84 quadrature pulls and benchmark-point interval containment as approximate diagnostics; shared-error covariance, shrinkage and systematic offsets preclude interpreting them as exact posterior calibration.
6. **Separate findings from mechanisms.** Preserve negative results and domain restrictions. Do not turn a visual feature or survey-selected trend into an intrinsic Galactic gradient or discovery without controls; a controlled inference rerun is required to isolate a prior or code mechanism.

### GALAH DR4 acquisition and interpretation

- Use the official allstar catalogue for star-level comparisons; retrieve the schema and ReadMe for `J/other/PASA/42.51/allstar`, preserve original `GALAH`/record identifiers, and verify complete responses with COUNT/record coverage and QUERY_STATUS. Keep raw flags and errors even when not used in the primary mask.
- Use `flag_sp == 0` and `snr_px_ccd3 > 30` as the release-recommended stellar-parameter baseline, with the relevant element flag for an abundance. Do not use `flag_fe_h`: the release documents its incorrect local-subgrid detection threshold.
- Treat allstar logg as Gaia/2MASS/isochrone constrained, not purely spectroscopic; its ancillary distance, mass and age are not independent ground truth for SH26.
- Do not invent a global `alpha_fe`: this schema supplies individual elemental abundances, not a native global alpha measurement. Label any Mg or multi-element proxy, propagate its selection losses, and keep native-versus-converted comparisons on the same stars.
- Sources: https://arxiv.org/html/2409.19858v2 ; https://www.galah-survey.org/dr4/using_the_data ; https://cdsarc.cds.unistra.fr/ftp/J/other/PASA/42.51/ReadMe .

### APOKASC-3 acquisition and interpretation

- Use recommended Table 4 (`J/ApJS/276/69/table4`) as the baseline and retain alternative-model tables for sensitivity tests. Parse published Gaia DR3 IDs directly as integers. Compare publisher/CDS row counts and availability masks; if the abstract's full-property count differs from verified tables, report the discrepancy instead of forcing agreement.
- Validate seismic state/logg first, current mass next, and model-dependent age last. Require `EvolSrc == 'Seis'` for a seismic state, exact `CatTab == 'Gold'` rather than prefix matching, and separate lower RGB, RC and luminous/ambiguous phases. Do not pool RGB_AGB or RC/RGB age hypotheses.
- Use supplied `loggSeis` with its documented convention: it omits the Gaia-radius f_numax correction. Do not reconstruct it from corrected mass/radius, whose calibration differs. Corrected masses/radii share Gaia calibration; seismic Teff/composition and inferred ages also share spectroscopic/model assumptions.
- Preserve signed lower age-error offsets and form `[age + lower_offset, age + upper_offset]`. Do not reinterpret unusually large published uncertainties as missing sentinels unless the ReadMe defines them that way. Treat alternative model ages and RC mass-loss prescriptions as systematic sensitivity tests, not independent clocks.
- Sources: https://arxiv.org/html/2410.00102 ; https://cdsarc.cds.unistra.fr/ftp/J/ApJS/276/69/ReadMe .

## Wide binaries (El-Badry+21, BinType MSMS)

- Highest purity = small `R` (chance-alignment). R<0.01 keeps ~774k of 1.41M MSMS
  pairs; ~53 % of R<0.01 pairs have both stars converged in SH26.
- Per quantity: star1-vs-star2 hexbin + 1:1, difference vs pair mean with running
  median/16/84, pull histogram vs N(0,1). Pull = (q1-q2)/sqrt(s1^2+s2^2) with
  s=(q84-q16)/2; distance difference as fraction of the mean; age as log10.
  Overlay the Gaia parallax pull as an astrometric control on the distance row.
- Companion plot: robust sigma (1.4826 MAD) of difference and of pull vs Gmag of
  the fainter star, split by SHBOOST of the pair, with predicted sqrt(s1^2+s2^2).
- Caveat to print: true pairs differ slightly in [M/H] and age, so observed scatter
  is an upper limit on the pipeline error.
- First result on v091026 (R<0.01, 411,620 pairs): distance scatter 3.7 % (pull
  1.15, errors underestimated for G>15), [M/H] 0.15 dex (pull 1.13; bright
  overestimated, faint underestimated), log age 0.22 dex (pull 0.63 — age errors
  overestimated, posteriors prior-dominated).

## Open clusters (Kallimanis+26, J/A+A/713/A82)

- Members with `ClDetRate > 0.95`; cluster rows need >= 10 converged SH26 members.
  Literature distance = 10**(DMmed/5+1)/1000 kpc, age = logAmed [log yr].
  Names match between tableg1/tableg2 after stripping; one cluster (NGC_2506) is
  in the member table but not in the parameter table — drop it from comparisons
  and show "lit n/a" in CMD titles.
- Cluster-level plot: SH26 member median vs literature with x error bars = lit
  16/84, y error bars = member 16/84 spread (light) and standard error of the median
  (dark, 1.2533*rsigma/sqrt(N)); residual row with median offset, robust scatter and
  the 4 worst clusters labelled.
- CMD grids: observed Gaia G vs BP-RP from the member table, one row per cluster
  (richest first, 6 per figure), columns colour-coded by SH26 age/[M/H]/dist/AV/mass
  with per-panel 2-98 % colour range.
- First result (286 clusters): distance -1 % (scatter 5.5 %), A_V -0.05 mag, [M/H]
  -0.13 dex (SH26 compressed toward ~-0.1), log age +0.56 dex (SH26 ages saturate
  near 1e9.5 yr, young clusters badly overestimated).

### Same-star SH26 versus SH21 distance/extinction tests

- Inspect the actual cached schema before promising a paired extinction comparison: mass/age or earlier cluster extracts may include SH26 `AV50` and SH21 distances but omit `av50_sh21`. Refresh only the needed exact-ID columns from the current catalogue; retain duplicate quarantine and the complete external left-join denominator rather than reusing an arbitrary keep-last duplicate rule.
- Freeze a common-star mask for each claimed comparison before calculating results. When presenting distance and extinction as one joint test, use the intersection of usable reference and both-release fields, or explicitly explain distinct denominators. Preserve finite negative posterior A_V; missing-input sentinels are not physical cuts.
- Compute each star's paired change `abs(SH26-reference)-abs(SH21-reference)` before summarizing. Report its mean and median separately from the difference of marginal median absolute residuals; these are different estimands. Show signed bias alongside absolute loss and scatter, because aggregate agreement can improve while the zero point worsens.
- For cluster references, report both star-weighted paired absolute-loss changes and equally weighted cluster-median residual tests, with cluster-block bootstrap intervals. Resample whole clusters with the same multiplicities for both releases; label these intervals as conditional sampling uncertainty, not total error including shared calibration or reference systematics. A gain driven by rich clusters or marginal memberships can disappear under equal-cluster weighting or a tighter external membership threshold; include those negative sensitivity results. Define membership sensitivities without inspecting individual residuals and avoid extrapolating a selected cluster result to the full catalogue.
- Native quantities labelled A_V are not automatically law-harmonized truth. Verify R_V, extinction law and monochromatic/band-integrated definitions for every source; if the accessible metadata does not resolve them, preserve a clearly labelled native-A_V consistency diagnostic and explicitly block independent-accuracy claims rather than inventing an E(B-V) conversion.

## Compact-population distance rays

### 1. Pin geometry and extract in bounded passes

Read the screenshot, parent plotting code and provenance sidecar. Record the
actual catalogue path, part manifest, convergence mask, coordinate convention,
binning and displayed limits. For the SH26 frame use degrees converted to radians:
`X=-8.19+d*cos(b)*cos(l)`, `Y=d*cos(b)*sin(l)`, `Z=d*sin(b)` (kpc).
Reproduce the parent counts before diagnosing a selected polygon. Project each
reference population at its external distance: if that point lies outside the
plot window, the visually selected distance distribution is truncated by design.

Stream a first pass with
`ParquetFile(part).iter_batches(batch_size=65536, columns=cols, use_threads=False)`
using `source_id,l,b,dist50,MISSING`. Accumulate maps/counts and retain coarse
aperture rows with part provenance; persist each stage before the next scan.
Use `pa.set_cpu_count(1)`, `pa.set_io_thread_count(1)` and single-thread BLAS for
bounded scans on shared hosts. Scan selected IDs for diagnostic columns only in
a second pass; avoid loading every column of the full catalogue. Guard process
entry points so worker startup cannot repeat the top-level scan.

Apply the duplicate quarantine above before joining diagnostic columns. Enforce
unique source IDs in source tables and unique `(source_id,target,region)` keys in
membership tables; the same star may legitimately belong to several apertures.

### 2. Establish an independent membership test

Extract an angular target cone and two nearby off-target cones without any SH26
distance cut. Use equal areas or exact spherical-cap normalization: cap area is
proportional to `1-cos(R)`. For a central half-radius aperture compared to two
full-radius controls, multiply pooled controls by
`(1-cos(R/2))/(2*(1-cos(R)))`; do not hard-code a flat-sky factor.

Estimate coherent proper motion from central-minus-control density or independent
membership data, not from stars already selected at the expected SH26 distance.
Combine sky/PM with apparent G versus BP-RP where useful. Compare controls within
shared apparent-CMD cells (e.g. 0.25-mag G and 0.2-mag color bins), and disclose
excluded non-shared cells. Call these candidates, not confirmed members.

Read reference table documentation before parsing distances or errors. Assert
several well-known distance anchors and units before running the full analysis;
a plausible-looking neighbouring numeric field can silently corrupt all ratios.
Retain reference source and uncertainty; older cluster compilations are screening
references, not sufficient precision-calibration evidence.

### 3. Diagnose and test sensitivity

Keep corrected parallax and uncertainty, PM/errors, RUWE, G/BP/RP, distance
16/50/84, teff/logg/met/extinction, solution flags and SHBOOST. SH26 diagnostic
fields include `parallax_lindegren2021`, `parallax_error_fabricius2021`, and
`phot_g_mean_mag_march2021`. Verify units: SH21 and Weiler distances are kpc;
BJ21 distances are pc and require multiplication by 0.001.

Sanitize documented floating sentinels (for these diagnostic columns,
values <=-9990) to NaN before summaries. Quality bounds must also require
positive quantities, e.g. `0<ruwe<1.4` and `0<pmra_error,pmdec_error<0.2`;
negative sentinels otherwise pass upper-bound-only cuts. Never apply sentinel
conversion to source IDs. `SHBOOST=False` does not mean non-convergence;
use `MISSING==False` to identify converged catalogue rows.

Produce linked sky/XY, PM, apparent CMD, distance, parallax-SNR, posterior-width,
Kiel and comparison-solution plots. Tabulate baseline, tighter PM, tighter
PM+astrometric quality, and central-aperture selections with denominators and
control expectations. A screening convention is under-distance `<0.5*d_ref`
and over-distance `>2*d_ref`; label these thresholds explicitly, not as a
physical definition of failure. Quote candidate purity limitations alongside
fractions, especially for outward tails that collapse under tighter cuts.

A nearby high-logg versus distant low-logg split in an old giant population is
evidence for differing inferred luminosity branches, not proof of the responsible
prior or code defect. In young populations real dwarfs exist. Weak/negative
parallaxes cannot independently validate either branch. Check whether any proposed
known bug's empirical footprint covers the target before invoking it. Require
controlled input/prior/model ablations and posterior inspection to establish a
mechanism; do not cosmetically rescale stars to erase a ray.

### 4. Extend the screen without claiming a complete census

Combine known-object apertures with HEALPix maps of all converged stars and
several distance thresholds. A working exploratory screen uses nside=64 NESTED,
`|b|>15 deg`, at least 30 stars beyond 20 kpc, neighbour-median contrast >2 with
+1 pseudocounts, and 3-degree nonmaximum suppression. Record these heuristic
choices, check sensitivity and distinguish angular associations from membership.
An unmatched peak is not a new population; a limited reference list is incomplete.

For multi-panel Mollweide maps create explicit projection axes with constrained
layout and axis-owned colorbars; rasterize pcolormesh. Inspect the final PNG after
any PDF regeneration for cropped labels, unused canvas or overlapping colorbars.

### 5. Package evidence rather than only conclusions

Provide numbered figures combined into a PDF, compact CSV plus exact-ID Parquet,
selection definitions, reference metadata, machine-readable statistics, scripts
and README reproduction order. Include source IDs, sky coordinates, selection
flags, distances/intervals, PM, photometry, logg and quality in the compact table.
Validate the full part/row totals, selection reconstruction, uniqueness, per-target
counts, PDF pages, image readability and local/remote SHA-256 agreement. For a
complete archive, include all diagnostic stages and exclude failed downloads;
verify archive CRC. Distinguish a completed observational diagnosis from an
unperformed controlled inference rerun in the final report.
