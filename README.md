Auditoría Operativa y Detección de Fugas de Dinero (SQL + Python)

1. Problema de negocio
Las operaciones comerciales y de distribución pueden perder rentabilidad de forma silenciosa cuando descuentos agresivos, precios desalineados o errores operativos generan líneas de venta con margen negativo.

Este proyecto busca detectar, clasificar y cuantificar estas fugas de dinero mediante limpieza y reglas de negocio en Python, consultas analíticas en SQLite y generación automatizada de reportes en Excel.

2. Tecnologías utilizadas
Python: procesamiento y limpieza de datos.
Pandas: transformación y análisis de información.
SQLite: almacenamiento y consultas SQL.
SQL: GROUP BY, CASE WHEN, CTE, JOIN y Window Functions.
Excel: generación de reportes ejecutivos.
Git y GitHub: control de versiones y publicación del proyecto.
3. Hallazgos clave
Fuga total identificada: Se detectaron $[FUGA_TOTAL] en pérdidas acumuladas por margen negativo, equivalentes al [FUGA_PCT]% de las ventas totales.
Líneas con alerta: Se identificaron [ALERTAS_TOTAL] líneas que requieren revisión.
Foco por región y categoría: La mayor concentración identificada corresponde a Central / Office Supplies, con una fuga estimada de $33,477.93.
Impacto de descuentos: Las ventas con descuentos superiores al 30% registraron una utilidad neta de -$125,000.54 y una fuga estimada de $127,731.32.
Subcategoría crítica: [SUBCATEGORIA_TOP], según el ranking de fugas acumuladas.
4. Recomendaciones accionables
Control de descuentos: Establecer límites máximos de descuento por categoría y exigir autorización cuando se superen los umbrales definidos.
Revisión de precios y márgenes: Auditar productos y subcategorías con recurrencia de profit < 0 para revisar precios y costos asociados.
Seguimiento regional: Priorizar el análisis de Central / Office Supplies por su concentración de pérdidas.
Automatización: Ejecutar el pipeline en cada corte operativo para actualizar los indicadores y detectar desviaciones oportunamente.
5. Estructura del proyecto

text
operativa-fugas-dinero/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   └── 01_exploracion_y_reglas.ipynb
│
├── sql/
│   └── auditoria_fugas.sql
│
├── src/
│   └── run_audit.py
│
├── reports/
│   └── reporte_auditoria.xlsx
│
├── requirements.txt
└── README.md

6. Cómo ejecutar el proyecto
Instalar dependencias

bash
pip install -r requirements.txt
Ejecutar la auditoría
Desde la raíz del proyecto:


bash
python src/run_audit.py
El programa procesa los datos originales, aplica las reglas de auditoría, actualiza la base SQLite y genera el reporte Excel.

7. Resultados generados
El archivo reports/reporte_auditoria.xlsx contiene cuatro hojas:

KPIs_Ejecutivos: indicadores generales de rentabilidad y alertas.
Fugas_Region_Categoria: análisis de pérdidas por región y categoría.
Fugas_Subcategoria: ranking de subcategorías por fuga estimada.
Detalle_Alertas: registros que requieren revisión.
8. Conclusión
El proyecto demuestra cómo combinar Python y SQL para transformar datos comerciales en información útil para la toma de decisiones.

La automatización permite identificar operaciones con margen negativo, analizar el impacto de los descuentos y priorizar las áreas que requieren controles adicionales de rentabilidad.

Objetivo: convertir datos operativos en hallazgos accionables para mejorar el control financiero y la rentabilidad del negocio.