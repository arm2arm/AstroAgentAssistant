# Distinct broad-RC density and sky-median audits

- Treat P36 and P83 as separate scientific selections: P36 uses strict 4500<Teff<6200, 2<logg<3.5 and 0<R<100 kpc, while P83 uses inclusive Teff/logg bounds, G<=17.5 and strict 0<l<250, -20<b<20 degrees. Neither is the narrow P67/P95/P96 RC selection.
- Verify P36's executed gridsize receipt, not its default SPEC. Preserve the full-finite-data CMD hex extent even when fixing displayed-window counts; filtering before estimating extent changes the lattice. Keep spatial-parent, finite-CMD and displayed-CMD counts separate.
- Preserve native float32 sky-offset arithmetic before P83 floor division. Independent searchsorted must consume the same rounded native offsets; promoting b before adding20 can move boundary rows.
- Preserve native even-midpoint arithmetic. Adding two middle float32 scalars can differ from first promoting both to float64. Compare partition, sorted scalar order statistics and the frozen helper over all cells and branches.
- Distinguish occupancy from finite values contributing to each median. Original min3 applies to occupancy, then each field drops nonfinite values. Title counts must reflect actual contributing stars. Independent branch min-count masks mean displayed ALL need not equal displayed True+False, although unmasked cell counts must add exactly.
- Bind the exact hash of inherited same-pin exhaustive evidence showing zero invalid G inputs before concluding a downstream sentinel guard changes no P36 grid extent. Do not describe inherited evidence as newly scanned.
- Share one bounded narrow-column read for compatible P36/P83 columns; retain only selected arrays for grids/medians. Validate original native derivations in every batch. This does not approve other median families.

SH26 reference: analysis/replot_v20261012/support/resume/broad_rc_batch.py, render_broad_rc_batch.py, approve_broad_rc_batch.py and tests. Use current exact-hash reviews; do not rerun completed scans for presentation changes.
