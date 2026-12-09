# P113 — XY density across distance recipes + user box-selection conventions (2026-08-27)

Built from a screenshot of the user's draft 4-panel X–Y map ("feel free to
improve and make nicer") + explicit selection spec in the message.
Status (2026-08-27, final): code + 50M + 402M v220826 renders done for all
3 selections, then collapsed to ONE canonical figure (large, user choice) —
bundle 113 pages, committed (aef9f6c plot+range fix, 21c424d renders,
f175e2e canonical=large, 0f1fff1 SESSION_STATE).

## User's box-selection spec (authoritative for Galactic XY map figures)

Selections applied on the SH26 solution (dist50 → XGal/YGal/ZGal), each
with a fixed hexbin extent + xlim/ylim:

| name    | selection (SH26 coords)              | xy_range [xlo, xhi, ylo, yhi] |
|---------|--------------------------------------|-------------------------------|
| large   | \|ZGal\| < 50 kpc                     | [−50, 50, −50, 50]            |
| medium  | \|ZGal\| < 5 kpc                       | [−20, 0, −10, 10] (X asymmetric, as given — kept) |
| inner   | \|ZGal\| < 3, \|YGal\| < 3.5, \|XGal\| < 5 | [−5, 5, −3.5, 3.5] |

**User correction (2026-08-27):** the first draft used a padded inner range
[−6,6]×[−4.5,4.5]; user said "wrong ranges" — axis range = the selection cut
EXACTLY, no padding. Apply this rule to any future XY-map variant.

**Canonical variant (user decision, 2026-08-27): `large`.** All 3 selections
were rendered for review, then the user asked for exactly ONE P113 in the
bundle and picked `large`. inner/medium files removed from paper/figures;
`large` renamed to the standard `sh26_p113_xygal_4recipes.{pdf,png,json}`;
SPEC default param changed to `selection="large"` (so re-runs reproduce the
canonical file); bundle back to one P113 page (113 pp). Commits: aef9f6c
plot+range fix, 21c424d renders, f175e2e canonical=large.

402M v220826 results (nnewl3, pyarrow-direct, single 46 s read + 3 makes,
fingerprint aef9f6c clean): inner n=26,130,224 (86 s), medium n=325,532,632
(~250 s), large n=327,475,210 (302 s) — total 768 s. Note `large` looks
visually dilute (thin disk in a 100×100 kpc box) — expected, not a defect.

Exposure: `params={"selection": "large"}` (canonical default) +
`--param p113.selection=inner|medium|large` for the other variants.
Inner box on 50M: ~3.25M stars (converged).

## 4-recipe X–Y comparison design (P113)

4 distance estimates, each propagated through the SAME (l, b) to its own
Galactic XY:

| suffix   | column                | unit note              | label                        |
|----------|-----------------------|------------------------|------------------------------|
| bj21     | `r_med_geo_bj21`      | **parsecs → ×0.001**   | "Bailer-Jones recipe"        |
| weiler   | `dist50_weiler_w25`   | kpc                    | "Weiler 2025 formula"        |
| sh21     | `dist50_sh21`         | kpc                    | "StarHorse (Anders+2022)"    |
| new      | `dist50`              | kpc                    | "New StarHorse (Anders+in prep.)" |

`XGal = -RSUN_KPC + d·cos b·cos l`, `YGal = d·cos b·sin l`
(RSUN_KPC = 8.19, from `sh26.columns` — same as the derived XGal/YGal).

Fair-comparison convention: ONE star set (selected on SH26 coords) for all
4 panels; only the distance recipe differs; per-panel finite-mask drops the
per-recipe unmatched rows (n in box + % of selection in each title).
Per-panel LogNorm colorbar (standard SH26 density convention — relative
structure, not absolute counts). Hexbin 512 (user rule), viridis.
Replaces the user's draft scatter+KDE with hexbin density (house style).

## Notes / gotchas

- All 4 recipe columns exist in BOTH the 50M local sample and the 402M
  vintages — no vintage routing needed (unlike ruwe2).
- `make()` guard: skip when <10 rows in the selection (fixture has ~11 in
  inner; the 2000-row v250826 fixture must still render for the lazy smoke test).
- Draft-code labels the user gave: suffixes `["_abj","_weiler","_A2022","_new"]`,
  labels as in the table above — keep those names in any follow-up panels.
- vision_analyze was 100% broken on the aip-best model this session
  ("At most 0 image(s) may be provided") — the user's screenshot could not
  be read; worked from the message text alone. Programmatic QA per the
  SKILL.md QA pattern was the only image check available.
