import io
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from typing import List
from app.schemas.models import TranscriptSegment, MessageAppealCategory

def generate_excel_report(
    segments: List[TranscriptSegment],
    creator_name: str,
    video_title: str,
) -> io.BytesIO:
    wb = openpyxl.Workbook()

    # --- SHEET 1: CODING SHEET ---
    ws1 = wb.active
    ws1.title = "Coding Sheet"

    total_segments = len(segments)

    bold_font = Font(bold=True)
    bold_font_lg = Font(bold=True, size=14)
    bold_font_md = Font(bold=True, size=12)
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    align_wrap = Alignment(wrap_text=True, vertical="center", horizontal="left")
    align_wrap_center = Alignment(wrap_text=True, vertical="center", horizontal="center")
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    header_fill = PatternFill(start_color="D9D9D9", end_color="D9D9D9", fill_type="solid")

    # Row 1: Title
    ws1.merge_cells('A1:J1')
    ws1['A1'] = f"CODING SHEET – Analisis Isi Message Appeals dalam Konten Edukasi Keuangan di YouTube {creator_name}"
    ws1['A1'].font = bold_font_lg
    ws1['A1'].alignment = align_center

    # Row 2: Metadata
    ws1.merge_cells('A2:J2')
    ws1['A2'] = f"Judul Video: {video_title}  |  Kanal: {creator_name}  |  Coder: "
    ws1['A2'].font = bold_font_md
    ws1['A2'].alignment = align_center

    # Row 3: Group headers (only for appeal columns)
    ws1['E3'] = "Rational Appeals"
    ws1.merge_cells('E3:F3')
    ws1['G3'] = "Emotional Appeals"
    ws1.merge_cells('G3:H3')
    ws1['I3'] = "Moral Appeals"

    # Row 4: Sub-headers
    ws1['A4'] = "No"
    ws1['B4'] = "Waktu"
    ws1['C4'] = "Pernyataan (Unit Pencatatan)"
    ws1['D4'] = "Unsur Edukasi\nKeuangan"
    ws1['E4'] = "Informasi /\nData"
    ws1['F4'] = "Tips\nPraktis"
    ws1['G4'] = "Fear\n(Ketakutan)"
    ws1['H4'] = "Hope\n(Harapan)"
    ws1['I4'] = "Konsekuensi\nMoral"
    ws1['J4'] = "Keterangan"

    ws1.row_dimensions[4].height = 32

    # Style rows 3-4
    for row in ws1.iter_rows(min_row=3, max_row=4, min_col=1, max_col=10):
        for cell in row:
            cell.font = bold_font
            cell.alignment = align_wrap_center
            cell.border = thin_border
            cell.fill = header_fill

    # Column widths
    ws1.column_dimensions['A'].width = 5
    ws1.column_dimensions['B'].width = 10
    ws1.column_dimensions['C'].width = 55
    ws1.column_dimensions['D'].width = 22
    ws1.column_dimensions['E'].width = 12
    ws1.column_dimensions['F'].width = 12
    ws1.column_dimensions['G'].width = 12
    ws1.column_dimensions['H'].width = 12
    ws1.column_dimensions['I'].width = 16
    ws1.column_dimensions['J'].width = 42

    # Data rows
    counts = {
        MessageAppealCategory.RATIONAL_DATA: 0,
        MessageAppealCategory.RATIONAL_TIPS: 0,
        MessageAppealCategory.EMOTIONAL_FEAR: 0,
        MessageAppealCategory.EMOTIONAL_HOPE: 0,
        MessageAppealCategory.MORAL: 0,
    }

    col_map = {
        MessageAppealCategory.RATIONAL_DATA: 5,   # E
        MessageAppealCategory.RATIONAL_TIPS: 6,   # F
        MessageAppealCategory.EMOTIONAL_FEAR: 7,  # G
        MessageAppealCategory.EMOTIONAL_HOPE: 8,  # H
        MessageAppealCategory.MORAL: 9,           # I
    }

    start_row = 5
    for idx, seg in enumerate(segments, 1):
        ws1.cell(row=start_row, column=1, value=idx).alignment = align_center
        ws1.cell(row=start_row, column=2, value=seg.waktu).alignment = align_center
        ws1.cell(row=start_row, column=3, value=seg.pernyataan).alignment = align_wrap
        ws1.cell(row=start_row, column=4, value=seg.unsur_edukasi_keuangan.value).alignment = align_wrap_center

        counts[seg.classification] += 1

        for col in range(5, 10):
            ws1.cell(row=start_row, column=col, value="")

        check_col = col_map.get(seg.classification)
        if check_col:
            ws1.cell(row=start_row, column=check_col, value="✓").alignment = align_center

        ws1.cell(row=start_row, column=10, value=seg.keterangan).alignment = align_wrap

        for col in range(1, 11):
            ws1.cell(row=start_row, column=col).border = thin_border

        start_row += 1

    # --- SHEET 2: REKAPITULASI ---
    ws2 = wb.create_sheet(title="Rekapitulasi")

    # Row 1: Title
    ws2.merge_cells('A1:F1')
    ws2['A1'] = f"REKAPITULASI – Frekuensi Message Appeals | Video: {video_title}"
    ws2['A1'].font = bold_font_lg
    ws2['A1'].alignment = align_center
    ws2.row_dimensions[1].height = 28

    # Row 2: Sub-metadata
    ws2.merge_cells('A2:F2')
    ws2['A2'] = f"Kanal: {creator_name}  |  Analisis Isi Kuantitatif Message Appeals  |  Total Unit Analisis: {total_segments}"
    ws2['A2'].font = bold_font_md
    ws2['A2'].alignment = align_center
    ws2.row_dimensions[2].height = 16

    # Row 3: Headers
    headers = ["No", "Kategori", "Sub-Kategori", "Frekuensi", "Persentase (%)", "Keterangan"]
    for col, header in enumerate(headers, 1):
        cell = ws2.cell(row=3, column=col, value=header)
        cell.font = bold_font
        cell.alignment = align_center
        cell.border = thin_border
        cell.fill = header_fill
    ws2.row_dimensions[3].height = 28

    ws2.column_dimensions['A'].width = 5
    ws2.column_dimensions['B'].width = 20
    ws2.column_dimensions['C'].width = 22
    ws2.column_dimensions['D'].width = 14
    ws2.column_dimensions['E'].width = 18
    ws2.column_dimensions['F'].width = 50

    rows_data = [
        (1, "Rational Appeal", "Informasi / Data",   counts[MessageAppealCategory.RATIONAL_DATA],  "Pernyataan berisi fakta, data statistik, angka objektif"),
        (2, "Rational Appeal", "Tips Praktis",        counts[MessageAppealCategory.RATIONAL_TIPS], "Langkah konkret/saran actionable berbasis logika"),
        (3, "Emotional Appeal","Fear (Ketakutan)",    counts[MessageAppealCategory.EMOTIONAL_FEAR],"Ancaman, risiko, gambaran negatif finansial"),
        (4, "Emotional Appeal","Hope (Harapan)",      counts[MessageAppealCategory.EMOTIONAL_HOPE],"Optimisme, gambaran positif masa depan finansial"),
        (5, "Moral Appeal",    "Konsekuensi Moral",   counts[MessageAppealCategory.MORAL],         "Penilaian perilaku benar/salah + tanggung jawab"),
    ]

    r_idx = 4
    sum_freq = 0
    for row_data in rows_data:
        ws2.cell(row=r_idx, column=1, value=row_data[0]).alignment = align_center
        ws2.cell(row=r_idx, column=2, value=row_data[1]).alignment = align_center
        ws2.cell(row=r_idx, column=3, value=row_data[2]).alignment = align_left
        ws2.cell(row=r_idx, column=4, value=row_data[3]).alignment = align_center

        freq = row_data[3]
        sum_freq += freq
        pct = (freq / total_segments * 100) if total_segments > 0 else 0
        ws2.cell(row=r_idx, column=5, value=f"{pct:.1f}%").alignment = align_center
        ws2.cell(row=r_idx, column=6, value=row_data[4]).alignment = align_wrap

        for col in range(1, 7):
            ws2.cell(row=r_idx, column=col).border = thin_border

        ws2.row_dimensions[r_idx].height = 22
        r_idx += 1

    # Total row
    ws2.merge_cells(start_row=r_idx, start_column=1, end_row=r_idx, end_column=3)
    cell_total = ws2.cell(row=r_idx, column=1, value="TOTAL")
    cell_total.font = bold_font
    cell_total.alignment = align_center

    cell_freq = ws2.cell(row=r_idx, column=4, value=sum_freq)
    cell_freq.font = bold_font
    cell_freq.alignment = align_center

    cell_pct = ws2.cell(row=r_idx, column=5, value="100.0%" if sum_freq > 0 else "0.0%")
    cell_pct.font = bold_font
    cell_pct.alignment = align_center

    for col in range(1, 7):
        ws2.cell(row=r_idx, column=col).border = thin_border

    ws2.row_dimensions[r_idx].height = 22

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output
