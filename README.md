# Colombia frente a Estados Unidos: brecha de productividad laboral por actividad

## Fase actual: primer borrador (6 de diciembre de 2026)

`main.tex` es el informe breve: introducción, revisión de literatura, datos y método, brecha por sector en 2025, estructura del empleo y contrafactual, trayectoria 2010–2025 y conclusiones. Las secciones están en `Paper/sections/colvsusa/`.

## Overleaf

En el [proyecto de Overleaf](https://www.overleaf.com/project/6b16117552759e0c1f78e0ea), seleccionar `main.tex` y compilar con pdfLaTeX. Después de subir cambios a GitHub, abrir la integración de GitHub en Overleaf y traer los cambios al proyecto; para compartir lo hecho en Overleaf, enviarlo a GitHub desde el mismo panel.

## Estructura

```
main.tex                      informe (compilar dos veces con pdflatex desde esta carpeta)
Paper/configuracion.tex       formato institucional (copiado del boletín Melitz–Polanec)
Paper/sections/               Portada, NotaIA y colvsusa/S1–S7, Referencias
Paper/figures/colvsusa/       figuras (las genera scripts/colvsusa/03_figuras.py)
scripts/colvsusa/             01_construir_panel.py → 02_indicadores.py → 03_figuras.py
data/colvsusa/raw/            insumos descargados (DANE, BEA, ILOSTAT, Banco Mundial) y la serie GEIH del informe 01
data/colvsusa/tables/         panel y resultados (.csv) y Tablas_ColVsUSA.xlsx
Literatura/pdf/               PDF de la revisión de literatura y su texto extraído (no se versionan)
```

## Reproducir

```
python scripts/colvsusa/01_construir_panel.py
python scripts/colvsusa/02_indicadores.py
python scripts/colvsusa/03_figuras.py
pdflatex -interaction=nonstopmode main.tex   (dos veces)
```

## Fuentes

- Colombia: DANE, PIB por el enfoque de la producción, precios corrientes y volumen, 12 agrupaciones (anexos del III trimestre de 2026); ocupados y horas de la GEIH, tomados de `Outputs/tables/pib_geih_productividad_sector_series.csv` del repositorio principal (informe 01).
- Estados Unidos: BEA, `ValueAdded.xlsx` (TVA105 corriente, TVA106 real encadenado 2017; publicado el 30-sep-2026); ocupados y horas efectivas de la CPS por sección CIIU Rev. 4 vía ILOSTAT (BLS bloquea descargas automáticas).
- Conversión: Banco Mundial, PA.NUS.FCRF (tasa de cambio) y PA.NUS.PPP (PPA del PIB).

## Decisiones de medición

- 12 agrupaciones del DANE; R+S+T unidas (así las publica el DANE). Correspondencia NAICS → agrupaciones en `01_construir_panel.py`.
- Agregación de componentes en volumen con índices Törnqvist encadenados.
- Se reporta la brecha con tasa de cambio y con PPA del PIB; no hay PPA sectoriales recientes.
- La trayectoria se ancla en la brecha PPA de 2025 y se mueve con el crecimiento en volumen de cada país; sin 2020.
