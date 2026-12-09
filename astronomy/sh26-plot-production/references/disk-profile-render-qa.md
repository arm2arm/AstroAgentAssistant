# Disk-profile receipt and rendering QA

- Compare tuple annulus keys against `tuple(annuli[0])`, not a list. Check persisted profile arrays against profiled counts; valid fit receipts do not prove persistence. Save surviving profiles before fit-eligibility branching and explicitly label zero-survival selections.
- Distinguish selected, local-annulus and profiled populations after uncertainty cuts. Preserve sparse/unfitted counts. Verify supplement joins against matching populations, not full populations against local sums.
- Keep immutable supplement receipts bound to original primary SHA. Reuse with a new dependency receipt proving unchanged selections, G-tip, local counts and release; never relabel old primary hashes.
- Interpret fit error fields as bootstrap percentile endpoints, not magnitudes. Draw independent endpoint bars if the nominal fit lies outside the interval; do not clip negative offsets or invent symmetric errors. Omit unfitted fallback values from measurement plots.
- Inspect executed helper algebra rather than trusting documentation. The frozen Toomre helper consumes Gaia mu_alpha-star directly; extra cos(dec) division is wrong. Compare independently frame-transformed velocities for every selected row with strict tolerance and chunked float64 references.
- Label RV=0 outputs transverse-only, not full 3D velocities. Shared-distance candle comparisons are conditional consistency, not independent calibration. Apparent-G versus Teff is not an absolute-magnitude CMD.
- Set LogNorm and mincnt explicitly when filling hexbin artists from precomputed counts; empty initial artists otherwise give nearly invisible count layers. Space adjacent twin-axis labels adequately.
- Put selected/full/displayed counts and caveats on pages, not only JSON. Do not infer migration/two-infall uniquely from posterior age-grid structure, or show unfitted default heights as measurements.
- Preserve frozen signed-Z digitize/clip profile definitions when reproducing specifications, but disclose lower-disk accumulation in bin zero. Changing this scientific definition requires a separate scope decision, not a cosmetic rerender.
