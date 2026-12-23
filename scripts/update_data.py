"""Add every missing day since 1 January 2021 to data/delhi_ncr_aqi.csv."""

import csv
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import bulletin

FILE = Path(__file__).parent.parent / "data" / "delhi_ncr_aqi.csv"
COLUMNS = ["date", "city", "aqi", "category", "pollutant", "stations"]
START = date(2021, 1, 1)


def load():
    if not FILE.exists():
        return []
    with FILE.open(newline="") as file:
        return list(csv.DictReader(file))


def save(rows):
    rows.sort(key=lambda row: (row["date"], row["city"]))
    FILE.parent.mkdir(exist_ok=True)
    with FILE.open("w", newline="") as file:
        writer = csv.DictWriter(file, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check(rows, day):
    """Stop if a bulletin looks wrong, so bad numbers never reach the file."""
    cities = [row["city"] for row in rows]
    if len(cities) != len(set(cities)):
        raise ValueError(f"{day}: a city appears twice")
    if "Delhi" not in cities:
        raise ValueError(f"{day}: Delhi is missing, so the table was probably misread")
    for row in rows:
        if not 0 <= row["aqi"] <= 500:
            raise ValueError(f"{day}: AQI {row['aqi']} for {row['city']} is out of range")


def main():
    rows = load()
    have = {row["date"] for row in rows}
    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()

    day = START
    while day <= today:
        if day.isoformat() not in have:
            pdf = bulletin.download(day)
            if pdf is None:
                print(f"{day}: no bulletin")
            else:
                found = bulletin.read(pdf, day)
                check(found, day)
                rows += found
                save(rows)
                print(f"{day}: added {len(found)} cities")
        day += timedelta(days=1)

    latest = max(row["date"] for row in rows)
    print(f"Latest day in the file: {latest}")
    if date.fromisoformat(latest) < today - timedelta(days=4):
        sys.exit("No new bulletin for more than 4 days. Check whether CPCB moved its files.")


if __name__ == "__main__":
    main()
