"""Build delhi-ncr-air-quality.xlsx from data/delhi_ncr_aqi.csv.

The numbers on the Analysis and Dashboard sheets are Excel formulas, so you can
click any cell and see how it was worked out.
"""

import csv
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).parent.parent
CSV_FILE = ROOT / "data" / "delhi_ncr_aqi.csv"
WORKBOOK = ROOT / "delhi-ncr-air-quality.xlsx"

INK, GREY, BLUE, LIGHT = "191919", "666666", "257DE0", "BFBFBF"
# AQI bands from CPCB: name, lowest AQI, fill colour, text colour.
BANDS = [
    ("Good", 0, "2370CD", "FFFFFF"),
    ("Satisfactory", 51, "9DC8F7", INK),
    ("Moderate", 101, "E3E3E3", INK),
    ("Poor", 201, "F6B49C", INK),
    ("Very Poor", 301, "DC3C3D", "FFFFFF"),
    ("Severe", 401, "7F1D1E", "FFFFFF"),
]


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


def name(book, label, cells):
    """Give cells a name, so formulas read like words."""
    book.defined_names[label] = DefinedName(label, attr_text=cells)


def tidy(chart, legend=None):
    chart.roundedCorners = False
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.y_axis.scaling.min = 0
    chart.y_axis.number_format = "0"
    chart.graphical_properties = GraphicalProperties(noFill=True)
    chart.graphical_properties.line.noFill = True
    for axis in (chart.x_axis, chart.y_axis):
        axis.majorTickMark = "none"
        axis.graphicalProperties = GraphicalProperties()
    chart.x_axis.graphicalProperties.line.solidFill = LIGHT
    chart.y_axis.graphicalProperties.line.noFill = True
    if chart.y_axis.majorGridlines:
        chart.y_axis.majorGridlines.spPr = GraphicalProperties()
        chart.y_axis.majorGridlines.spPr.line.solidFill = "E8E8E8"
    if legend:
        chart.legend.position = legend
        chart.legend.overlay = False
    else:
        chart.legend = None


def bars(sheet, value_columns, label_column, first, last, colors, kind="col"):
    """A bar chart whose first row (first - 1) holds the series names."""
    chart = BarChart()
    chart.type = kind
    chart.gapWidth = 40
    for column, color in zip(value_columns, colors):
        chart.add_data(Reference(sheet, min_col=column, min_row=first - 1, max_row=last), titles_from_data=True)
        chart.series[-1].graphicalProperties.solidFill = color
        chart.series[-1].graphicalProperties.line.noFill = True
    chart.set_categories(Reference(sheet, min_col=label_column, min_row=first, max_row=last))
    return chart


def line(sheet, column, first, last, color):
    chart = LineChart()
    chart.add_data(Reference(sheet, min_col=column, min_row=first - 1, max_row=last), titles_from_data=True)
    series = chart.series[0]
    series.smooth = False
    series.marker.symbol = "none"
    series.graphicalProperties.line.solidFill = color
    series.graphicalProperties.line.width = 20000
    return chart


def place(dashboard, chart, cell, width, height):
    chart.width, chart.height = width, height
    dashboard.add_chart(chart, cell)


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
    last = len(rows) + 1
    name(book, "d_date", f"Data!$A$2:$A${last}")
    name(book, "d_city", f"Data!$B$2:$B${last}")
    name(book, "d_aqi", f"Data!$C$2:$C${last}")


