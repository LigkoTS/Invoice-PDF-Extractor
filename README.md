
# Invoice-PDF-Extractor

Herramienta en Python para procesar facturas en PDF por lotes, extraer sus campos clave mediante expresiones regulares, aislar automáticamente archivos corruptos o ilegibles y generar un reporte financiero consolidado en Excel.

Incluye un generador de facturas de prueba (`generar_facturas_demo.py`) para probar el flujo completo en segundos sin necesidad de documentos propios.

## Qué hace

- Recorre una carpeta completa de facturas PDF y extrae número de factura, fecha, proveedor, RUT, concepto, neto, IVA y total.
- Aísla automáticamente PDFs corruptos o con campos faltantes en una carpeta de cuarentena sin interrumpir el lote.
- Exporta un archivo Excel formateado con tres hojas:
  - `Detalle_Facturas`: listado completo ordenado por fecha y número.
  - `Resumen_Proveedores`: agrupación de montos y cantidad de facturas por proveedor con fila de `TOTAL GENERAL`.
  - `Errores`: registro detallado de los archivos que fallaron y el motivo.
- Registra cada ejecución en `logs/extractor.log` y permite configurar rutas por terminal (`argparse`).

## Resultados

### Resumen por proveedor

![Resumen financiero por proveedor en Excel](docs/resumen-proveedores.PNG)

### Detalle de facturas extraídas

![Detalle de facturas en Excel](docs/Detalle_Facturas.PNG)

## Estructura

- `main.py`: punto de entrada, argumentos CLI y configuración de logs.
- `generar_facturas_demo.py`: genera 15 facturas PDF válidas y 1 archivo corrupto para pruebas.
- `src/extractor.py`: lectura de PDFs con `pdfplumber`, extracción con `re` y manejo de cuarentena.
- `src/exporter.py`: consolidación con `pandas` y formato corporativo en `openpyxl`.

## Configuración y uso

1. Clona el repositorio y crea el entorno virtual:

   ```bash
   git clone git@github.com:LigkoTS/Invoice-PDF-Extractor.git
   cd Invoice-PDF-Extractor
   python -m venv venv
   ```

Activa el entorno virtual e instala las dependencias

# Windows (PowerShell)

.\venv\Scripts\Activate.ps1

# Linux / macOS

source venv/bin/activate

pip install -r requirements.txt
Genera el lote de facturas de prueba:

Bash
python generar_facturas_demo.py
Ejecuta el extractor:

# Ejecución estándar

python main.py

# Rutas personalizadas por terminal

python main.py --entrada input_pdfs --salida output/reporte.xlsx --cuarentena output/cuar
