"""Panel Colombia–Estados Unidos de valor agregado, empleo y horas por agrupación de actividad (12 agrupaciones DANE,
con R+S+T unidas), 2010–2025 sin 2020.

Insumos (data/colvsusa/raw):
  Colombia  anex-ProduccionCorriente-IIItrim2026.xlsx y anex-ProduccionConstantes-IIItrim2026.xlsx (DANE, cuadro 1);
            col_pib_geih_productividad_sector_series.csv (ocupados y horas de la GEIH, informe 01 del CJC).
  EE. UU.   ValueAdded.xlsx (BEA, GDP by industry, TVA105 corriente y TVA106 real encadenado 2017, publicado 30-sep-2026);
            ilo_EMP_TEMP_SEX_ECO_NB_A.csv y ilo_HOW_USA.csv (ILOSTAT, CPS: ocupados y horas semanales efectivas por sección CIIU Rev. 4).
  Cambio    wdi_PA.NUS.FCRF.json (tasa de cambio promedio) y wdi_PA.NUS.PPP.json (PPA del PIB), Banco Mundial.

Salida: data/colvsusa/tables/panel_col_usa.csv
Uso   : python scripts/colvsusa/01_construir_panel.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import openpyxl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "colvsusa" / "raw"
OUT = ROOT / "data" / "colvsusa" / "tables"
OUT.mkdir(parents=True, exist_ok=True)
ANIOS = [a for a in range(2010, 2026) if a != 2020]
GRUPOS = ["A", "B", "C", "D+E", "F", "G+H+I", "J", "K", "L", "M+N", "O+P+Q", "R+S+T"]


def tornqvist(nominal, real):
    """Agrega componentes con un índice de volumen Törnqvist encadenado. nominal y real: DataFrames año × componente.
    Devuelve el volumen del agregado expresado en precios corrientes del último año."""
    nominal, real = nominal.astype(float), real.astype(float)
    w = nominal.div(nominal.sum(axis=1), axis=0)
    g = np.log(real).diff()
    wbar = (w + w.shift()) / 2
    dlog = (wbar * g).sum(axis=1, min_count=1).fillna(0)
    idx = np.exp(dlog.cumsum())
    return idx / idx.iloc[-1] * nominal.sum(axis=1).iloc[-1]


# ---- Colombia: valor agregado del DANE (suma de trimestres) -------------------------------------------------------
def dane_anual(archivo):
    x = pd.read_excel(RAW / archivo, sheet_name="Cuadro 1", header=None)
    anios = x.iloc[11].astype(str).str.extract(r"(\d{4})")[0].ffill()  # 2024p, 2025pr → 2024, 2025
    filas = x[x[1].notna() & x.index.isin(range(13, 40))]
    datos = {}
    for _, r in filas.iterrows():
        cod = str(r[1]).replace(" ", "")
        s = pd.Series(r.values[3:], index=anios.values[3:]).dropna()
        cuenta = s.groupby(level=0).count()
        datos[cod] = s.groupby(level=0).sum()[cuenta == 4]
    d = pd.DataFrame(datos)
    d.index = d.index.astype(int)
    return d


col_nom = dane_anual("anex-ProduccionCorriente-IIItrim2026.xlsx")
col_real = dane_anual("anex-ProduccionConstantes-IIItrim2026.xlsx")
mapa_col = {g: [g] for g in GRUPOS}  # el DANE ya publica R+S+T como una sola agrupación
geih = pd.read_csv(RAW / "col_pib_geih_productividad_sector_series.csv", encoding="utf-8-sig")
geih["grupo"] = geih.sector_code.replace({"R+S": "R+S+T", "T": "R+S+T"})
geih = geih.groupby(["grupo", "anio"], as_index=False)[["ocupados", "horas_sem_expandidas"]].sum()

filas = []
for g, comp in mapa_col.items():
    nom = col_nom.loc[ANIOS, comp]
    rea = col_real.loc[ANIOS, comp]
    vol = tornqvist(nom, rea)
    for a in ANIOS:
        e = geih[(geih.grupo == g) & (geih.anio == a)].iloc[0]
        filas.append(dict(pais="COL", grupo=g, anio=a, va_nominal=nom.loc[a].sum() * 1e9, va_volumen=vol.loc[a] * 1e9,
                          empleo=e.ocupados, horas=e.horas_sem_expandidas * 52))

# ---- Estados Unidos: BEA y CPS (ILOSTAT) ---------------------------------------------------------------------------
def bea(hoja):
    ws = openpyxl.load_workbook(RAW / "ValueAdded.xlsx", read_only=True)[hoja]
    filas_ = list(ws.iter_rows(values_only=True))
    enc = [i for i, r in enumerate(filas_) if r[0] == "Line"][0]
    anios = [int(a) for a in filas_[enc][3:] if a]
    d = {}
    for r in filas_[enc + 1:]:
        if r[1]:
            nombre = r[1].strip()
            if nombre not in d:  # la primera aparición es el nivel de industria
                d[nombre] = pd.to_numeric(pd.Series(r[3:3 + len(anios)], index=anios), errors="coerce")
    return pd.DataFrame(d)


us_nom, us_real = bea("TVA105-A"), bea("TVA106-A")
mapa_us = {
    "A": ["Agriculture, forestry, fishing, and hunting"], "B": ["Mining"], "C": ["Manufacturing"],
    "D+E": ["Utilities", "Waste management and remediation services"], "F": ["Construction"],
    "G+H+I": ["Wholesale trade", "Retail trade", "Transportation and warehousing", "Accommodation and food services"],
    "J": ["Information"], "K": ["Finance and insurance"], "L": ["Real estate and rental and leasing"],
    "M+N": ["Professional, scientific, and technical services", "Management of companies and enterprises", "Administrative and support services"],
    "O+P+Q": ["Government", "Educational services", "Health care and social assistance"],
    "R+S+T": ["Arts, entertainment, and recreation", "Other services, except government"],
}
secc = {"A": "A", "B": "B", "C": "C", "D+E": "DE", "F": "F", "G+H+I": "GHI", "J": "J", "K": "K", "L": "L", "M+N": "MN", "O+P+Q": "OPQ", "R+S+T": "RST"}
emp = pd.read_csv(RAW / "ilo_EMP_TEMP_SEX_ECO_NB_A.csv")
emp = emp[(emp.sex == "SEX_T") & emp.classif1.str.match(r"ECO_ISIC4_[A-U]$")].assign(s=lambda x: x.classif1.str[-1])
how = pd.read_csv(RAW / "ilo_HOW_USA.csv")
how = how[(how.sex == "SEX_T") & how.classif1.str.match(r"ECO_ISIC4_[A-U]$")].assign(s=lambda x: x.classif1.str[-1])
eh = emp.merge(how[["s", "time", "obs_value"]], on=["s", "time"], suffixes=("_emp", "_hrs"))
for g, comp in mapa_us.items():
    nom = us_nom.loc[ANIOS, comp]
    rea = us_real.loc[ANIOS, comp]
    vol = tornqvist(nom, rea)
    for a in ANIOS:
        e = eh[(eh.time == a) & eh.s.isin(list(secc[g]))]
        filas.append(dict(pais="USA", grupo=g, anio=a, va_nominal=nom.loc[a].sum() * 1e6, va_volumen=vol.loc[a] * 1e6,  # BEA: millones de dólares
                          empleo=e.obs_value_emp.sum() * 1e3, horas=(e.obs_value_emp * e.obs_value_hrs).sum() * 1e3 * 52))

panel = pd.DataFrame(filas)
# ---- Conversión a dólares ----------------------------------------------------------------------------------------
for ind, col in [("PA.NUS.FCRF", "tcambio"), ("PA.NUS.PPP", "ppa")]:
    j = json.load(open(RAW / f"wdi_{ind}.json"))[1]
    s = pd.DataFrame([(r["countryiso3code"], int(r["date"]), r["value"]) for r in j], columns=["pais", "anio", col])
    panel = panel.merge(s, on=["pais", "anio"], how="left")
panel.to_csv(OUT / "panel_col_usa.csv", index=False)
print(panel.groupby(["pais", "anio"])[["va_nominal", "empleo"]].sum().loc[(slice(None), [2010, 2025]), :])
print("ok", OUT / "panel_col_usa.csv")
