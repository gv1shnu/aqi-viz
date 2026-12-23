"""Build delhi-ncr-air-quality.xlsx from data/delhi_ncr_aqi.csv.

The numbers on the Analysis and Dashboard sheets are Excel formulas, so you can
click any cell and see how it was worked out.
"""

import csv
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).parent.parent
CSV_FILE = ROOT / "data" / "delhi_ncr_aqi.csv"
WORKBOOK = ROOT / "delhi-ncr-air-quality.xlsx"

INK, GREY, BLUE, LIGHT = "191919", "666666", "257DE0", "BFBFBF"


# ---------- small helpers ----------

def put(sheet, cell, value, bold=False, size=10, color=INK, fmt=None, align=None, fill=None):
    c = sheet[cell]
    c.value = value
    c.font = Font(name="Arial", bold=bold, size=size, color=color)
    if fmt:
        c.number_format = fmt
    if align:
        c.alignment = Alignment(horizontal=align, vertical="center")
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    return c


def header(sheet, row, column, names):
    for i, text in enumerate(names):
        c = sheet.cell(row, column + i, text)
        c.font = Font(name="Arial", bold=True, size=10, color=INK)
        c.alignment = Alignment(horizontal="left" if i == 0 else "right")
        c.border = Border(bottom=Side(style="thin", color="999999"))


# ---------- sheets ----------

def add_data(book, rows):
    """Every daily value, one row per city per day."""
    sheet = book.create_sheet("Data")
    titles = ["date", "city", "aqi", "category", "pollutant", "stations"]
    for i, title in enumerate(titles, 1):
        c = sheet.cell(1, i, title)
        c.font = Font(name="Arial", bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="0F4A96")
    font = Font(name="Arial", size=10)
    for r, row in enumerate(rows, 2):
        values = [date.fromisoformat(row["date"]), row["city"], int(row["aqi"]),
                  row["category"], row["pollutant"], int(row["stations"])]
        for i, value in enumerate(values, 1):
            sheet.cell(r, i, value).font = font
        sheet.cell(r, 1).number_format = "yyyy-mm-dd"
    for column, width in zip("ABCDEF", (12, 15, 8, 14, 20, 10)):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:F{len(rows) + 1}"


def main():
    with CSV_FILE.open(newline="") as file:
        rows = list(csv.DictReader(file))
    rows.sort(key=lambda row: (row["city"], row["date"]))

    book = Workbook()
    book.remove(book.active)

    add_data(book, rows)

    book.calculation.fullCalcOnLoad = True  # Excel works everything out when it opens the file
    book.save(WORKBOOK)
    print(f"Saved {WORKBOOK.name} with {len(rows):,} rows")


if __name__ == "__main__":
    main()
