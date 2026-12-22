import argparse
import logging
from pathlib import Path

from src.exporter import exportar_excel
from src.extractor import procesar_carpeta


def configurar_logs() -> None:
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler("logs/extractor.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def parsear_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrae datos de facturas PDF en lote y genera un reporte consolidado en Excel."
    )
    parser.add_argument(
        "--entrada",
        type=Path,
        default=Path("input_pdfs"),
        help="Carpeta con los archivos PDF a procesar (default: input_pdfs).",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=Path("output/consolidado_facturas.xlsx"),
        help="Ruta del archivo Excel de salida (default: output/consolidado_facturas.xlsx).",
    )
    parser.add_argument(
        "--cuarentena",
        type=Path,
        default=Path("output/cuarentena"),
        help="Carpeta donde se copian los PDFs con error (default: output/cuarentena).",
    )
    return parser.parse_args()


def main() -> None:
    args = parsear_argumentos()
    configurar_logs()

    logging.info("Iniciando procesamiento desde: %s", args.entrada)
    facturas, errores = procesar_carpeta(
        carpeta_entrada=args.entrada,
        carpeta_cuarentena=args.cuarentena,
    )

    if not facturas and not errores:
        logging.warning("No se encontraron PDFs para procesar.")
        return

    ruta_excel = exportar_excel(facturas, errores, ruta_salida=args.salida)
    logging.info(
        "Proceso finalizado | Válidas: %d | Errores: %d | Reporte: %s",
        len(facturas),
        len(errores),
        ruta_excel,
    )


if __name__ == "__main__":
    main()