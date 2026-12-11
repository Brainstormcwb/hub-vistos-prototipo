"""Gera globo/poster.webp, a imagem parada do globo (usada sem 3D).

Fonte do mapa: Natural Earth, ne_110m_land (domínio público).
Uso: python fonte/gerar.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SITE = Path(__file__).resolve().parent.parent / "globo"
geo = json.loads((SITE / "data" / "ne_110m_land.geojson").read_text(encoding="utf-8"))

L, A = 2048, 1024
mapa = Image.new("L", (L, A), 0)
d = ImageDraw.Draw(mapa)
for f in geo["features"]:
    g = f["geometry"]
    for aneis in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
        for i, anel in enumerate(aneis):
            d.polygon([((lo + 180) / 360 * L, (90 - la) / 180 * A) for lo, la, *_ in anel], fill=255 if i == 0 else 0)
mapa = np.asarray(mapa) / 255

T = 1100
img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
R = T * 0.47
la0, lo0 = np.radians(-10), np.radians(-60)
N = 70000
i = np.arange(N)
yy = 1 - 2 * (i + 0.5) / N
rr = np.sqrt(1 - yy * yy)
f = np.pi * (3 - np.sqrt(5)) * i
lat = np.arcsin(yy)
lon = np.arctan2(np.sin(f) * rr, np.cos(f) * rr)
x0, y0, z0 = rr * np.sin(lon), yy, rr * np.cos(lon)
# gira o globo para a vista do poster
lo = lon - lo0
x1, z1 = rr * np.sin(lo), rr * np.cos(lo)
y2 = yy * np.cos(la0) - z1 * np.sin(la0)
z2 = yy * np.sin(la0) + z1 * np.cos(la0)
u = ((np.degrees(lon) + 180) % 360 / 360 * (L - 1)).astype(int)
v = ((90 - np.degrees(lat)) / 180 * (A - 1)).astype(int)
terra = mapa[v, u] > 0.5
# fundo do oceano
yg, xg = np.mgrid[0:T, 0:T]
xs, ys = (xg - T / 2) / R, (T / 2 - yg) / R
r2 = xs * xs + ys * ys
zs = np.sqrt(np.clip(1 - r2, 0, 1))
luz = np.clip(-0.55 * xs + 0.65 * ys + 0.52 * zs, 0, 1)[..., None]
mar = np.array([0.030, 0.095, 0.140]) * (0.5 + 0.9 * luz)
alfa = np.clip((1 - np.sqrt(r2)) * R / 1.5, 0, 1)[..., None]
base = np.concatenate([np.clip(mar, 0, 1), alfa], axis=2)
img = Image.fromarray((base * 255).astype(np.uint8), "RGBA")
d = ImageDraw.Draw(img)
for k in np.where(terra & (z2 > 0.05))[0]:
    px, py = T / 2 + x1[k] * R, T / 2 - y2[k] * R
    l = max(0.0, -0.55 * x1[k] + 0.65 * y2[k] + 0.52 * z2[k])
    c = tuple(int(255 * (a + (b - a) * l)) for a, b in zip((0.30, 0.55, 0.58), (0.80, 0.95, 0.90)))
    d.ellipse([px - 1.2, py - 1.2, px + 1.2, py + 1.2], fill=c + (int(255 * (0.55 + 0.45 * l)),))
img.save(SITE / "poster.webp", quality=88)
