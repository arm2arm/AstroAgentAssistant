# Proper-motion velocity transforms: contracts, audits and interpretation

## 1. Freeze input and executed helper contracts

Pin the catalogue, selection, helper source hash and velocity conventions before changing the transform. Inspect the helper body rather than trusting its docstring: a unit tangent basis `e_ra=(-sin(ra),cos(ra),0)` evaluated as `k*d*(pmra*e_ra + pmdec*e_dec)` consumes Gaia **mu_alpha-star** directly. Do not divide that input by cos(dec); that would introduce a second conversion. Raw coordinate-rate APIs such as `SphericalDifferential.d_lon` instead require `pmra/cos(dec)`.

Require finite sentinel-safe positions, distances, proper motions and uncertainties, and positive uncertainty denominators before applying S/N cuts. Derive each mask from the scientific selection rather than blanket-dropping finite negative measurements.

## 2. Trace frame algebra and units

- Galactic heliocentric axes form the Toomre basis: +x toward the Galactic centre is U, +y prograde is V, +z toward the north Galactic pole is W.
- If positions transform as `v_icrs = R_G2I @ v_gal`, velocities transform back as `v_gal = R_G2I.T @ v_icrs`. Verify orthogonality and orientation instead of applying the same matrix both ways.
- Use the ICRS tangent basis `e_dec=(-sin(dec)*cos(ra), -sin(dec)*sin(ra), cos(dec))` alongside the unit `e_ra` above. With distance in kpc and proper motion in mas/yr, the conversion factor is approximately 4.74047 km/s.
- Match solar-radius, rotation-curve and solar-motion conventions across geometry, analytic formula and independent reference. Apply identical subtractions to both sides of the audit; distinguish heliocentric velocities from peculiar velocities.
- When Astropy returns a differential with native units involving distance times angular rate, convert explicitly with `.to(u.km/u.s)` rather than multiplying its raw values by another hand conversion factor.

## 3. Validate independently before production

First test deterministic varied coordinates, nonzero proper motions, high latitudes and near-pole cases. Use an independent Astropy frame transformation, not a rewritten copy of the helper. `SkyCoord`'s `pm_ra_cosdec` takes Gaia mu_alpha-star; representation-level `d_lon` takes raw dRA. Do not infer the PM convention from pole/equator population medians: different Galactic populations confound that comparison.

A representation-based reference for heliocentric velocities is:

```python
import numpy as np
import astropy.units as u
from astropy.coordinates import (
    ICRS, Galactic, SphericalRepresentation,
    SphericalDifferential, CartesianRepresentation,
)

def reference_heliocentric(l, b, d, pmra, pmdec, rotation_icrs_to_gal):
    g = Galactic(l=l*u.deg, b=b*u.deg, distance=d*u.kpc)
    ic = g.transform_to(ICRS())
    sph = SphericalRepresentation(lon=ic.ra, lat=ic.dec, distance=g.distance)
    diff = SphericalDifferential(
        d_lon=(pmra/np.cos(ic.dec.to_value(u.rad)))*u.mas/u.yr,
        d_lat=pmdec*u.mas/u.yr,
        d_distance=0*u.km/u.s,
    )
    cart = ICRS(sph.with_differentials(diff)).represent_as(CartesianRepresentation)
    velocity = cart.differentials['s']
    vector = np.array([velocity.d_x.to_value(u.km/u.s),
                       velocity.d_y.to_value(u.km/u.s),
                       velocity.d_z.to_value(u.km/u.s)])
    return rotation_icrs_to_gal @ vector
```

Check physical magnitudes and array shapes before interpreting a maximum discrepancy. Keep the campaign's predeclared tolerance unchanged; for the native float32 P82 audit it is 0.005 km/s. Do not loosen it to conceal a frame/sign/convention failure. Follow the deterministic tests with a bounded-memory float64 reference over **every selected production row**; sampled smoke tests are not full-catalogue verification.

## 4. Preserve provenance and honest interpretation

Bind the exact output arrays, plots and audit receipts to the executed source hashes and pinned release. Read back hashes and reconcile selected, local and displayed-window populations separately. Verify actual allocated CPU/memory limits, not only requested SLURM resources.

When radial velocity is set to zero, label U/V/W outputs **transverse-only velocity proxies**, not full measured 3-D space velocities or independent thin/thick/halo membership. This is a modelling choice, not evidence that the catalogue lacks RV measurements. A projected V(R) zero crossing alone is not a rotation-curve measurement; geometry, solar subtraction and selection can shape the trend.

For P81 shared-distance populations, persisted profiles, supplemental joins and rendering interval semantics, follow [disk-profile/render QA](disk-profile-render-qa.md). Keep those population checks separate from the PM-transform audit.
