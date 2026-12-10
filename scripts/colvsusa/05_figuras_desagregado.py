"""Figuras de la brecha desagregada en 34 actividades (salida de 04_desagregado.py).

Las actividades con menos de 50 mil ocupados en Colombia se dejan por fuera de las figuras (pocas observaciones en la
GEIH); siguen en la hoja "Desagregado" del Excel.

Salidas (Paper/figures/colvsusa, .pdf y .png):
  fig_personas         una persona de EE. UU. = n personas de Colombia, en las actividades que más emplean
  fig_brecha_bloques   brecha por actividad en tres paneles (agro y minería, manufactura, servicios)
  fig_aporte_brecha    de la producción que le falta a Colombia, cuánto se queda en cada actividad
  fig_niveles_desag    producción por trabajador en dólares, Colombia frente a EE. UU.
Uso: python scripts/colvsusa/05_figuras_desagregado.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "data" / "colvsusa" / "tables"
O = ROOT / "Paper" / "figures" / "colvsusa"
for viejo in ["fig_brecha_desagregada", "fig_empleo_brecha"]:
    for ext in ("pdf", "png"):
        (O / f"{viejo}.{ext}").unlink(missing_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left"})
AZUL, NAR, VERDE, TINTA, GRIS, CLARO = "#2378bd", "#e66a32", "#3f8f5a", "#152536", "#81909e", "#f3d2c1"
c1 = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
UMBRAL = 50  # miles de ocupados en Colombia
TOTAL = 3.96  # brecha total del informe (niveles_2025.csv)
CORTO = {"Electricidad, gas, agua y desechos": "Electricidad, gas y agua", "Adm. pública, educación y salud": "Adm. pública, educación y salud",
         "Almacenamiento, apoyo y mensajería": "Almacenamiento y mensajería", "Transporte terrestre y por tubería": "Transporte terrestre",
         "Profesionales, científicas y técnicas": "Servicios profesionales", "Arte, otros servicios y hogares": "Arte, otros servicios y hogares",
         "Carbón, metales y otras minas": "Carbón, metales y otras minas", "Textiles, confecciones y cuero": "Textiles y confecciones"}

d = pd.read_csv(T / "desagregado.csv")
d["bloque"] = np.where(d.grupo.isin(["A", "B"]), "Agro y minería", np.where(d.grupo == "C", "Manufactura", "Servicios"))
COLOR = {"Agro y minería": VERDE, "Manufactura": NAR, "Servicios": AZUL}
d["v"] = d.trabajadores_col_por_1_usa_ppa
d["nombre"] = d.actividad.map(lambda a: CORTO.get(a, a))
g = d[d.col_empleo_miles >= UMBRAL].copy()


def guardar(fig, nombre):
    fig.savefig(O / f"fig_{nombre}.pdf")
    fig.savefig(O / f"fig_{nombre}.png", dpi=150)
    plt.close(fig)
    print("ok", nombre)


def persona(ax, x, y, color, fraccion=1.0, h=.8):
    """Dibuja una persona (cabeza y torso) con base en (x, y); fraccion < 1 la rellena solo en parte, de izquierda a derecha."""
    w = h * .55
    silueta = lambda c: [Circle((x, y + h * .78), h * .17, fc=c, ec="none"),
                         FancyBboxPatch((x - w / 2, y), w, h * .52, boxstyle=f"round,pad=0,rounding_size={w * .4}", fc=c, ec="none")]
    if fraccion < 1:  # la parte no rellena queda en tono claro
        for p in silueta(CLARO):
            ax.add_patch(p)
    clip = Rectangle((x - w / 2, y - .1), w * fraccion, h + .3, transform=ax.transData)
    for p in silueta(color):
        ax.add_patch(p)
        p.set_clip_path(clip)


# ---- 1. Personas ---------------------------------------------------------------------------------------------------
s = g[g.col_pct_empleo >= 2].sort_values("v", ascending=False)
s = pd.concat([s, pd.DataFrame([dict(nombre="Total de la economía", v=TOTAL, col_pct_empleo=100.0)])], ignore_index=True)
PASO, X0 = .62, 1.75
fig, ax = plt.subplots(figsize=(8.4, 7.4))
for i, r in s.iterrows():
    yb = -i * 1.05
    tot = r.nombre.startswith("Total")
    if tot:
        ax.axhline(yb + 1.0, color="#d5dbe0", lw=1, xmin=0, xmax=1)
    ax.text(-.25, yb + .38, r.nombre, ha="right", va="center", fontsize=10.5, fontweight="bold" if tot else "normal")
    persona(ax, .45, yb, AZUL)
    ax.text(1.05, yb + .38, "=", ha="center", va="center", fontsize=15, color=GRIS)
    n = r.v
    for k in range(int(np.ceil(n))):
        persona(ax, X0 + k * PASO, yb, NAR, min(1.0, n - k))
    ax.text(X0 + np.ceil(n) * PASO - .05, yb + .38, c1(n), va="center", fontsize=11, fontweight="bold")
ax.text(.45, 1.15, "EE. UU.", ha="center", fontsize=10, color=AZUL, fontweight="bold")
ax.text(X0 - .25, 1.15, "Colombia", ha="left", fontsize=10, color=NAR, fontweight="bold")
ax.set_xlim(-4.9, X0 + 7.3 * PASO)
ax.set_ylim(-len(s) * 1.05 + .7, 1.6)
ax.set_aspect("equal")
ax.axis("off")
fig.suptitle("Cuántos trabajadores colombianos hacen falta para producir lo que\nproduce uno en EE. UU., en las actividades que más emplean, 2025", x=.02, ha="left", fontweight="bold", fontsize=12)
fig.subplots_adjust(left=.02, right=.98, top=.9, bottom=.02)
guardar(fig, "personas")

# ---- 2. Brecha por bloques -----------------------------------------------------------------------------------------
bl = list(COLOR)
n = [len(g[g.bloque == b]) for b in bl]
fig, axs = plt.subplots(3, 1, figsize=(9, 9.6), gridspec_kw=dict(height_ratios=n, hspace=.32), sharex=True)
for ax, b in zip(axs, bl):
    x = g[g.bloque == b].sort_values("v")
    y = np.arange(len(x))
    ax.barh(y, x.v, color=COLOR[b], height=.66)
    for yi, v in enumerate(x.v):
        ax.text(v + .1, yi, c1(v), va="center", fontsize=10, fontweight="bold")
    ax.axvline(TOTAL, color=TINTA, lw=1, ls="--")
    ax.set_yticks(y, x.nombre, fontsize=10)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=0, labelbottom=False)
    ax.spines["bottom"].set_visible(False)
    ax.set_title(b, fontsize=11.5, color=COLOR[b])
    ax.set_xlim(0, 10)
axs[0].text(TOTAL + .1, -.9, f"Total de la economía: {c1(TOTAL)}", fontsize=9.5)
axs[0].set_ylim(len(axs[0].get_yticks()) - .4, -1.2)
for ax in axs[1:]:
    ax.invert_yaxis()
fig.suptitle("Trabajadores colombianos necesarios para producir lo que produce\nuno en EE. UU., por actividad, 2025", x=.02, ha="left",
             fontweight="bold", fontsize=12)
fig.subplots_adjust(left=.32, right=.96, top=.9, bottom=.02)
guardar(fig, "brecha_bloques")

# ---- 3. Aporte a la brecha -----------------------------------------------------------------------------------------
# Producción que faltaría en cada actividad si sus ocupados actuales produjeran lo que produce un ocupado de EE. UU.
d["falta"] = d.col_empleo_miles * (d.usa_usd_ocupado - d.col_usd_ocupado_ppa)
d["aporte"] = 100 * d.falta / d.falta.sum()
VECES = (d.col_empleo_miles * d.usa_usd_ocupado).sum() / (d.col_empleo_miles * d.col_usd_ocupado_ppa).sum()
a = d.sort_values("aporte", ascending=False)
top = a.head(10)
resto = a.iloc[10:]
filas = list(zip(top.nombre, top.aporte, top.col_pct_empleo, top.v, top.bloque)) + \
    [("Las otras 24 actividades", resto.aporte.sum(), resto.col_pct_empleo.sum(), np.nan, None)]
fig, ax = plt.subplots(figsize=(10.4, 6.6))
for i, (nom, ap, em, v, b) in enumerate(filas):
    ax.barh(i, ap, color=COLOR.get(b, GRIS), height=.66)
    ax.text(ap + .4, i, f"{ap:.0f}", va="center", fontsize=11, fontweight="bold")
    ax.text(30.5, i, f"{em:.0f} %", va="center", ha="right", fontsize=10.5, color=GRIS)
    if not np.isnan(v):
        ax.text(37.5, i, c1(v), va="center", ha="right", fontsize=10.5, color=GRIS)
ax.text(0, -1.05, "Dólares de cada 100\nadicionales", fontsize=9.5, fontweight="bold", va="center")
ax.text(30.5, -1.05, "Ocupados\n(% del total)", ha="right", fontsize=9.5, color=GRIS, va="center")
ax.text(37.5, -1.05, "Trabajadores\npor 1 de EE. UU.", ha="right", fontsize=9.5, color=GRIS, va="center")
ax.set_yticks(range(len(filas)), [f[0] for f in filas], fontsize=10.5)
ax.set_ylim(len(filas) - .4, -1.7)
ax.set_xlim(0, 38)
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
fig.suptitle(f"Si cada trabajador colombiano produjera lo mismo que uno de EE. UU. en su actividad,\n"
             f"Colombia produciría {c1(VECES)} veces lo que produce hoy. ¿De dónde saldría ese aumento?",
             x=.02, ha="left", fontweight="bold", fontsize=12)
fig.text(.02, .865, "De cada 100 dólares adicionales, cuántos aportaría cada actividad (2025). Una actividad aporta más cuanto más\n"
         "gente emplea y cuanto más grande es su brecha.", fontsize=9.5, color=TINTA, va="top")
fig.subplots_adjust(left=.27, right=.97, top=.79, bottom=.03)
guardar(fig, "aporte_brecha")

# ---- 4. Niveles en dólares -----------------------------------------------------------------------------------------
x = g[g.col_pct_empleo >= 1.5].sort_values("usa_usd_ocupado")
fig, ax = plt.subplots(figsize=(9.6, 6.4))
y = np.arange(len(x))
ax.hlines(y, x.col_usd_ocupado_ppa / 1e3, x.usa_usd_ocupado / 1e3, color="#cdd5dc", lw=3, zorder=1)
ax.scatter(x.col_usd_ocupado_ppa / 1e3, y, s=70, color=NAR, zorder=3, label="Colombia")
ax.scatter(x.usa_usd_ocupado / 1e3, y, s=70, color=AZUL, zorder=3, label="EE. UU.")
for yi, (c, u) in enumerate(zip(x.col_usd_ocupado_ppa / 1e3, x.usa_usd_ocupado / 1e3)):
    ax.text(c - 5, yi, f"{c:.0f}", va="center", ha="right", fontsize=9.5, color=NAR, fontweight="bold")
    ax.text(u + 5, yi, f"{u:.0f}", va="center", ha="left", fontsize=9.5, color=AZUL, fontweight="bold")
ax.set_xlim(0, 345)
ax.set_yticks(y, x.nombre, fontsize=10.5)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color="#e3e7eb", lw=.8)
ax.set_axisbelow(True)
ax.set_xlabel("Miles de dólares PPA producidos por trabajador al año")
ax.legend(frameon=False, loc="lower right", fontsize=10.5)
ax.set_title("Producción por trabajador en las actividades que más emplean, 2025")
fig.subplots_adjust(left=.3, right=.97, top=.93, bottom=.1)
guardar(fig, "niveles_desag")

print(a[["actividad", "aporte", "col_pct_empleo", "v"]].round(1).to_string(index=False))