def add_period(book, analysis, dashboard, cities, years):
    """The two choices on the dashboard, and the dates they stand for."""
    put(dashboard, "B2", "How clean is the air across Delhi NCR?", bold=True, size=20)
    put(dashboard, "B3", '="Average Air Quality Index (AQI), lower is better. Latest bulletin: "&TEXT(MAX(d_date),"d mmmm yyyy")&". Source: CPCB."', color=GREY)
    put(dashboard, "B5", "City", bold=True, align="right")
    put(dashboard, "G5", "Period", bold=True, align="right")
    for cell, value in (("C5", "Delhi"), ("H5", "Last 12 months")):
        put(dashboard, cell, value, bold=True, size=12, color="0000FF", align="center", fill="FFFF99")
    dashboard.merge_cells("C5:E5")
    dashboard.merge_cells("H5:J5")
    put(dashboard, "L5", "Pick from the yellow cells.", color=GREY)

    put(analysis, "A1", "Working behind the dashboard", bold=True, size=14)
    put(analysis, "A3", "1. Choices", bold=True, size=12)
    put(analysis, "A4", "First day")
    put(analysis, "B4", '=IF(pick_period="Last 12 months",EDATE(DATE(YEAR(MAX(d_date)),MONTH(MAX(d_date)),1),-11),DATE(pick_period,1,1))', fmt="d mmm yyyy")
    put(analysis, "A5", "Last day")
    put(analysis, "B5", '=IF(pick_period="Last 12 months",MAX(d_date),MIN(MAX(d_date),DATE(pick_period,12,31)))', fmt="d mmm yyyy")
    put(analysis, "A6", "Hide an average below this share of days")
    put(analysis, "B6", 0.75, color="0000FF", fmt="0%")
    put(analysis, "A7", "Hide a month below this many days")
    put(analysis, "B7", 15, color="0000FF")
    put(analysis, "A8", "Period in words")
    put(analysis, "B8", '=TEXT(first_day,"mmm yyyy")&" to "&TEXT(last_day,"mmm yyyy")')

    put(analysis, "D3", "Lists for the yellow cells", bold=True, size=12)
    for i, city in enumerate(cities, 4):
        put(analysis, f"D{i}", city)
    for i, period in enumerate(["Last 12 months"] + years, 4):
        put(analysis, f"E{i}", period, align="left")
    name(book, "city_list", f"Analysis!$D$4:$D${3 + len(cities)}")
    name(book, "period_list", f"Analysis!$E$4:$E${4 + len(years)}")
    name(book, "pick_city", "Dashboard!$C$5")
    name(book, "pick_period", "Dashboard!$H$5")
    name(book, "first_day", "Analysis!$B$4")
    name(book, "last_day", "Analysis!$B$5")
    name(book, "min_share", "Analysis!$B$6")
    name(book, "min_days", "Analysis!$B$7")
    name(book, "period_words", "Analysis!$B$8")
    for cell, source in (("C5", "=city_list"), ("H5", "=period_list")):
        rule = DataValidation(type="list", formula1=source, allow_blank=False)
        rule.add(cell)
        dashboard.add_data_validation(rule)


def add_city_averages(analysis, cities):
    """Average AQI per city for the chosen period, hidden if too many days are missing."""
    put(analysis, "A22", "2. City averages for the period", bold=True, size=12)
    header(analysis, 23, 1, ["City", "Days", "Average AQI", "Sort key", "Rank"])
    first, last = 24, 23 + len(cities)
    for r, city in enumerate(cities, first):
        put(analysis, f"A{r}", city)
        put(analysis, f"B{r}", f'=COUNTIFS(d_city,A{r},d_date,">="&first_day,d_date,"<="&last_day)')
        put(analysis, f"C{r}", f'=IF(B{r}<min_share*(last_day-first_day+1),"few days",AVERAGEIFS(d_aqi,d_city,A{r},d_date,">="&first_day,d_date,"<="&last_day))', fmt="0", align="right")
        put(analysis, f"D{r}", f"=IF(ISNUMBER(C{r}),C{r},0)-ROW()/1000000", fmt="0.0000")
        put(analysis, f"E{r}", f"=RANK(D{r},$D${first}:$D${last})")
    # Same table, highest first. This feeds the bar chart.
    header(analysis, 23, 7, ["Label", "City", "Average AQI", "Chosen city", "Other cities"])
    for r in range(first, last + 1):
        match = f"MATCH({r - first + 1},$E${first}:$E${last},0)"
        put(analysis, f"H{r}", f"=INDEX($A${first}:$A${last},{match})")
        put(analysis, f"I{r}", f"=INDEX($C${first}:$C${last},{match})", fmt="0", align="right")
        put(analysis, f"G{r}", f'=H{r}&"  "&IF(ISNUMBER(I{r}),TEXT(I{r},"0"),I{r})')
        put(analysis, f"J{r}", f'=IF(AND(H{r}=pick_city,ISNUMBER(I{r})),I{r},"")', fmt="0")
        put(analysis, f"K{r}", f'=IF(AND(H{r}<>pick_city,ISNUMBER(I{r})),I{r},"")', fmt="0")


