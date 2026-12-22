from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def _formatear_hoja(ws, cols_moneda: tuple[str, ...] = ()) -> None:
    """Aplica estilos corporativos, formato de moneda y autoajuste a una hoja."""
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    headers = {}
    for col_idx, cell in enumerate(ws[1], start=1):
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        headers[cell.value] = col_idx

    ws.freeze_panes = "A2"
    if ws.max_column > 0 and ws.max_row > 0:
        ws.auto_filter.ref = ws.dimensions

    indices_moneda = [headers[c] for c in cols_moneda if c in headers]
    for row in range(2, ws.max_row + 1):
        for col_idx in indices_moneda:
            cell = ws.cell(row=row, column=col_idx)
            if isinstance(cell.value, (int, float)):
                cell.number_format = "$#,##0.00"

    for col_idx in range(1, ws.max_column + 1):
        letra = get_column_letter(col_idx)
        max_len = 0
        for row in range(1, ws.max_row + 1):
            valor = ws.cell(row=row, column=col_idx).value
            if valor is not None:
                max_len = max(max_len, len(str(valor)))
        ws.column_dimensions[letra].width = min(max(max_len + 4, 14), 48)


def exportar_excel(
    facturas: list[dict],
    errores: list[dict],
    ruta_salida: Path = Path("output/consolidado_facturas.xlsx"),
) -> Path:
    """Genera un archivo Excel consolidado con detalle, resumen por proveedor y errores."""
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    df_detalle = pd.DataFrame(facturas)
    if not df_detalle.empty:
        orden_cols = [
            "numero_factura",
            "fecha_emision",
            "proveedor",
            "rut",
            "concepto",
            "monto_neto",
            "iva",
            "total",
            "archivo",
        ]
        df_detalle = df_detalle[[c for c in orden_cols if c in df_detalle.columns]]
        df_detalle = df_detalle.sort_values(by=["fecha_emision", "numero_factura"])

        df_resumen = (
            df_detalle.groupby(["proveedor", "rut"], as_index=False)
            .agg(
                cantidad_facturas=("numero_factura", "count"),
                monto_neto=("monto_neto", "sum"),
                iva=("iva", "sum"),
                total=("total", "sum"),
            )
            .sort_values(by="total", ascending=False)
        )

        # Fila de totales generales al final del resumen
        fila_total = pd.DataFrame(
            [
                {
                    "proveedor": "TOTAL GENERAL",
                    "rut": "",
                    "cantidad_facturas": int(df_resumen["cantidad_facturas"].sum()),
                    "monto_neto": round(df_resumen["monto_neto"].sum(), 2),
                    "iva": round(df_resumen["iva"].sum(), 2),
                    "total": round(df_resumen["total"].sum(), 2),
                }
            ]
        )
        df_resumen = pd.concat([df_resumen, fila_total], ignore_index=True)
    else:
        df_resumen = pd.DataFrame(
            columns=["proveedor", "rut", "cantidad_facturas", "monto_neto", "iva", "total"]
        )

    df_errores = (
        pd.DataFrame(errores)
        if errores
        else pd.DataFrame(columns=["archivo", "error"])
    )

    with pd.ExcelWriter(ruta_salida, engine="openpyxl") as writer:
        df_detalle.to_excel(writer, sheet_name="Detalle_Facturas", index=False)
        df_resumen.to_excel(writer, sheet_name="Resumen_Proveedores", index=False)
        df_errores.to_excel(writer, sheet_name="Errores", index=False)

        _formatear_hoja(writer.sheets["Detalle_Facturas"], ("monto_neto", "iva", "total"))
        _formatear_hoja(writer.sheets["Resumen_Proveedores"], ("monto_neto", "iva", "total"))
        _formatear_hoja(writer.sheets["Errores"])

        # Resaltar la última fila (TOTAL GENERAL) en Resumen_Proveedores
        ws_resumen = writer.sheets["Resumen_Proveedores"]
        if not df_detalle.empty:
            ultima_fila = ws_resumen.max_row
            total_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            total_font = Font(bold=True)
            for col_idx in range(1, ws_resumen.max_column + 1):
                cell = ws_resumen.cell(row=ultima_fila, column=col_idx)
                cell.fill = total_fill
                cell.font = total_font

    return ruta_salida