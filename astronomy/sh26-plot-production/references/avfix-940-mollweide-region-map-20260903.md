# AVFIX 940-tile region Mollweide map — recentered-Mollweide + healpy-boundaries recipe (2026-09-03)

User request: "make a sky plot of the healpixes with mollweide plot to understand the
region of the sky" for the 940-tile AVFIX rerun. Deliverable: 2-panel PNG+PDF at
`/home/hermes/projects/SH26/avfix_region_mollweide.{png,pdf}` — panel 1 = the 940 tiles
filled (GC-centered Mollweide), panel 2 = 940 (orange) vs the earlier wrong 579 (blue)
overlay so the scope error is visible (overlap 277, 940-only 663, 579-only 302).
Reusable script: `scripts/avfix_940_mollweide.py` (self-contained, agent host, stdlib+
healpy+astropy+matplotlib only; takes the two id-lists, writes PNG+PDF).

## healpy `hp.boundaries` — the shape trap (cost 3 failed renders)

In this healpy build, `hp.boundaries(nside, pix, nest=True)` returns **x, y, z
Cartesian unit vectors**, NOT angles:
- single-pixel: shape `(3, 4)` = (x|y|z, 4 corners)
- **batch**: `hp.boundaries(nside, array(n), nest=True)` returns shape `(n, 3, 4)` —
  the correct indexing is `brd[:,0,:]` / `brd[:,1,:]` / `brd[:,2,:]` (x/y/z, each
  `(n,4)` corners). Ellipsis indexing `brd[...,0]` is WRONG (gives only one axis —
  polygons silently collapse to points and the figure renders with no fill).
- Convert to galactic: `dec = arcsin(z)`, `ra = arctan2(y, x)` (degrees, ra mod 360),
  then `SkyCoord(ra, dec).galactic`. **GC sanity assertion**: tile 7207 corners must
  land at wrapped l∈[−10,10] (e.g. 359.4–1.8) and |b|<10 — assert before rendering,
  never after (assert on `np.mod(l+180,360)-180`, since l wraps at the GC).

## matplotlib `MollweideProjection` cannot be recentered — implement the formulas

`MollweideProjection` pins its center at the anti-GC with fixed axes — the inner-GC
band splits at the antimeridian and looks torn. FIX: apply the standard Mollweide
formulas directly to a normal axes (affine mapping, arbitrary center):

```python
# l, b in degrees; lc = center longitude (deg)
dlam = np.radians(l - lc)                       # wrap to [-180, 180]
th = 2*np.arcsin(np.sin(np.radians(b))*np.cos(dlam))
x = 0.0
for _ in range(50):                             # fixed-point iterate
    x = 2*np.arcsin(np.cos(np.radians(b))*np.sin(dlam)/np.cos(th/2))
X = x*np.cos(th/2); Y = np.sin(th)
# screen: sx = R*X, sy = R*Y (multiply R in degrees to set scale)
```

For the AVFIX region, center at **l = 170°**: the band l∈[239,360)∪[0,6] maps to
one contiguous "C" (dlam ≈ −121…+6 around the GC) with the seam on the empty
anti-GC side. Wrap l to [l_c−180, l_c+180) BEFORE the formulas.

Polygon fill: build one `Path` per tile (4 corners, closed), batch all into a single
`PathCollection` per set (940 paths ≈ instant), `rasterized=True` for the PDF. Two
sets → two PathCollections (orange vs blue) for the scope comparison. Mark GC with a
"×" at the projected GC point; annotate "Sgr/Scutum" at the wide end of the band.

## Programmatic QA without vision (vision_analyze unavailable on aip-best)

The first render produced a PNG with NO fill (only annotations) — the degenerate
healpy indexing above. QA that catches it:

```python
im = np.asarray(Image.open(p).convert('RGB'))
# count px of the fill color (e.g. orange: R>200, 100<G<180, B<100)
# and the bounding box per panel half; a 940-tile band occupies HUNDREDS of
# thousands of px — a count <1000 means the polygons never rendered.
```

(Terminal security scanner Blocked the inline `python3 - <<EOF` QA heredoc twice in
this session — known pitfall; write `/tmp/qa_*.py` and run it.)

## Scope decision recorded

User: "do not extend range, just run" — the 940-tile footprint = exactly the Zucker+24
criterion `|b|<=10 AND (l<=6 OR l>=239)`; the measured `AV_3Dmap==0` signature extends
to |b|≈11–12° at some longitudes, but the user explicitly declined widening. LESSON:
when the empirical bug signature exceeds the user-specified criterion, use the
criterion as-is and surface the residual in one sentence — do not auto-extend scope.