def add_months(analysis, cities):
    """Average AQI for every city in each of the 12 months of the period."""
    put(analysis, "A37", "3. City by month", bold=True, size=12)
    header(analysis, 38, 1, ["City"] + [None] * 12)
    put(analysis, "A39", "Month starts", color=GREY)
    for m in range(12):
        c = letter(2 + m)
        put(analysis, f"{c}39", f"=EDATE(first_day,{m})", color=GREY, fmt="d mmm yy")
        put(analysis, f"{c}38", f'=TEXT({c}39,"mmm yy")', bold=True, align="right")
    for r, city in enumerate(cities, 40):
        put(analysis, f"A{r}", city)
        for m in range(12):
            c = letter(2 + m)
            where = f'd_city,$A{r},d_date,">="&{c}$39,d_date,"<"&EDATE({c}$39,1)'
            put(analysis, f"{c}{r}", f'=IF(COUNTIFS({where})<min_days,"",AVERAGEIFS(d_aqi,{where}))', fmt="0")
    # The chosen city next to its usual level for that month of the year.
    put(analysis, "A53", "4. Chosen city by month", bold=True, size=12)
    header(analysis, 54, 1, ["Month", "This period", "Average of all years"])
    for m in range(12):
        r, c = 55 + m, letter(2 + m)
        put(analysis, f"A{r}", f'=TEXT({c}39,"mmm")')
        put(analysis, f"B{r}", f"=INDEX({c}$40:{c}${39 + len(cities)},MATCH(pick_city,$A$40:$A${39 + len(cities)},0))", fmt="0")
        put(analysis, f"C{r}", f"=SUMPRODUCT((d_city=pick_city)*(MONTH(d_date)=MONTH({c}$39))*d_aqi)/SUMPRODUCT((d_city=pick_city)*(MONTH(d_date)=MONTH({c}$39)))", fmt="0")


def add_headlines(analysis, dashboard, cities):
    """Five average numbers along the top."""
    last = 23 + len(cities)
    put(analysis, "A69", "5. Headline numbers", bold=True, size=12)
    before = 'd_city,pick_city,d_date,">="&EDATE(first_day,-12),d_date,"<="&EDATE(last_day,-12)'
    lines = [
        ("Chosen city, average AQI", f"=INDEX(C24:C{last},MATCH(pick_city,A24:A{last},0))"),
        ("Average of the cities shown", f"=AVERAGE(C24:C{last})"),
        ("Same dates a year earlier", f'=IF(COUNTIFS({before})<min_share*(last_day-first_day+1),"few days",AVERAGEIFS(d_aqi,{before}))'),
        ("Worst month", "=MAX(B55:B66)"),
        ("Best month", "=MIN(B55:B66)"),
        ("Months with data", "=COUNT(B55:B66)"),
    ]
    for r, (label, formula) in enumerate(lines, 70):
        put(analysis, f"A{r}", label)
        put(analysis, f"B{r}", formula, fmt="0", align="right")
    tiles = [
        ("B", "D", '=pick_city&" average"', "=Analysis!B70", '=period_words'),
        ("E", "G", "NCR average", "=Analysis!B71", f'="average of "&COUNT(Analysis!C24:C{last})&" cities"'),
        ("H", "J", "Same dates a year earlier", "=Analysis!B72", '=IF(COUNT(Analysis!B70,Analysis!B72)<2,"cannot compare",pick_city&" is "&TEXT(ABS(Analysis!B70/Analysis!B72-1),"0%")&IF(Analysis!B70<Analysis!B72," lower"," higher")&" now")'),
        ("K", "M", "Worst month", '=IF(Analysis!B75<6,"n/a",Analysis!B73)', '=IF(Analysis!B75<6,"under 6 months",INDEX(Analysis!A55:A66,MATCH(Analysis!B73,Analysis!B55:B66,0)))'),
        ("N", "O", "Best month", '=IF(Analysis!B75<6,"n/a",Analysis!B74)', '=IF(Analysis!B75<6,"under 6 months",INDEX(Analysis!A55:A66,MATCH(Analysis!B74,Analysis!B55:B66,0)))'),
    ]
    for start, end, title, value, note in tiles:
        put(dashboard, f"{start}7", title, size=9, color=GREY, align="left", fill="F5F5F5")
        put(dashboard, f"{start}8", value, bold=True, size=22, fmt="0", align="left", fill="F5F5F5")
        put(dashboard, f"{start}9", note, size=9, color=GREY, align="left", fill="F5F5F5")
        for r in (7, 8, 9):
            dashboard.merge_cells(f"{start}{r}:{end}{r}")
            dashboard[f"{start}{r}"].border = Border(left=Side(style="thick", color="FFFFFF"))
    dashboard.row_dimensions[8].height = 32


