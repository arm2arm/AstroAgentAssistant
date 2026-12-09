# P80-only full-release audit isolation

When a coupled disk batch fails before P80, isolate P80 rather than rerunning or certifying unrelated figures.

- Extract the original nested `fig_p80` AST and the original read/geometry prefix; compare AST dumps with attributes omitted to establish that P80 scientific calculations and masks are unchanged. Compile only P80 and its helpers, not other nested figure functions.
- Project reads to `l,b,dist50,met50,radial_velocity,parallax_error_fabricius2021` plus the release's MISSING validity flag. Preserve all pinned tile stat checks, native float32 geometry, full row-count assertions, <=2 readers and <=2 prefetch tiles. Remove unused duplicate full-column allocations, not rows.
- Run in a fresh isolated output directory with hashed source snapshots, explicit transformations, runner hash and submission receipt. Refuse sampling environment variables and refuse pre-existing P80 aggregates; never reuse a RUNNING/incomplete batch receipt after a restart skipped existing aggregates.
- Match corrected projection R0=8.19 kpc to native RGal geometry. Preserve frozen historical comparison R0=8.2 kpc and disclose that its delta includes the radius mismatch as well as cos(b) and solar-sign repairs. The independent helper returns RV minus expected rotation, so recover expected rotation as RV minus helper output, not by subtracting RV twice. Retain <0.005 km/s tolerance.
- Extract only renderer helpers `_load,hexpanel,_save,render_p80`; exclude batch `main`, `FIGS` (which references excluded functions), and the `__main__` guard. Execute a renderer AST preflight before the long scan finishes.
- Keep numeric-pass, rendered/hash-verified, and visual approval separate. After completion fetch actual PNG/PDF/JSON/NPZ and numeric/render receipts, reconcile counts, independently compare hashes and inspect the PNG/PDF. Job submission or a compile-only renderer preflight is not a rendered result.
- Preserve canonical figures and shared manifests under explicit P80-only/no-promotion scope. Return exact job ID, live state and isolated paths if the full scan exceeds the agent lifetime; no watchers/crons when forbidden.
