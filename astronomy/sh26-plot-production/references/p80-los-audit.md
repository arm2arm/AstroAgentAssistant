# Disk-suite audit and standalone rendering

## Procedure

1. Pin release, expected rows/tiles, selections, source snapshots and hashes; keep scientific inputs read-only.
2. Give compatible figure families fresh output directories. AST-extract shared loader prefixes and requested nested definitions when monolithic scripts cannot run independently; record the executed AST and source hashes.
3. Test actual production calculations on deterministic synthetic coordinates, watch the regression fail, apply the minimal fix, then audit every selected production row. Synthetic inputs are diagnostics, never scientific figure data.
4. Write atomic per-figure numeric receipts before renders and output hashes. Independently reconstruct/audit cached aggregates before reuse: restarting a batch can reset RUNNING review while skipping cached NPZ, leaving unverified data.
5. Schedule supplements with SLURM `afterok`, not timed polling. Join whole selection counts to whole counts and local-bin sums to identical local-annulus populations. Respect user requests to stop watchers/crons.
6. Render from hashed aggregates via standalone functions, bypassing main entrypoints that require every sibling. Preserve originals and put presentation-only revisions in separate directories.
7. Reconcile independent cell conservation, native medians/MAD, source hashes and population counts; read back output hashes, then inspect every PNG/PDF panel. Valid dimensions or job exit zero do not prove visual completion.
8. Integrate only approved pages, reconcile campaign counts, and preserve canonical reports unless promotion is authorized.

## Physics gates

- Reconstruct rotation as `rv - vpec` when the helper returns `vpec = rv - vrot`. Test independence from supplied RV; adding RV creates a false discrepancy even with correct projection.
- Match solar radius across catalogue geometry, analytic formula and vector reference. Retain differing radii only in labelled historical comparators and disclose their contribution to deltas.
- Inspect executed PM helper algebra, not docstrings; see the Toomre reference for Gaia mu_alpha* and independent frames. Preserve physical tolerances rather than loosening them to pass.
- Validate photometry sentinels before bright cuts; missing negative magnitudes otherwise pass them.

## Rendering gates

- Check schemas against real receipts (`h_kpc` versus `h`); numerical success does not validate renderer field names.
- Convert percentile bounds to offsets only when the nominal value is bracketed. Otherwise plot bounds with `vlines` and the nominal point independently; never clip negative errors to manufacture agreement.
- Omit failed-fit fallback constants from measured trends and disclose unfitted annuli; preserve sparse selection counts.
- Explicitly normalize replacement hexbin arrays, use LogNorm for count layers, mask declared mincnt and label scales; empty-collection limits can hide real density.
- Label fractions per bin unless divided by bin width. Label inverse-uncertainty profiles as weighting, not volume correction.
- Keep counts/caveats outside data and legend regions; inspect after each revision.
- Test profile-saving predicates with actual container types: tuple/list comparisons silently discard populated profiles. Preserve profiles independently of fit success and verify rendered panels against receipts.

## Interpretation gates

- Disclose legacy signed-Z binning: clipping negative Z into a positive first bin is not a valid |Z| profile. Do not silently change scientific semantics in presentation-only revisions.
- Keep RV-only framing: LOS dispersion is not sigma_W or membership; one-sided hot cuts differ from absolute-velocity cuts; state absent RV-error deconvolution.
- P81 shared-distance comparisons are conditional consistency, not independent calibration. Apparent G depends on distance/extinction/selection; MAD is population spread, not median error.
- P82 with RV=0 is transverse-only, not full measured 3D velocity or independent membership.
- Treat age-grid stripes and age-height trends as conditional posterior diagnostics. Schematic age lines are not formation-time measurements or unique migration/two-infall evidence.
