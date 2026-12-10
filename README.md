# Colombia frente a Estados Unidos: brecha de productividad laboral por actividad

## Fase actual: primer borrador (6 de diciembre de 2026)

`main.tex` es el informe breve: introducción, revisión de literatura, datos y método, brecha por sector en 2025, estructura del empleo y contrafactual, trayectoria 2010–2025 y conclusiones. Las secciones están en `Paper/sections/colvsusa/`.

Análisis desagregado (9 de diciembre de 2026): brecha en 34 actividades con `04_desagregado.py` y cuatro figuras con `05_figuras_desagregado.py` (`fig_personas`, `fig_niveles_desag`, `fig_aporte_brecha`, `fig_brecha_bloques`). Todavía no está incorporado al texto del informe.

## Overleaf

En el [proyecto de Overleaf](https://www.overleaf.com/project/6b16117552759e0c1f78e0ea), seleccionar `main.tex` y compilar con pdfLaTeX. Después de subir cambios a GitHub, abrir la integración de GitHub en Overleaf y traer los cambios al proyecto; para compartir lo hecho en Overleaf, enviarlo a GitHub desde el mismo panel.

## Estructura

```
main.tex                      informe (compilar dos veces con pdflatex desde esta carpeta)
Paper/configuracion.tex       formato institucional (copiado del boletín Melitz–Polanec)
Paper/sections/               Portada, NotaIA y colvsusa/S1–S7, Referencias
Paper/figures/colvsusa/       figuras (las generan 03_figuras.py y 05_figuras_desagregado.py)
scripts/colvsusa/             01 → 02 → 03 (12 agrupaciones); 04 → 05 (34 actividades)
data/colvsusa/raw/            insumos descargados (DANE, BEA, ILOSTAT, Banco Mundial) y la serie GEIH del informe 01
data/colvsusa/tables/         panel y resultados (.csv) y Tablas_ColVsUSA.xlsx
Literatura/pdf/               PDF de la revisión de literatura y su texto extraído (no se versionan)
```

## Reproducir

```
python scripts/colvsusa/01_construir_panel.py
python scripts/colvsusa/02_indicadores.py
python scripts/colvsusa/03_figuras.py
python scripts/colvsusa/04_desagregado.py
python scripts/colvsusa/05_figuras_desagregado.py
pdflatex -interaction=nonstopmode main.tex   (dos veces)
```

## Fuentes

- Colombia: DANE, PIB por el enfoque de la producción, precios corrientes y volumen, 12 agrupaciones (anexos del III trimestre de 2026); ocupados y horas de la GEIH, tomados de `Outputs/tables/pib_geih_productividad_sector_series.csv` del repositorio principal (informe 01).
- Estados Unidos: BEA, `ValueAdded.xlsx` (TVA105 corriente, TVA106 real encadenado 2017; publicado el 30-sep-2026); ocupados y horas efectivas de la CPS por sección CIIU Rev. 4 vía ILOSTAT (BLS bloquea descargas automáticas).
- Desagregado: DANE cuadro 3 (61 agrupaciones); BEA TVA105 y empleados por industria (cuadro 6.4D); ocupados y horas por división CIIU de ILOSTAT (GEIH y CPS).
- Conversión: Banco Mundial, PA.NUS.FCRF (tasa de cambio) y PA.NUS.PPP (PPA del PIB).

## Decisiones de medición

- 12 agrupaciones del DANE; R+S+T unidas (así las publica el DANE). Correspondencia NAICS → agrupaciones en `01_construir_panel.py`.
- Agregación de componentes en volumen con índices Törnqvist encadenados.
- Se reporta la brecha con tasa de cambio y con PPA del PIB; no hay PPA sectoriales recientes.
- La trayectoria se ancla en la brecha PPA de 2025 y se mueve con el crecimiento en volumen de cada país; sin 2020.
- Desagregado: los ocupados de Colombia se reparten con las participaciones por división de ILOSTAT dentro de cada agrupación de la GEIH del informe 01; los de EE. UU., con los empleados del BEA dentro de cada sección de la CPS (el cruce CPS → división CIIU no es confiable en la manufactura). Las actividades con menos de 50 mil ocupados en Colombia quedan fuera de las figuras.
