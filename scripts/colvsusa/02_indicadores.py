"""Indicadores de la brecha de productividad laboral Colombia/EE. UU. por agrupación de actividad.

1. Niveles 2025: valor agregado por ocupado y por hora en dólares, convertidos con la tasa de cambio y con la PPA del PIB;
   Colombia como % de EE. UU.
2. Estructura del empleo y contrafactual: productividad agregada de Colombia si tuviera la estructura de empleo de EE. UU.
3. Trayectoria 2010–2025: brecha relativa en volumen, anclada en el nivel PPA de 2025
   (brecha_t = brecha_2025 × [PL_COL,t / PL_COL,2025] / [PL_USA,t / PL_USA,2025], con PL en volumen).

Entrada: data/colvsusa/tables/panel_col_usa.csv (01_construir_panel.py)
Salidas: data/colvsusa/tables/{niveles_2025,trayectoria,contrafactual}.csv y Tablas_ColVsUSA.xlsx
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "data" / "colvsusa" / "tables"
NOMBRE = {"A": "Agropecuario", "B": "Minería", "C": "Manufactura", "D+E": "Electricidad, gas y agua", "F": "Construcción",
          "G+H+I": "Comercio, transporte y alojamiento", "J": "Información y comunicaciones", "K": "Financieras",
          "L": "Inmobiliarias", "M+N": "Profesionales y administrativas", "O+P+Q": "Adm. pública, educación y salud",
          "R+S+T": "Arte, otros servicios y hogares", "Total": "Total"}
p = pd.read_csv(T / "panel_col_usa.csv")

# agrega el total (volumen total por Törnqvist de los grupos)
tot = []
for pais, d in p.groupby("pais"):
    nom = d.pivot(index="anio", columns="grupo", values="va_nominal")
    vol = d.pivot(index="anio", columns="grupo", values="va_volumen")
    w = nom.div(nom.sum(axis=1), axis=0)
    dl = (((w + w.shift()) / 2) * np.log(vol).diff()).sum(axis=1)
    idx = np.exp(dl.cumsum()); idx = idx / idx.iloc[-1] * nom.sum(axis=1).iloc[-1]
    s = d.groupby("anio").agg(va_nominal=("va_nominal", "sum"), empleo=("empleo", "sum"), horas=("horas", "sum"),
                              tcambio=("tcambio", "first"), ppa=("ppa", "first")).reset_index()
    s["va_volumen"] = idx.values
    s["pais"], s["grupo"] = pais, "Total"
    tot.append(s)
p = pd.concat([p, *tot], ignore_index=True)
p["pl_ocupado"] = p.va_nominal / p.empleo
p["pl_hora"] = p.va_nominal / p.horas
p["plv_ocupado"] = p.va_volumen / p.empleo
for base in ["tcambio", "ppa"]:
    p[f"usd_ocupado_{base}"] = p.pl_ocupado / p[base]
    p[f"usd_hora_{base}"] = p.pl_hora / p[base]

# ---- 1. Niveles 2025 ---------------------------------------------------------------------------------------------
A = 2025
w = p[p.anio == A].pivot(index="grupo", columns="pais")
niv = pd.DataFrame({
    "grupo": w.index, "sector": [NOMBRE[g] for g in w.index],
    "col_usd_ocupado_tcambio": w["usd_ocupado_tcambio"]["COL"], "col_usd_ocupado_ppa": w["usd_ocupado_ppa"]["COL"],
    "usa_usd_ocupado": w["usd_ocupado_tcambio"]["USA"],
    "pct_usa_ocupado_tcambio": 100 * w["usd_ocupado_tcambio"]["COL"] / w["usd_ocupado_tcambio"]["USA"],
    "pct_usa_ocupado_ppa": 100 * w["usd_ocupado_ppa"]["COL"] / w["usd_ocupado_ppa"]["USA"],
    "pct_usa_hora_tcambio": 100 * w["usd_hora_tcambio"]["COL"] / w["usd_hora_tcambio"]["USA"],
    "pct_usa_hora_ppa": 100 * w["usd_hora_ppa"]["COL"] / w["usd_hora_ppa"]["USA"],
    "col_horas_sem": w["horas"]["COL"] / w["empleo"]["COL"] / 52, "usa_horas_sem": w["horas"]["USA"] / w["empleo"]["USA"] / 52,
    "col_pct_empleo": 100 * w["empleo"]["COL"] / w["empleo"]["COL"]["Total"],
    "usa_pct_empleo": 100 * w["empleo"]["USA"] / w["empleo"]["USA"]["Total"],
    "col_pct_va": 100 * w["va_nominal"]["COL"] / w["va_nominal"]["COL"]["Total"],
    "usa_pct_va": 100 * w["va_nominal"]["USA"] / w["va_nominal"]["USA"]["Total"],
    "col_empleo_miles": w["empleo"]["COL"] / 1e3, "usa_empleo_miles": w["empleo"]["USA"] / 1e3,
}).reset_index(drop=True)
niv.insert(2, "trabajadores_col_por_1_usa_ppa", 100 / niv.pct_usa_ocupado_ppa)
niv.insert(3, "trabajadores_col_por_1_usa_tcambio", 100 / niv.pct_usa_ocupado_tcambio)
niv.to_csv(T / "niveles_2025.csv", index=False)

# ---- 2. Contrafactual de estructura (PPA, por ocupado) ----------------------------------------------------------
s = niv[niv.grupo != "Total"].set_index("grupo")
pc = p[(p.anio == A) & (p.grupo != "Total")].pivot(index="grupo", columns="pais", values="usd_ocupado_ppa")
real_col = (s.col_pct_empleo / 100 * pc.COL).sum()
real_usa = (s.usa_pct_empleo / 100 * pc.USA).sum()
cf_estructura = (s.usa_pct_empleo / 100 * pc.COL).sum()   # productividades de Colombia, empleo de EE. UU.
cf_productividad = (s.col_pct_empleo / 100 * pc.USA).sum()  # empleo de Colombia, productividades de EE. UU.
contra = pd.DataFrame([
    ("Colombia observada", 100 * real_col / real_usa),
    ("Colombia con la estructura de empleo de EE. UU.", 100 * cf_estructura / real_usa),
    ("EE. UU. con la estructura de empleo de Colombia", 100 * real_col / cf_productividad),
], columns=["escenario", "pct_usa"])
contra["trabajadores_col_por_1_usa"] = 100 / contra.pct_usa
contra.to_csv(T / "contrafactual.csv", index=False)

# ---- 3. Trayectoria ----------------------------------------------------------------------------------------------
v = p.pivot_table(index=["grupo", "anio"], columns="pais", values="plv_ocupado")
ancla = niv.set_index("grupo").pct_usa_ocupado_ppa
tray = []
for g, d in v.groupby(level=0):
    d = d.droplevel(0)
    rel = (d.COL / d.COL.loc[A]) / (d.USA / d.USA.loc[A]) * ancla[g]
    tray.append(pd.DataFrame({"grupo": g, "sector": NOMBRE[g], "anio": d.index, "pct_usa_ppa_2025": rel.values, "trabajadores_col_por_1_usa": 100 / rel.values,
                              "crec_col": 100 * (d.COL / d.COL.iloc[0] - 1), "crec_usa": 100 * (d.USA / d.USA.iloc[0] - 1)}))
tray = pd.concat(tray)
tray.to_csv(T / "trayectoria.csv", index=False)
p.to_csv(T / "panel_con_total.csv", index=False)

# ---- Excel -------------------------------------------------------------------------------------------------------
with pd.ExcelWriter(T / "Tablas_ColVsUSA.xlsx", engine="openpyxl") as xw:
    niv.round(1).to_excel(xw, sheet_name="1 Niveles 2025", index=False)
    contra.round(1).to_excel(xw, sheet_name="2 Contrafactual", index=False)
    tray.round(1).to_excel(xw, sheet_name="3 Trayectoria", index=False)
    p.to_excel(xw, sheet_name="4 Panel", index=False)
pd.set_option("display.width", 220)
print(niv[["sector", "col_usd_ocupado_tcambio", "usa_usd_ocupado", "pct_usa_ocupado_tcambio", "pct_usa_ocupado_ppa", "pct_usa_hora_ppa",
           "col_pct_empleo", "usa_pct_empleo", "col_horas_sem", "usa_horas_sem"]].round(1).to_string())
print(contra.round(1).to_string())
print(tray[tray.anio.isin([2010, 2015, 2019, 2025])].pivot(index="sector", columns="anio", values="pct_usa_ppa_2025").round(1))
