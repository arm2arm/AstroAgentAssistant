# Current Kallimanis cluster diagnostics P132-P134

Reuse the hash-verified complete current-reference join; do not repeat the release scan. Bind recovery REVIEW, MEMBERSHIP_REVIEW, joined Parquet, reference CSVs and release pin. Preserve int64 IDs through both readers. Campaign implementation: `analysis/replot_v20261012/support/resume/cluster_batch.py`; gate: `approve_cluster_batch.py`.

Separate all-reference, reference high-rate, selected-current and fitted-reference coverage. A cluster can have members but no fitted-parameter row: retain it in ranked CMDs with literature n/a and explain its comparison omission. Rank by selected current membership, not historical counts; the top12 are a declared design, not random sampling.

These CMDs use directly published tableg2 `BP-RP` and `Gmag`, not release BP/RP subtraction. Validate reference null/sentinel handling without substituting release photometry or claiming unavailable constituent QA. Preserve genuine negatives/zeros. Audit every panel's exact IDs, plotted x/y positions, parameter colours and 2/98 percentile limits; colour saturation is not removal.

Independently check every cluster median,16/84 percentile,MAD approximate median error and DM conversion using sorted scalar interpolation. Age Gyr -> log10(age*1e9) yr; DM -> kpc 10**((DM-10)/5). Label met50 as stored. Shared-input/model agreement is conditional, not independent validation. Member spread and asymptotic errors are not calibrated uncertainties.

Integrate approvals after recovery overlays. Preserve old receipts but visibly mark old pending statements historical in the report. Add the batch to reconciliation, builder and finalization; extend explicit approved-ID integration tests without weakening prior source-hash retention. Existing full-frame RC precision tests require importable numexpr, not only compute.use_numexpr=True: restore a missing optional package rather than relaxing scientific masks.
