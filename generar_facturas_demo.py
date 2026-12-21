import random
from datetime import datetime, timedelta
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

INPUT_DIR = Path("input_pdfs")

PROVEEDORES = [
    ("TechSupply SpA", "76.123.456-7"),
    ("Distribuidora Sur Ltda.", "77.987.654-3"),
    ("Logística BioBio S.A.", "96.456.789-1"),
    ("Insumos Oficina Express", "76.555.222-K"),
    ("Servicios Cloud Chile", "77.333.111-9"),
]

CONCEPTOS = [
    "Licencias de software anual",
    "Suministros de oficina y papelería",
    "Servicio de despacho y logística",
    "Equipamiento informático y periféricos",
    "Mantenimiento preventivo de servidores",
    "Insumos de bodega y embalaje",
]


def crear_factura_pdf(
    ruta: Path,
    numero: str,
    fecha: str,
    proveedor: str,
    rut: str,
    concepto: str,
    neto: float,
    iva: float,
    total: float,
) -> None:
    """Genera un archivo PDF con estructura estándar de factura."""
    c = canvas.Canvas(str(ruta), pagesize=letter)
    ancho, alto = letter

    # Encabezado
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, alto - 60, "FACTURA ELECTRONICA")

    c.setFont("Helvetica", 11)
    c.drawString(50, alto - 90, f"Numero Factura: {numero}")
    c.drawString(50, alto - 110, f"Fecha Emision: {fecha}")

    # Datos del proveedor
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, alto - 150, "Datos del Proveedor")
    c.setFont("Helvetica", 11)
    c.drawString(50, alto - 170, f"Proveedor: {proveedor}")
    c.drawString(50, alto - 190, f"RUT: {rut}")

    # Detalle
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, alto - 235, "Detalle")
    c.setFont("Helvetica", 11)
    c.drawString(50, alto - 255, f"Concepto: {concepto}")

    # Línea divisoria
    c.line(50, alto - 280, ancho - 50, alto - 280)

    # Totales
    c.setFont("Helvetica", 11)
    c.drawString(50, alto - 310, f"Monto Neto: ${neto:,.2f}")
    c.drawString(50, alto - 330, f"IVA (19%): ${iva:,.2f}")

    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, alto - 360, f"Total a Pagar: ${total:,.2f}")

    c.save()


def generar_lote_demo(cantidad: int = 15) -> None:
    """Crea un lote reproducible de facturas de prueba y un PDF corrupto."""
    INPUT_DIR.mkdir(exist_ok=True)
    random.seed(42)
    fecha_base = datetime(2026, 11, 1)

    for i in range(1, cantidad + 1):
        numero = f"FAC-2026-{i:04d}"
        fecha = (fecha_base + timedelta(days=random.randint(0, 45))).strftime("%Y-%m-%d")
        proveedor, rut = random.choice(PROVEEDORES)
        concepto = random.choice(CONCEPTOS)

        neto = round(random.uniform(50.0, 2500.0), 2)
        iva = round(neto * 0.19, 2)
        total = round(neto + iva, 2)

        ruta_pdf = INPUT_DIR / f"{numero}.pdf"
        crear_factura_pdf(ruta_pdf, numero, fecha, proveedor, rut, concepto, neto, iva, total)

    # Archivo corrupto intencional para probar resiliencia del extractor
    ruta_corrupta = INPUT_DIR / "factura_corrupta_999.pdf"
    ruta_corrupta.write_text("ESTE ARCHIVO NO ES UN PDF VALIDO - DATOS CORRUPTOS", encoding="utf-8")

    print(f"Listo: {cantidad} facturas válidas y 1 PDF corrupto creados en '{INPUT_DIR}/'.")


if __name__ == "__main__":
    generar_lote_demo()