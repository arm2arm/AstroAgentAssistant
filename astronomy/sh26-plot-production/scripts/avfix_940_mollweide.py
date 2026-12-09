#!/usr/bin/env python3
"""Mollweide region map for the AVFIX 940-tile rerun (GC-centered, no antimeridian split).

Usage:  python3 avfix_940_mollweide.py <ids_940.txt> [ids_579.txt] <out_prefix>

Panel 1: 940-tile band filled (the actual rerun region).
Panel 2: 940 (orange) vs earlier wrong 579 (blue) scope comparison, if list given.
Self-contained: numpy, healpy, astropy, matplotlib. No SH26 repo imports.
"""
import sys
import numpy as np
import healpy as hp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.collections import PathCollection
from astropy.coordinates import SkyCoord

NS = 32
L_CENTER = 170.0  # seam at anti-GC side; band l in [239,360)U[0,6] becomes one blob
R_DEG = 100.0     # screen scale (degree-units of Mollweide X/Y)


def wrap_to_center(l, lc=L_CENTER):
    """Wrap l so it lies in [lc-180, lc+180)."""
    return (l - lc + 180.0) % 360.0 + lc - 180.0


def mollweide_xy(l, b):
    """Standard Mollweide formulas (affine), center at l=L_CENTER. Inputs degrees."""
    lw = wrap_to_center(l)
    dlam = np.radians(lw - L_CENTER)
    b_ = np.radians(b)
    th = 2 * np.arcsin(np.sin(b_) * np.cos(dlam))
    x = 0.0
    for _ in range(50):
        x = 2 * np.arcsin(np.cos(b_) * np.sin(dlam) / np.cos(th / 2))
    return (x * np.cos(th / 2)) * R_DEG, np.sin(th) * R_DEG


def tile_corners(nside, pix):
    """hp.boundaries returns (n,3,4) = x,y,z unit vectors x 4 corners. Convert to l,b deg."""
    brd = hp.boundaries(nside, pix, nest=True)          # (n,3,4)
    x, y, z = brd[:, 0, :], brd[:, 1, :], brd[:, 2, :]
    dec = np.degrees(np.arcsin(z))
    ra = np.mod(np.degrees(np.arctan2(y, x)), 360.0)
    g = SkyCoord(ra=ra, dec=dec, unit="deg", frame="icrs").galactic
    l, b = g.l.deg, g.b.deg
    # GC sanity: assert before rendering, never after
    if 7207 in pix:
        i = list(pix).index(7207)
        lw = np.mod(l[i] + 180, 360) - 180
        assert np.all(np.abs(lw) < 10) and np.all(np.abs(b[i]) < 10), \
            f"GC tile 7207 check failed: l={lw}, b={b[i]}"
    return l, b


def fill_tiles(ax, pix, facecolor, edgecolor="none", alpha=1.0):
    l, b = tile_corners(NS, np.asarray(pix))
    lw = wrap_to_center(l)                                  # (n,4) corners
    xs, ys = mollweide_xy(lw, b)                            # (n,4) each
    paths = [Path(np.column_stack([xs[i], ys[i]])) for i in range(len(pix))]
    ax.add_collection(PathCollection(paths, facecolors=facecolor,
                                       edgecolors=edgecolor, alpha=alpha,
                                       rasterized=True))


def gc_point(ax):
    gx, gy = mollweide_xy(0.0, 0.0)
    ax.plot(gx, gy, "kx", ms=12, mew=2, zorder=5)
    ax.annotate("GC", (gx, gy), textcoords="offset points",
                xytext=(10, 8), fontsize=11, fontweight="bold")


def style_ax(ax, title):
    ax.set_xlim(-R_DEG * 3.2, R_DEG * 3.2)
    ax.set_ylim(-R_DEG * 1.7, R_DEG * 1.7)
    ax.set_aspect("equal")
    ax.grid(True, ls=":", alpha=0.4)
    # l ticks: convert a few longitudes to screen x (at b=0)
    for lt in range(-150, 160, 30):
        tx, _ = mollweide_xy(wrap_to_center(lt), 0.0)
        ax.text(tx, -R_DEG * 1.62, f"{lt}", ha="center", fontsize=8, color="0.4")
    ax.set_xlabel(f"Galactic longitude (center l = {L_CENTER:.0f}")")
    ax.set_ylabel("Galactic latitude")
    ax.set_title(title)


def main():
    ids940 = np.array([int(x) for x in open(sys.argv[1]) if x.strip()])
    out = sys.argv[3]
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.8))
    n = len(ids940)
    a1 = axes[0]
    fill_tiles(a1, ids940, "tab:orange")
    gc_point(a1)
    a1.annotate("Sgr/Scutum", mollweide_xy(wrap_to_center(290), 6),
                textcoords="offset points", xytext=(0, 14),
                ha="center", fontsize=10, color="k")
    style_ax(a1, f"AVFIX rerun region — {n:,} nside-32 tiles (Zucker+24 criterion)")
    a2 = axes[1]
    if len(sys.argv) > 4:
        ids579 = np.array([int(x) for x in open(sys.argv[4]) if x.strip()])
        fill_tiles(a2, ids579, "tab:blue", alpha=0.75)
        ov = len(np.intersect1d(ids940, ids579))
        a2.annotate(f"overlap {ov}", (0, R_DEG * 1.55), ha="center", fontsize=10)
    fill_tiles(a2, ids940, "tab:orange", alpha=0.85)
    gc_point(a2)
    style_ax(a2, "940 (orange) vs earlier 579 (blue) — scope correction")
    fig.tight_layout()
    fig.savefig(out + ".png", dpi=150)
    fig.savefig(out + ".pdf")
    print(f"saved {out}.png / {out}.pdf ({n} tiles)")


if __name__ == "__main__":
    main()
