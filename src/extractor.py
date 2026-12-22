import logging
import re
import shutil
from pathlib import Path

import pdfplumber

logger = logging.getLogger(__name__)

PATRONES = {
    "numero_factura": r"Numero Factura:\s*(.+)",
    "fecha_emision": r"Fecha Emision:\s*(\d{4}-\d{2}-\d{2})",
    "proveedor": r"Proveedor:\s*(.+)",
    "rut": r"RUT:\s*([\d.\-Kk]+)",
    "concepto": r"Concepto:\s*(.+)",
    "monto_neto": r"Monto Neto:\s*\$([\d,]+\.\d{2})",
    "iva": r"IVA \(19%\):\s*\$([\d,]+\.\d{2})",
    "total": r"Total a Pagar:\s*\$([\d,]+\.\d{2})",
}


def _parsear_monto(texto: str) -> float:
    """Convierte un monto formateado como '1,250.50' a float 1250.50."""
    return float(texto.replace(",", ""))


def extraer_factura(ruta_pdf: Path) -> dict:
    """Extrae los campos estructurados de una factura PDF."""
    texto_completo = []
    with pdfplumber.open(ruta_pdf) as pdf:
        for pagina in pdf.pages:
            texto_pagina = pagina.extract_text()
            if texto_pagina:
                texto_completo.append(texto_pagina)

    texto = "\n".join(texto_completo).strip()
    if not texto:
        raise ValueError("El PDF no contiene texto extraíble.")

    datos = {"archivo": ruta_pdf.name}
    campos_faltantes = []

    for campo, patron in PATRONES.items():
        coincidencia = re.search(patron, texto)
        if not coincidencia:
            campos_faltantes.append(campo)
            continue

        valor = coincidencia.group(1).strip()
        if campo in ("monto_neto", "iva", "total"):
            datos[campo] = _parsear_monto(valor)
        else:
            datos[campo] = valor

    if campos_faltantes:
        raise ValueError(f"Campos faltantes: {', '.join(campos_faltantes)}")

    return datos


def procesar_carpeta(
    carpeta_entrada: Path = Path("input_pdfs"),
    carpeta_cuarentena: Path = Path("output/cuarentena"),
) -> tuple[list[dict], list[dict]]:
    """
    Procesa todos los PDFs de una carpeta.
    Devuelve (facturas_validas, archivos_con_error).
    """
    archivos_pdf = sorted(carpeta_entrada.glob("*.pdf"))
    facturas_validas = []
    errores = []

    if not archivos_pdf:
        logger.warning("No se encontraron archivos PDF en %s", carpeta_entrada)
        return facturas_validas, errores

    for ruta_pdf in archivos_pdf:
        try:
            factura = extraer_factura(ruta_pdf)
            facturas_validas.append(factura)
            logger.info("OK: %s (%s)", ruta_pdf.name, factura["numero_factura"])
        except Exception as e:
            logger.error("ERROR en %s: %s", ruta_pdf.name, e)
            carpeta_cuarentena.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ruta_pdf, carpeta_cuarentena / ruta_pdf.name)
            errores.append({"archivo": ruta_pdf.name, "error": str(e)})

    return facturas_validas, errores