def add_ranking_chart(analysis, dashboard, cities):
    put(dashboard, "B11", '="Average AQI by city, "&period_words', bold=True, size=12)
    chart = bars(analysis, (10, 11), 7, 24, 23 + len(cities), (BLUE, LIGHT), kind="bar")
    chart.overlap = 100
    chart.x_axis.scaling.orientation = "maxMin"
    chart.y_axis.majorGridlines = None
    tidy(chart)
    chart.y_axis.delete = True
    place(dashboard, chart, "B12", 12.3, 8.2)


def add_month_chart(analysis, dashboard):
    put(dashboard, "I11", '=pick_city&": average AQI by month"', bold=True, size=12)
    chart = bars(analysis, (2,), 1, 55, 66, (BLUE,))
    tidy(chart, legend="t")
    chart += line(analysis, 3, 55, 66, INK)
    place(dashboard, chart, "I12", 12.8, 8.2)


def colour_by_band(sheet, cells):
    """Colour a cell by the AQI band its value falls in."""
    first = cells.split(":")[0]
    for i, (_, low, fill, text) in enumerate(BANDS):
        high = BANDS[i + 1][1] if i < 5 else 1000
        sheet.conditional_formatting.add(cells, FormulaRule(
            formula=[f"AND(ISNUMBER({first}),ROUND({first},0)>={low},ROUND({first},0)<{high})"],
            fill=PatternFill("solid", bgColor=fill), font=Font(color=text)))


def add_month_table(dashboard, cities):
    put(dashboard, "B28", '="Average AQI by city and month, "&period_words&" (blank = too few days)"', bold=True, size=12)
    columns = [letter(3 + i) for i in range(13)]
    put(dashboard, "B29", "City", bold=True, size=9, color=GREY)
    for i, c in enumerate(columns):
        put(dashboard, f"{c}29", f"=Analysis!{letter(2 + i)}38" if i < 12 else "Average", bold=True, size=9, color=GREY, align="center")
    for i in range(len(cities)):
        r = 30 + i
        put(dashboard, f"B{r}", f"=Analysis!A{40 + i}")
        for j, c in enumerate(columns):
            source = f"{letter(2 + j)}{40 + i}" if j < 12 else f"C{24 + i}"
            put(dashboard, f"{c}{r}", f"=Analysis!{source}", fmt="0", align="center")
    colour_by_band(dashboard, f"C30:O{29 + len(cities)}")
    put(dashboard, "B41", "AQI bands", size=9, color=GREY)
    for i, (label, low, fill, text) in enumerate(BANDS):
        high = BANDS[i + 1][1] - 1 if i < 5 else 500
        cell = f"{letter(3 + 2 * i)}41"
        put(dashboard, cell, f"{label} {low}-{high}", size=8, color=text, align="center", fill=fill)
        dashboard.merge_cells(f"{cell}:{letter(4 + 2 * i)}41")


