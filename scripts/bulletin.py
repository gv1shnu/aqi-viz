"""Download one CPCB daily AQI bulletin (a PDF) and read the Delhi NCR rows from it."""

import base64
import io
import re

import pdfplumber
import requests

URL = "https://cpcb.gov.in/backend/api/public-files"

# Spelling in the PDF (lower case) -> spelling we keep.
CITIES = {
    "bahadurgarh": "Bahadurgarh",
    "delhi": "Delhi",
    "faridabad": "Faridabad",
    "ghaziabad": "Ghaziabad",
    "greater noida": "Greater Noida",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "meerut": "Meerut",
    "noida": "Noida",
    "rohtak": "Rohtak",
    "sonipat": "Sonipat",
    "sonepat": "Sonipat",
}


def download(day):
    """Return the PDF for a day as bytes, or None if CPCB has not published it."""
    path = f"daily_aqi_bulletin/AQI_Bulletin_{day:%Y%m%d}.pdf"
    code = base64.b64encode(path.encode()).decode()
    reply = requests.get(URL, params={"code": code}, timeout=60)
    if reply.content.startswith(b"%PDF"):
        return reply.content
    if reply.status_code in (403, 404):
        return None
    reply.raise_for_status()
    raise ValueError(f"CPCB sent something that is not a PDF for {day}")


def clean(cell):
    """Join the lines inside a table cell."""
    return " ".join((cell or "").split())


def city_name(cell):
    """Return our spelling of a city, or None if it is not one of ours."""
    letters = re.sub(r"[^a-z ]", "", clean(cell).replace("_", " ").lower())
    return CITIES.get(letters.strip())


def first_number(cell):
    """'54/59' -> 54 and '85 * AQ' -> 85."""
    return int(re.match(r"\d+", clean(cell)).group())


def pollutants(cell):
    """The PDF prints small digits on a second line, so 'PM , O 2.5 3' means PM2.5 and O3."""
    text = clean(cell).upper()
    tests = [
        ("PM2.5", r"2\.5"),
        ("PM10", r"10"),
        ("O3", r"\bO\b|\bO3|OZONE"),
        ("CO", r"\bCO\b"),
        ("NO2", r"\bNO\b|\bNO2"),
        ("SO2", r"\bSO\b|\bSO2"),
        ("NH3", r"\bNH\b|\bNH3"),
    ]
    return ", ".join(name for name, pattern in tests if re.search(pattern, text))


def read(pdf_bytes, day):
    """Return one dictionary per city found in the bulletin."""
    rows = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        title = pdf.pages[0].extract_text()
        if f"{day:%b %d, %Y}" not in title:
            raise ValueError(f"The bulletin for {day} has a different date in its title")
        for page in pdf.pages:
            for table in page.extract_tables():
                for cells in table:
                    if len(cells) < 6 or not city_name(cells[1]):
                        continue
                    rows.append({
                        "date": day.isoformat(),
                        "city": city_name(cells[1]),
                        "aqi": first_number(cells[3]),
                        "category": clean(cells[2]),
                        "pollutant": pollutants(cells[4]),
                        "stations": first_number(cells[5]),
                    })
    return rows
