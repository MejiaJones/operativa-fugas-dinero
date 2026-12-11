Auditoría Operativa y Detección de Fugas de Dinero (SQL + Python + Power BI)
1. Problema de negocio

Las operaciones comerciales y de distribución pueden perder rentabilidad de forma silenciosa cuando descuentos agresivos, precios desalineados o errores operativos generan líneas de venta con margen negativo.

Este proyecto busca detectar, clasificar y cuantificar estas fugas de dinero mediante limpieza y reglas de negocio en Python, consultas analíticas en SQLite, generación automatizada de reportes en Excel y visualización interactiva en Power BI.

## Vista previa del tablero en Power BI

![Tablero de Auditoría Operativa y Detección de Fugas de Dinero](dashboard/preview.png)

2. Tecnologías utilizadas
Python: procesamiento y limpieza de datos.
Pandas: transformación y análisis de información.
SQLite: almacenamiento y consultas SQL.
SQL: GROUP BY, CASE WHEN, CTE, JOIN y Window Functions.
Excel: generación automatizada de reportes ejecutivos.
Git y GitHub: control de versiones y publicación del proyecto.
Power BI: visualización interactiva y exploración de indicadores y fugas.
3. Hallazgos clave
Registros auditados: 9.977 líneas de venta.
Ventas totales: $2.296.195,59.
Utilidad neta: $286.241,42.
Fuga estimada: $156.113,34 en pérdidas acumuladas por margen negativo, equivalentes al 6,80% de las ventas totales.
Líneas con alerta: 2.016, correspondientes al 20,21% de los registros auditados.
Principales focos de fuga

Región y categoría:

La mayor concentración de pérdidas se encuentra en Central / Office Supplies, con una fuga estimada de $33.477,93, distribuida en 1.419 líneas de venta.

Subcategorías críticas:

Las tres subcategorías con mayor fuga estimada son:

Binders: $38.504,29.
Tables: $32.412,20.
Machines: $30.118,72.

En conjunto representan aproximadamente el 64,6% de la fuga estimada total.

Impacto de descuentos

El análisis por tramos de descuento identificó que las operaciones con descuentos superiores al 30% registraron una utilidad neta de -$125.000,54 y una fuga estimada de $127.731,32.

Este resultado evidencia una asociación importante entre descuentos elevados y deterioro de la rentabilidad.

4. Recomendaciones accionables
Control de descuentos: establecer límites máximos por categoría y exigir autorización cuando se superen los umbrales definidos.
Revisión de subcategorías críticas: priorizar Binders, Tables y Machines para investigar las causas de sus pérdidas.
Seguimiento regional: revisar especialmente las operaciones de Central / Office Supplies.
Control de márgenes: establecer márgenes mínimos de rentabilidad y generar alertas para las transacciones que incumplan los criterios.
Automatización: ejecutar el pipeline en cada corte operativo para actualizar los indicadores y detectar desviaciones oportunamente.
5. Estructura del proyecto
text
operativa-fugas-dinero/
│
├── dashboard/
│   ├── auditoria_fugas.pbix
│   └── preview.png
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
├── .gitignore
└── README.md

6. Cómo ejecutar el proyecto
Instalar dependencias
bash
pip install -r requirements.txt

Ejecutar la auditoría

Visualizar el tablero en Power BI

Abre el archivo `dashboard/auditoria_fugas.pbix` en Power BI Desktop para explorar los indicadores, filtros y focos de fuga de forma interactiva.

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

Adicionalmente, la carpeta `dashboard/` incluye:

- `auditoria_fugas.pbix`: tablero interactivo en Power BI para explorar fugas por región, categoría, subcategoría y tramos de descuento.
- `preview.png`: vista previa del tablero.

8. Conclusión

El análisis permitió identificar $156.113,34 en pérdidas acumuladas por margen negativo, equivalentes al 6,80% de las ventas totales.

Los resultados muestran que las pérdidas están concentradas principalmente en determinadas regiones, categorías y subcategorías, lo que permite priorizar las acciones de control y revisión comercial.

La automatización mediante Python y SQL, junto con la visualización en Power BI, facilita la actualización periódica de indicadores, la identificación de operaciones críticas y la generación de información útil para la toma de decisiones empresariales.

Objetivo: transformar datos operativos en hallazgos accionables para mejorar el control financiero y la rentabilidad del negocio.