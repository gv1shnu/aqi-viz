"""Work out the formulas with LibreOffice, store the answers, and save a picture of the dashboard.

A workbook written by Python holds formulas but no answers. Excel fills them in when it
opens the file, but previews (GitHub, Quick Look, phones) would show empty cells.
"""

import re
import subprocess
import tempfile
import zipfile
from datetime import datetime
from html import escape
from pathlib import Path

import pypdfium2
from openpyxl import load_workbook
from openpyxl.utils.datetime import to_excel
from PIL import Image, ImageChops

from build_workbook import ROOT, WORKBOOK

FORMULA = re.compile(r'<c r="([A-Z]+\d+)"([^>]*?)><f>(.*?)</f><v\s*(?:/>|></v>)</c>')


def convert(folder, kind):
    subprocess.run(["soffice", f"-env:UserInstallation=file://{folder}/profile", "--headless",
                    "--convert-to", kind, "--outdir", folder, str(WORKBOOK)], check=True, capture_output=True)
    return Path(folder) / f"{WORKBOOK.stem}.{kind}"


def with_value(match, sheet):
    cell, attributes, formula = match.groups()
    value = sheet[cell].value
    attributes = re.sub(r' t="\w+"', "", attributes)
    if isinstance(value, datetime):
        value = to_excel(value)
    if value is None or isinstance(value, str):
        if value and value.startswith("#"):
            raise ValueError(f"{sheet.title}!{cell} shows {value}")
        attributes += ' t="str"'
        value = escape(value or "")
    return f'<c r="{cell}"{attributes}><f>{formula}</f><v>{value}</v></c>'


def store_values(answers):
    done = WORKBOOK.with_suffix(".tmp")
    with zipfile.ZipFile(WORKBOOK) as old, zipfile.ZipFile(done, "w", zipfile.ZIP_DEFLATED) as new:
        for item in old.namelist():
            content = old.read(item)
            sheet = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", item)
            if sheet:
                page = answers.worksheets[int(sheet.group(1)) - 1]
                content = FORMULA.sub(lambda match: with_value(match, page), content.decode()).encode()
            new.writestr(item, content)
    done.replace(WORKBOOK)


def save_picture(pdf):
    picture = pypdfium2.PdfDocument(pdf)[0].render(scale=2).to_pil().convert("RGB")
    left, top, right, bottom = ImageChops.difference(picture, Image.new("RGB", picture.size, "white")).getbbox()
    picture.crop((left - 20, top - 20, right + 20, bottom + 20)).save(ROOT / "dashboard.png")


def main():
    with tempfile.TemporaryDirectory() as folder:
        store_values(load_workbook(convert(folder, "xlsx"), data_only=True))
        save_picture(convert(folder, "pdf"))
    print("Stored the values and saved dashboard.png")


if __name__ == "__main__":
    main()
