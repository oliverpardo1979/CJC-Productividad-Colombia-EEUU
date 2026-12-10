# Convenciones del proyecto

Informe breve del CJC que compara la productividad laboral por actividad de Colombia y Estados Unidos. El documento principal es `main.tex`.
Respetar `scripts/`, `data/`, `Paper/sections/` y `Paper/figures/`, con subcarpetas `colvsusa`.
Conservar el formato institucional de `Paper/configuracion.tex`; hacer cambios específicos con redefiniciones en `main.tex`.
Regenerar con `01_construir_panel.py`, `02_indicadores.py` y `03_figuras.py` (y `04_desagregado.py`, `05_figuras_desagregado.py` para las 34 actividades); compilar dos veces y revisar el PDF antes de entregar.
Entregar las tablas en Excel (`data/colvsusa/tables/Tablas_ColVsUSA.xlsx`).
Reportar siempre las dos conversiones (tasa de cambio y PPA); no presentar la PPA del PIB como PPA sectorial.
No leer la productividad de la administración pública, la educación y la salud como eficiencia: su valor agregado se mide por remuneraciones.
