"""Figuras del informe Colombia vs. EE. UU. (sin nota de fuente en la imagen: la fuente va en el pie de LaTeX).

La brecha se expresa como «trabajadores colombianos necesarios para producir lo que produce uno en EE. UU.»
(= 100 / porcentaje de EE. UU.), con PPA del PIB.

Entrada: data/colvsusa/tables/{niveles_2025,trayectoria}.csv (02_indicadores.py)
Salidas: Paper/figures/colvsusa/fig_*.pdf y .png
Uso    : python scripts/colvsusa/03_figuras.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "data" / "colvsusa" / "tables"
O = ROOT / "Paper" / "figures" / "colvsusa"
O.mkdir(parents=True, exist_ok=True)
for viejo in ["fig_brecha_sectores", "fig_estructura", "fig_trayectoria"]:
    for ext in ("pdf", "png"):
        (O / f"{viejo}.{ext}").unlink(missing_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left"})
AZUL, NAR, TINTA, GRIS = "#2378bd", "#e66a32", "#152536", "#81909e"
c1 = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
niv = pd.read_csv(T / "niveles_2025.csv")
tra = pd.read_csv(T / "trayectoria.csv")
niv["veces"] = 100 / niv.pct_usa_ocupado_ppa
tra["veces"] = 100 / tra.pct_usa_ppa_2025


def guardar(fig, nombre):
    fig.savefig(O / f"fig_{nombre}.pdf")
    fig.savefig(O / f"fig_{nombre}.png", dpi=150)
    plt.close(fig)
    print("ok", nombre)


# ---- 1. Brecha por sector, 2025 ----------------------------------------------------------------------------------
d = niv[niv.grupo != "Total"].sort_values("veces")
tot = niv[niv.grupo == "Total"].iloc[0]
d = pd.concat([d, tot.to_frame().T])
fig, ax = plt.subplots(figsize=(9, 5.6))
y = np.arange(len(d))
ax.barh(y, d.veces.astype(float), color=[AZUL] * (len(d) - 1) + [TINTA], height=.64)
for yi, v in enumerate(d.veces.astype(float)):
    ax.text(v + .08, yi, c1(v), va="center", fontsize=10.5, fontweight="bold")
ax.set_yticks(y, list(d.sector[:-1]) + ["Total de la economía"])
ax.get_yticklabels()[-1].set_fontweight("bold")
ax.invert_yaxis()
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.set_title("Trabajadores colombianos necesarios para producir\nlo que produce un trabajador en EE. UU., 2025", fontsize=12)
fig.subplots_adjust(left=.33, right=.96, top=.88, bottom=.03)
guardar(fig, "brecha")

# ---- 2. Dónde trabajan los ocupados -----------------------------------------------------------------------------
d = niv[niv.grupo != "Total"].sort_values("col_pct_empleo", ascending=False)
fig, ax = plt.subplots(figsize=(9.6, 5.8))
y = np.arange(len(d))
ax.barh(y - .2, d.col_pct_empleo, height=.38, color=NAR, label="Colombia")
ax.barh(y + .2, d.usa_pct_empleo, height=.38, color=AZUL, label="EE. UU.")
for yi, (c, u) in enumerate(zip(d.col_pct_empleo, d.usa_pct_empleo)):
    ax.text(c + .3, yi - .2, f"{c1(c, 0 if c >= 2 else 1)} %", va="center", fontsize=9, color=NAR, fontweight="bold")
    ax.text(u + .3, yi + .2, f"{c1(u, 0 if u >= 2 else 1)} %", va="center", fontsize=9, color=AZUL, fontweight="bold")
ax.set_yticks(y, d.sector)
ax.invert_yaxis()
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, loc="lower right", fontsize=11)
ax.set_title("De cada 100 ocupados, cuántos trabajan en cada actividad, 2025")
fig.subplots_adjust(left=.32, right=.97, top=.92, bottom=.03)
guardar(fig, "empleo")

# ---- 3. Evolución del total --------------------------------------------------------------------------------------
t = tra[tra.grupo == "Total"].sort_values("anio")
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.spines["left"].set_visible(True)
for tramo in [t[t.anio <= 2019], t[t.anio >= 2021]]:
    ax.plot(tramo.anio, tramo.veces, color=AZUL, lw=2.8, marker="o", ms=4)
for an in [2010, 2019, 2025]:
    v = t[t.anio == an].veces.iloc[0]
    ax.annotate(c1(v), (an, v), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=11, fontweight="bold", color=AZUL)
ax.text(2020, 3.42, "Sin 2020", ha="center", fontsize=9, color=GRIS)
ax.set_ylim(3, 4.5)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: c1(v)))
ax.set_xticks([2010, 2013, 2016, 2019, 2022, 2025])
ax.grid(axis="y", alpha=.2)
ax.set_title("Trabajadores colombianos necesarios para producir lo que produce uno en EE. UU.")
fig.subplots_adjust(left=.07, right=.97, top=.89, bottom=.1)
guardar(fig, "evolucion")

# =================================================================================================================
# Figuras descriptivas
# =================================================================================================================
p = pd.read_csv(T / "panel_con_total.csv")
k = lambda v: f"{v / 1e3:,.0f}".replace(",", ".")  # miles de dólares, separador de miles con punto

# ---- 4. Niveles por sector: cuánto produce un trabajador en cada país (miles de dólares PPA) ---------------------
d = niv[niv.grupo != "Total"].sort_values("usa_usd_ocupado")
d = pd.concat([niv[niv.grupo == "Total"], d])
TOPE = 360e3
fig, ax = plt.subplots(figsize=(9.6, 6.2))
y = np.arange(len(d))
for yi, (c, u) in enumerate(zip(d.col_usd_ocupado_ppa, d.usa_usd_ocupado)):
    ux = min(u, TOPE)
    ax.plot([c, ux], [yi, yi], color="#c9d2da", lw=5, solid_capstyle="round", zorder=1)
    ax.scatter(c, yi, color=NAR, s=70, zorder=3)
    ax.scatter(ux, yi, color=AZUL, s=70, zorder=3, marker=">" if u > TOPE else "o")
    ax.text(c - 6e3, yi, k(c), ha="right", va="center", fontsize=9, color=NAR, fontweight="bold")
    ax.text(ux + 6e3, yi, k(u) + (" →" if u > TOPE else ""), ha="left", va="center", fontsize=9, color=AZUL, fontweight="bold")
ax.set_yticks(y, ["Total de la economía"] + list(d.sector[1:]))
ax.get_yticklabels()[0].set_fontweight("bold")
ax.axhline(.5, color=GRIS, lw=.6)
ax.set_xlim(-25e3, 470e3)
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.scatter([], [], color=NAR, s=60, label="Colombia")
ax.scatter([], [], color=AZUL, s=60, label="EE. UU.")
ax.legend(frameon=False, loc="center right", fontsize=11)
ax.set_title("Valor agregado por trabajador, 2025 (miles de dólares PPA)")
fig.subplots_adjust(left=.31, right=.98, top=.93, bottom=.02)
guardar(fig, "niveles_sector")

# ---- 5. Evolución de los niveles: total de la economía ------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.6))
ax.spines["left"].set_visible(True)
for pais, col, nom in [("USA", AZUL, "EE. UU."), ("COL", NAR, "Colombia")]:
    s = p[(p.pais == pais) & (p.grupo == "Total")].sort_values("anio").set_index("anio")
    nivel25 = niv[niv.grupo == "Total"].iloc[0]["usa_usd_ocupado" if pais == "USA" else "col_usd_ocupado_ppa"]
    serie = s.plv_ocupado / s.plv_ocupado.loc[2025] * nivel25 / 1e3
    for tramo in [serie.loc[:2019], serie.loc[2021:]]:
        ax.plot(tramo.index, tramo.values, color=col, lw=2.8, marker="o", ms=3.5)
    for an in [2010, 2025]:
        ax.annotate(c1(serie.loc[an], 0), (an, serie.loc[an]), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=10.5, fontweight="bold", color=col)
    ax.text(2025.4, serie.loc[2025], nom, va="center", fontsize=11, color=col, fontweight="bold")
ax.set_ylim(0, 215)
ax.set_xlim(2009.3, 2027.3)
ax.set_xticks([2010, 2013, 2016, 2019, 2022, 2025])
ax.grid(axis="y", alpha=.2)
ax.set_title("Valor agregado por trabajador (miles de dólares PPA de 2025)")
fig.subplots_adjust(left=.07, right=.97, top=.9, bottom=.1)
guardar(fig, "niveles_total")

# ---- 6. Crecimiento de la productividad 2010–2025 por sector ------------------------------------------------------
d = tra[tra.anio == 2025].copy()
d = pd.concat([d[d.grupo == "Total"], d[d.grupo != "Total"].sort_values("crec_col", ascending=False)])
fig, ax = plt.subplots(figsize=(9.6, 6.2))
y = np.arange(len(d))
ax.barh(y - .2, d.crec_col, height=.38, color=NAR, label="Colombia")
ax.barh(y + .2, d.crec_usa.clip(upper=110), height=.38, color=AZUL, label="EE. UU.")
for yi, (c, u) in enumerate(zip(d.crec_col, d.crec_usa)):
    ax.text(c + (2 if c >= 0 else -2), yi - .2, f"{c1(c, 0)} %".replace("-", "−"), va="center", ha="left" if c >= 0 else "right", fontsize=8.8, color=NAR, fontweight="bold")
    ux = min(u, 110)
    ax.text(ux + (2 if u >= 0 else -2), yi + .2, f"{c1(u, 0)} %".replace("-", "−") + (" →" if u > 110 else ""), va="center", ha="left" if u >= 0 else "right", fontsize=8.8, color=AZUL, fontweight="bold")
ax.axvline(0, color=TINTA, lw=.8)
ax.set_yticks(y, ["Total de la economía"] + list(d.sector[1:]))
ax.get_yticklabels()[0].set_fontweight("bold")
ax.axhline(.5, color=GRIS, lw=.6)
ax.invert_yaxis()
ax.set_xlim(-75, 185)
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, loc="lower right", fontsize=11)
ax.set_title("Crecimiento del valor agregado por trabajador, 2010–2025 (%)")
fig.subplots_adjust(left=.31, right=.98, top=.93, bottom=.02)
guardar(fig, "crecimiento")

# ---- 7. Horas semanales por sector --------------------------------------------------------------------------------
d = niv[niv.grupo != "Total"].sort_values("col_horas_sem", ascending=False)
d = pd.concat([niv[niv.grupo == "Total"], d])
fig, ax = plt.subplots(figsize=(9.6, 6.2))
y = np.arange(len(d))
ax.barh(y - .2, d.col_horas_sem, height=.38, color=NAR, label="Colombia")
ax.barh(y + .2, d.usa_horas_sem, height=.38, color=AZUL, label="EE. UU.")
for yi, (c, u) in enumerate(zip(d.col_horas_sem, d.usa_horas_sem)):
    ax.text(c + .4, yi - .2, c1(c), va="center", fontsize=8.8, color=NAR, fontweight="bold")
    ax.text(u + .4, yi + .2, c1(u), va="center", fontsize=8.8, color=AZUL, fontweight="bold")
ax.set_yticks(y, ["Total de la economía"] + list(d.sector[1:]))
ax.get_yticklabels()[0].set_fontweight("bold")
ax.axhline(.5, color=GRIS, lw=.6)
ax.invert_yaxis()
ax.set_xlim(0, 56)
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, loc="lower right", fontsize=11)
ax.set_title("Horas trabajadas a la semana por ocupado, 2025")
fig.subplots_adjust(left=.31, right=.98, top=.93, bottom=.02)
guardar(fig, "horas")

# ---- 8. Colombia: dónde está el empleo y dónde se genera el valor agregado ----------------------------------------
d = niv[niv.grupo != "Total"].sort_values("col_pct_empleo", ascending=False)
fig, ax = plt.subplots(figsize=(9.6, 5.8))
y = np.arange(len(d))
ax.barh(y - .2, d.col_pct_empleo, height=.38, color=NAR, label="% del empleo")
ax.barh(y + .2, d.col_pct_va, height=.38, color="#f2b38f", label="% del valor agregado")
for yi, (e, v) in enumerate(zip(d.col_pct_empleo, d.col_pct_va)):
    ax.text(e + .3, yi - .2, f"{c1(e, 0 if e >= 2 else 1)} %", va="center", fontsize=8.8, color=NAR, fontweight="bold")
    ax.text(v + .3, yi + .2, f"{c1(v, 0 if v >= 2 else 1)} %", va="center", fontsize=8.8, color="#b9632f", fontweight="bold")
ax.set_yticks(y, d.sector)
ax.invert_yaxis()
ax.set_xticks([])
ax.tick_params(axis="y", length=0)
ax.spines["bottom"].set_visible(False)
ax.legend(frameon=False, loc="lower right", fontsize=11)
ax.set_title("Colombia: participación en el empleo y en el valor agregado, 2025")
fig.subplots_adjust(left=.32, right=.97, top=.92, bottom=.03)
guardar(fig, "empleo_va_col")
