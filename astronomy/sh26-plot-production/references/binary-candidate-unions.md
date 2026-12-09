# Broad binary candidate unions

Use P141 (`src/sh26/plots/p141_binary_candidates.py`, `scripts/run_p141_binaries_full.py`) for converged full-catalogue XY/CMD/Kiel/median-AV/median-met maps. Preserve exact int64 Gaia IDs; validate lookup against an independent pandas merge, including IDs above 2**53. Distinguish source counts from binary-system counts and confirmed binaries from heterogeneous candidates.

Build a provenance-tagged OR union from Gaia NSS four tables, eclipsing binaries, variability binary-related classes, DSC Combmod/Specmod binary probability, El-Badry R<0.1 pairs, SIMBAD classifications with Gaia DR3 IDs, and recomputed RUWE2. Record exact queries, count-query checks and hashes. Do not call this an exhaustive literature census. Report RUWE-only, external-only and overlapping counts because RUWE can dominate and is not confirmation.

Deduplicate identical solution rows by OR-ing evidence bits; quarantine source IDs whose plotted solutions conflict. Assert row conservation. Stream catalogue selection into a retained narrow Parquet cache and render only selected rows. For incremental catalogue additions, replace matching cached IDs with recomputed input rows rather than append them, or artificial duplicates result. Check source part identity before reusing cached rows.

VizieR TAP can fail while ASU VOTable works; verify QUERY_STATUS and actual row counts. Large SIMBAD ID queries can be partitioned into disjoint Gaia DR3 leading-digit prefixes, each verified against its own count query.

Keep overlapping per-evidence counts and an overlap matrix. Compute the latter from a histogram of evidence bit patterns rather than an Nsource-by-Nevidence matrix to bound memory. Existing P141 verification script and local findings live in analysis/p141_binaries/.
