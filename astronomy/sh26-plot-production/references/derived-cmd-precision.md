# Derived CMD precision and sentinel audit

- Inspect executed loader casts: direct/chunked campaign loaders can retain float64 polynomial outputs while raw columns and distance modulus remain float32. Preserve native `5*log10(dist50[kpc])+10`; compare explicit nested Horner against frozen `_derive` bit-for-bit. `LazyCatalog.get` may add a float32 cast absent in campaign loaders.
- Do not substitute `photutils.GJ0` for inline loader G-J without checking its extinction law: temperature-dependent AJ differs from `0.789*AV50`.
- When frozen derived-colour code already rejects bad BP/RP, report existing exclusions, not a new sentinel-driven removal. Census observed and dereddened zeros separately; retain valid negatives. Validate G too, including native/promoted -9999.9.
- Common axes do not imply common hex areas: Matplotlib autoscales each branch grid without an explicit extent. Use common cells and actual ALL-hex count maximum; disclose binning/normalization revisions separately from selection changes.
- Share P01/P63/P111 arrays only after matching formulas, masks, arithmetic dtype, executed grid and extent. Preserve stable IDs despite intentionally duplicated scientific content.
- Preserve population-grid thresholds/finite masks and compare every old producer panel count. Negative AV excluded from originally nonnegative AV panels remains in other applicable panels.
- Archive prior candidate/review/page manifest before integration, verify prior figure hashes and source-page raster fidelity, and inspect findings pages for orphan continuations; a text-layout correction never requires another full data scan.
