from pathlib import Path
from typing import List, Sequence
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

class ExportService:
    @staticmethod
    def exportar_excel(ruta_destino: str, titulo_hoja: str, encabezados: Sequence[str], filas: List[Sequence]) -> Path:
        wb = Workbook()
        ws = wb.active
        ws.title = titulo_hoja[:31]

        header_fill = PatternFill(start_color="1F538D", end_color="1F538D", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        ws.append(list(encabezados))
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        for fila in filas:
            ws.append(list(fila))

        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(max_len + 4, 14)

        destino = Path(ruta_destino)
        wb.save(destino)
        return destino