def add_history(analysis, dashboard, first, last):
    """One row per month from January 2021 to the latest month."""
    months = (last.year - first.year) * 12 + last.month
    put(analysis, "A80", "6. Every month since January 2021", bold=True, size=12)
    header(analysis, 81, 1, ["Year label", "Chosen city", "NCR average", "Month starts"])
    for r in range(82, 82 + months):
        put(analysis, f"D{r}", f"=EDATE(DATE({first.year},1,1),{r - 82})", color=GREY, fmt="d mmm yy")
        put(analysis, f"A{r}", f'=IF(MONTH(D{r})=1,YEAR(D{r}),"")')  # label each January only
        dates = f'd_date,">="&D{r},d_date,"<"&EDATE(D{r},1)'
        put(analysis, f"B{r}", f'=IF(COUNTIFS(d_city,pick_city,{dates})<min_days,"",AVERAGEIFS(d_aqi,d_city,pick_city,{dates}))', fmt="0")
        put(analysis, f"C{r}", f"=AVERAGEIFS(d_aqi,{dates})", fmt="0")
    put(dashboard, "B43", '=pick_city&": average AQI in every month since January 2021 (gap = too few days)"', bold=True, size=12)
    chart = bars(analysis, (2,), 1, 82, 81 + months, (BLUE,))
    chart.x_axis.tickLblSkip = 1
    tidy(chart, legend="t")
    chart += line(analysis, 3, 82, 81 + months, INK)
    place(dashboard, chart, "B44", 25.6, 7.4)


def add_years(dashboard, cities, years, last):
    """Average AQI by city and calendar year."""
    put(dashboard, "B59", "Average AQI by city and year", bold=True, size=12)
    put(dashboard, "B60", "City", bold=True, size=9, color=GREY)
    for i, year in enumerate(years):
        c = letter(3 + i)
        put(dashboard, f"{c}60", year, bold=True, size=9, color=GREY, align="center")
        for r, city in enumerate(cities, 61):
            put(dashboard, f"B{r}", city)
            where = f'd_city,$B{r},d_date,">="&DATE({c}$60,1,1),d_date,"<="&DATE({c}$60,12,31)'
            days = f"MIN(MAX(d_date),DATE({c}$60,12,31))-DATE({c}$60,1,1)+1"
            put(dashboard, f"{c}{r}", f'=IF(COUNTIFS({where})<min_share*({days}),"few",AVERAGEIFS(d_aqi,{where}))', fmt="0", align="center")
    end = letter(2 + len(years))
    colour_by_band(dashboard, f"C61:{end}{60 + len(cities)}")
    put(dashboard, f"B{62 + len(cities)}", f'"few" = under 75% of days have data. {last.year} runs only to {last:%-d %B}.', size=9, color=GREY)


def main():
    with CSV_FILE.open(newline="") as file:
        rows = list(csv.DictReader(file))
    rows.sort(key=lambda row: (row["city"], row["date"]))

    book = Workbook()
    book.remove(book.active)
    cities = sorted({row["city"] for row in rows})
    first = date.fromisoformat(min(row["date"] for row in rows))
    last = date.fromisoformat(max(row["date"] for row in rows))
    years = list(range(first.year, last.year + 1))

    dashboard = book.create_sheet("Dashboard")
    analysis = book.create_sheet("Analysis")
    for sheet in (dashboard, analysis):
        sheet.sheet_view.showGridLines = False
    dashboard.column_dimensions["A"].width = 2
    dashboard.column_dimensions["B"].width = 15
    for i in range(3, 16):
        dashboard.column_dimensions[letter(i)].width = 8.6
    analysis.column_dimensions["A"].width = 38
    for i in range(2, 15):
        analysis.column_dimensions[letter(i)].width = 14
    analysis.column_dimensions["G"].width = 24

    add_data(book, rows)
    add_period(book, analysis, dashboard, cities, years)
    add_city_averages(analysis, cities)
    add_months(analysis, cities)
    add_headlines(analysis, dashboard, cities)
    add_ranking_chart(analysis, dashboard, cities)
    add_month_chart(analysis, dashboard)
    add_month_table(dashboard, cities)
    add_history(analysis, dashboard, first, last)
    add_years(dashboard, cities, years, last)

    dashboard.print_area = f"A1:P{62 + len(cities)}"
    dashboard.page_setup.fitToHeight = 1
    dashboard.page_setup.paperSize = 9
    dashboard.sheet_properties.pageSetUpPr.fitToPage = True

    book.calculation.fullCalcOnLoad = True  # Excel works everything out when it opens the file
    book.save(WORKBOOK)
    print(f"Saved {WORKBOOK.name} with {len(rows):,} rows")


if __name__ == "__main__":
    main()
