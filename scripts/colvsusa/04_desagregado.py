"""Brecha de productividad laboral Colombia–EE. UU. con la mayor desagregación que permiten ambas fuentes (34 actividades).

La desagregación está limitada por el lado más grueso de cada cruce:
  - Valor agregado de Colombia: DANE, cuadro 3 (61 agrupaciones de la Clasificación de Cuentas Nacionales).
  - Valor agregado de EE. UU.: BEA, TVA105 (unas 70 industrias NAICS).
  - Empleo de ambos países: ILOSTAT por división CIIU Rev. 4 (GEIH y CPS).
Lo que no puede separarse en alguno de los tres queda agrupado: D+E, O+P+Q (el BEA mezcla gobierno con educación
y salud públicas) y R+S+T. El comercio al por mayor y al por menor van juntos porque el DANE no los separa.

Empleo de Colombia: participaciones por división de ILOSTAT aplicadas a los ocupados de cada una de las 12 agrupaciones
de la serie GEIH del informe 01, para que las sumas coincidan con el resto del informe. EE. UU.: ocupados CPS de cada
agrupación (los de 01_construir_panel.py) repartidos con los empleados por industria del BEA (cuadro 6.4D).
Horas: horas semanales medias de ILOSTAT por división.

Salidas: data/colvsusa/tables/desagregado.csv y hoja "Desagregado" en Tablas_ColVsUSA.xlsx.
Uso    : python scripts/colvsusa/04_desagregado.py
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import openpyxl

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "colvsusa" / "raw"
OUT = ROOT / "data" / "colvsusa" / "tables"
ANIOS = [2023, 2024, 2025]

# código, nombre corto, grupo de 12, códigos CCN del DANE (cuadro 3), industrias BEA, divisiones CIIU
ACT = [
    ("A1", "Agricultura y ganadería", "A", ["001, 002, 004 - 008, 013", "003", "009 - 012"], ["Farms"], ["A01"]),
    ("A2", "Silvicultura y pesca", "A", ["014, 015", "016"], ["Forestry, fishing, and related activities"], ["A02", "A03"]),
    ("B1", "Petróleo, gas y servicios de apoyo", "B", ["018, 021", "022"], ["Oil and gas extraction", "Support activities for mining"], ["B06", "B09"]),
    ("B2", "Carbón, metales y otras minas", "B", ["017", "019", "020"], ["Mining, except oil and gas"], ["B05", "B07", "B08"]),
    ("C1", "Alimentos, bebidas y tabaco", "C", ["023 - 025", "026", "027", "028, 032, 035", "029", "030, 031", "033", "034", "036"],
     ["Food and beverage and tobacco products"], ["C10", "C11", "C12"]),
    ("C2", "Textiles, confecciones y cuero", "C", ["037, 038", "039"],
     ["Textile mills and textile product mills", "Apparel and leather and allied products"], ["C13", "C14", "C15"]),
    ("C3", "Madera", "C", ["040"], ["Wood products"], ["C16"]),
    ("C4", "Papel y cartón", "C", ["041"], ["Paper products"], ["C17"]),
    ("C5", "Impresión", "C", ["042"], ["Printing and related support activities"], ["C18"]),
    ("C6", "Refinación de petróleo", "C", ["043, 044"], ["Petroleum and coal products"], ["C19"]),
    ("C7", "Químicos y farmacéuticos", "C", ["045 - 047"], ["Chemical products"], ["C20", "C21"]),
    ("C8", "Caucho y plástico", "C", ["048"], ["Plastics and rubber products"], ["C22"]),
    ("C9", "Minerales no metálicos", "C", ["049"], ["Nonmetallic mineral products"], ["C23"]),
    ("C10", "Metalurgia y productos metálicos", "C", ["050, 051"], ["Primary metals", "Fabricated metal products"], ["C24", "C25"]),
    ("C11", "Equipo eléctrico y electrónico", "C", ["052"],
     ["Computer and electronic products", "Electrical equipment, appliances, and components"], ["C26", "C27"]),
    ("C12", "Maquinaria y su reparación", "C", ["053, 057"], ["Machinery"], ["C28", "C33"]),
    ("C13", "Vehículos y equipo de transporte", "C", ["054"],
     ["Motor vehicles, bodies and trailers, and parts", "Other transportation equipment"], ["C29", "C30"]),
    ("C14", "Muebles", "C", ["055"], ["Furniture and related products"], ["C31"]),
    ("C15", "Otras manufacturas", "C", ["056"], ["Miscellaneous manufacturing"], ["C32"]),
    ("DE", "Electricidad, gas, agua y desechos", "D+E", ["058 - 060", "061", "062", "063, 064, 066", "065"],
     ["Utilities", "Waste management and remediation services"], ["D35", "E36", "E37", "E38", "E39"]),
    ("F", "Construcción", "F", ["067", "068", "069"], ["Construction"], ["F41", "F42", "F43"]),
    ("G", "Comercio", "G+H+I", ["070", "071"], ["Wholesale trade", "Retail trade"], ["G45", "G46", "G47"]),
    ("H1", "Transporte terrestre y por tubería", "G+H+I", ["072, 074"],
     ["Rail transportation", "Truck transportation", "Transit and ground passenger transportation", "Pipeline transportation"], ["H49"]),
    ("H2", "Transporte acuático", "G+H+I", ["073"], ["Water transportation"], ["H50"]),
    ("H3", "Transporte aéreo", "G+H+I", ["075"], ["Air transportation"], ["H51"]),
    ("H4", "Almacenamiento, apoyo y mensajería", "G+H+I", ["076", "077"],
     ["Warehousing and storage", "Other transportation and support activities"], ["H52", "H53"]),
    ("I", "Alojamiento y comida", "G+H+I", ["078 - 080"], ["Accommodation", "Food services and drinking places"], ["I55", "I56"]),
    ("J", "Información y comunicaciones", "J", ["081 - 084"], ["Information"], ["J58", "J59", "J60", "J61", "J62", "J63"]),
    ("K", "Financieras y seguros", "K", ["085 - 088"], ["Finance and insurance"], ["K64", "K65", "K66"]),
    ("L", "Inmobiliarias", "L", ["089"], ["Real estate"], ["L68"]),
    ("M", "Profesionales, científicas y técnicas", "M+N", ["090 - 093"],
     ["Professional, scientific, and technical services", "Management of companies and enterprises"],
     ["M69", "M70", "M71", "M72", "M73", "M74", "M75"]),
    ("N", "Administrativas y de apoyo", "M+N", ["094 - 097"],
     ["Administrative and support services", "Rental and leasing services and lessors of intangible assets"],
     ["N77", "N78", "N79", "N80", "N81", "N82"]),
    ("OPQ", "Adm. pública, educación y salud", "O+P+Q", ["098, 099", "100", "101", "102, 103"],
     ["Government", "Educational services", "Health care and social assistance"], ["O84", "P85", "Q86", "Q87", "Q88"]),
    ("RST", "Arte, otros servicios y hogares", "R+S+T", ["104 - 108", "109"],
     ["Arts, entertainment, and recreation", "Other services, except government"],
     ["R90", "R91", "R92", "R93", "S94", "S95", "S96", "T97", "T98"]),
]
GRUPO_DIV = {"A": "A", "B": "B", "C": "C", "D": "D+E", "E": "D+E", "F": "F", "G": "G+H+I", "H": "G+H+I", "I": "G+H+I", "J": "J",
             "K": "K", "L": "L", "M": "M+N", "N": "M+N", "O": "O+P+Q", "P": "O+P+Q", "Q": "O+P+Q", "R": "R+S+T", "S": "R+S+T", "T": "R+S+T"}


# ---- Valor agregado de Colombia (DANE, cuadro 3, suma de trimestres) ---------------------------------------------
def dane61(archivo):
    x = pd.read_excel(RAW / archivo, sheet_name="Cuadro 3", header=None)
    anios = x.iloc[11].astype(str).str.extract(r"(\d{4})")[0].ffill()
    d = {}
    for i in range(14, 100):
        cod = x.iloc[i, 2]
        if pd.notna(cod):
            s = pd.Series(x.iloc[i, 4:].values, index=anios.values[4:]).dropna()
            s = pd.to_numeric(s, errors="coerce")
            d[str(cod).strip()] = s.groupby(level=0).sum()[s.groupby(level=0).count() == 4]
    d = pd.DataFrame(d)
    d.index = d.index.astype(int)
    return d * 1e9  # miles de millones de pesos


col_va = dane61("anex-ProduccionCorriente-IIItrim2026.xlsx")
usados = [c for a in ACT for c in a[3]]
assert sorted(usados) == sorted(col_va.columns), set(col_va.columns) ^ set(usados)


# ---- Valor agregado de EE. UU. (BEA, millones de dólares) ----------------------------------------------------------
def bea(archivo, hoja, escala):
    ws = openpyxl.load_workbook(RAW / archivo, read_only=True)[hoja]
    filas = list(ws.iter_rows(values_only=True))
    enc = [i for i, r in enumerate(filas) if r[0] == "Line"][0]
    anios = [int(a) for a in filas[enc][3:] if a]
    d = {}
    for r in filas[enc + 1:]:
        if r[1]:
            nombre = re.sub(r"\\\d+\\$", "", r[1].strip())  # quita llamadas de nota como "Farms\1\"
            if nombre not in d:
                d[nombre] = pd.to_numeric(pd.Series(r[3:3 + len(anios)], index=anios), errors="coerce")
    return pd.DataFrame(d) * escala


us_va = bea("ValueAdded.xlsx", "TVA105-A", 1e6)
# Empleados por industria del BEA (cuadro 6.4D): misma clasificación que el valor agregado. Se usan solo para repartir,
# dentro de cada agrupación, los ocupados de la CPS; el cruce de la CPS con divisiones CIIU que publica ILOSTAT no es
# confiable dentro de la manufactura (p. ej. 1,0 millones en minerales no metálicos frente a 0,41 en el BEA).
us_emp_bea = bea("Section6All_xls.xlsx", "T60400D-A", 1e3)


# ---- Empleo y horas por división (ILOSTAT) ------------------------------------------------------------------------
def ilo(archivo, prefijo):
    d = pd.read_csv(RAW / archivo)
    d = d[(d.sex == "SEX_T") & d.classif1.str.match(prefijo + r"_ISIC4_[A-U]\d\d$")]
    return d.assign(div=d.classif1.str[-3:]).set_index(["time", "div"]).obs_value


emp = {"COL": ilo("ilo_EMP_TEMP_SEX_EC2_NB_A_COL.csv", "EC2"), "USA": ilo("ilo_EMP_TEMP_SEX_EC2_NB_A.csv", "EC2")}
hrs = {"COL": ilo("ilo_HOW_EC2_COL.csv", "EC2"), "USA": ilo("ilo_HOW_EC2_USA.csv", "EC2")}

# Totales por las 12 agrupaciones que usa el resto del informe
geih = pd.read_csv(RAW / "col_pib_geih_productividad_sector_series.csv", encoding="utf-8-sig")
geih["grupo"] = geih.sector_code.replace({"R+S": "R+S+T", "T": "R+S+T"})
tot = {"COL": geih.groupby(["anio", "grupo"]).ocupados.sum()}
eco = pd.read_csv(RAW / "ilo_EMP_TEMP_SEX_ECO_NB_A.csv")
eco = eco[(eco.sex == "SEX_T") & eco.classif1.str.match(r"ECO_ISIC4_[A-T]$")]
eco = eco.assign(grupo=eco.classif1.str[-1].map(GRUPO_DIV))
tot["USA"] = eco.groupby(["time", "grupo"]).obs_value.sum() * 1e3

tc = {}
for ind, col in [("PA.NUS.FCRF", "tcambio"), ("PA.NUS.PPP", "ppa")]:
    j = json.load(open(RAW / f"wdi_{ind}.json"))[1]
    tc[col] = {(r["countryiso3code"], int(r["date"])): r["value"] for r in j}

filas = []
for pais in ["COL", "USA"]:
    for a in ANIOS:
        e = emp[pais].loc[a]
        h = hrs[pais].loc[a].reindex(e.index)
        g = e.index.str[0].map(GRUPO_DIV)
        esc = (tot[pais].loc[a] / e.groupby(g).sum()).reindex(g).values  # lleva cada agrupación al total del informe
        e_esc = e * esc
        if pais == "USA":  # reparto dentro de cada agrupación con los empleados del BEA
            b = pd.Series({c: us_emp_bea.loc[a, ind].sum() for c, _, _, _, ind, _ in ACT})
            gr = pd.Series({c: gg for c, _, gg, _, _, _ in ACT})
            emp_us = b / b.groupby(gr).transform("sum") * gr.map(tot["USA"].loc[a])
        for cod, nombre, grupo, ccn, ind, divs in ACT:
            va = col_va.loc[a, ccn].sum() if pais == "COL" else us_va.loc[a, ind].sum()
            hmed = (e.reindex(divs) * h.reindex(divs)).sum() / e.reindex(divs).sum()  # horas semanales medias
            ee = e_esc.reindex(divs).sum() if pais == "COL" else emp_us[cod]
            hh = ee * hmed * 52
            filas.append(dict(pais=pais, anio=a, codigo=cod, actividad=nombre, grupo=grupo, va=va, empleo=ee, horas=hh,
                              empleo_ilo_sin_escalar=e.reindex(divs).sum() * 1e3,
                              va_usd_tcambio=va / tc["tcambio"][(pais, a)], va_usd_ppa=va / tc["ppa"][(pais, a)]))
p = pd.DataFrame(filas)

# ---- Indicadores ---------------------------------------------------------------------------------------------------
def brecha(d):
    w = d.pivot_table(index=["codigo"], columns="pais", values=["va_usd_ppa", "va_usd_tcambio", "empleo", "horas", "va"], aggfunc="sum")
    r = pd.DataFrame(index=w.index)
    r["col_usd_ocupado_ppa"] = w.va_usd_ppa.COL / w.empleo.COL
    r["usa_usd_ocupado"] = w.va_usd_ppa.USA / w.empleo.USA
    r["trabajadores_col_por_1_usa_ppa"] = r.usa_usd_ocupado / r.col_usd_ocupado_ppa
    r["trabajadores_col_por_1_usa_tcambio"] = (w.va_usd_tcambio.USA / w.empleo.USA) / (w.va_usd_tcambio.COL / w.empleo.COL)
    r["horas_col_por_1_usa_ppa"] = (w.va_usd_ppa.USA / w.horas.USA) / (w.va_usd_ppa.COL / w.horas.COL)
    r["col_pct_empleo"] = 100 * w.empleo.COL / w.empleo.COL.sum()
    r["usa_pct_empleo"] = 100 * w.empleo.USA / w.empleo.USA.sum()
    r["col_pct_va"] = 100 * w.va.COL / w.va.COL.sum()
    r["usa_pct_va"] = 100 * w.va.USA / w.va.USA.sum()
    r["col_empleo_miles"] = w.empleo.COL / 1e3
    r["usa_empleo_miles"] = w.empleo.USA / 1e3
    return r


r25 = brecha(p[p.anio == 2025])
r3 = brecha(p)  # promedio 2023–2025: suma de valor agregado en dólares sobre suma de ocupados
info = pd.DataFrame([(a[0], a[1], a[2]) for a in ACT], columns=["codigo", "actividad", "grupo"]).set_index("codigo")
res = info.join(r25).join(r3[["trabajadores_col_por_1_usa_ppa"]].rename(columns={"trabajadores_col_por_1_usa_ppa": "trabajadores_ppa_prom_2023_2025"}))
# Ocupados de la GEIH en la muestra de ILOSTAT sin escalar, para señalar celdas con poco empleo
res["col_empleo_ilo_miles"] = p[(p.pais == "COL") & (p.anio == 2025)].set_index("codigo").empleo_ilo_sin_escalar / 1e3
res = res.reset_index()
res.to_csv(OUT / "desagregado.csv", index=False)

# Control: con todas las actividades, la brecha total debe ser la del informe (3,96 trabajadores PPA)
t = p[p.anio == 2025].groupby("pais")[["va_usd_ppa", "empleo"]].sum()
print("Total PPA:", round((t.va_usd_ppa.USA / t.empleo.USA) / (t.va_usd_ppa.COL / t.empleo.COL), 2))
pd.set_option("display.width", 220)
print(res[["codigo", "actividad", "trabajadores_col_por_1_usa_ppa", "trabajadores_ppa_prom_2023_2025", "trabajadores_col_por_1_usa_tcambio",
           "horas_col_por_1_usa_ppa", "col_pct_empleo", "usa_pct_empleo", "col_empleo_miles"]].round(2).sort_values("trabajadores_col_por_1_usa_ppa").to_string(index=False))

# ---- Hoja de Excel -------------------------------------------------------------------------------------------------
xl = OUT / "Tablas_ColVsUSA.xlsx"
hoja = res.rename(columns={
    "codigo": "Código", "actividad": "Actividad", "grupo": "Agrupación (12)",
    "col_usd_ocupado_ppa": "Colombia: USD PPA por ocupado 2025", "usa_usd_ocupado": "EE. UU.: USD por ocupado 2025",
    "trabajadores_col_por_1_usa_ppa": "Trabajadores colombianos por 1 de EE. UU. (PPA, 2025)",
    "trabajadores_col_por_1_usa_tcambio": "Trabajadores colombianos por 1 de EE. UU. (tasa de cambio, 2025)",
    "horas_col_por_1_usa_ppa": "Horas colombianas por 1 de EE. UU. (PPA, 2025)",
    "trabajadores_ppa_prom_2023_2025": "Trabajadores colombianos por 1 de EE. UU. (PPA, promedio 2023-2025)",
    "col_pct_empleo": "Colombia: % del empleo", "usa_pct_empleo": "EE. UU.: % del empleo",
    "col_pct_va": "Colombia: % del valor agregado", "usa_pct_va": "EE. UU.: % del valor agregado",
    "col_empleo_miles": "Colombia: ocupados (miles)", "usa_empleo_miles": "EE. UU.: ocupados (miles)",
    "col_empleo_ilo_miles": "Colombia: ocupados ILOSTAT sin escalar (miles)"})
with pd.ExcelWriter(xl, engine="openpyxl", mode="a", if_sheet_exists="replace") as w:
    hoja.to_excel(w, sheet_name="Desagregado", index=False)
print("ok", OUT / "desagregado.csv")
