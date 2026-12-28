# Delhi NCR air quality

![Python](https://img.shields.io/badge/python-3.13-3776AB)
![Excel](https://img.shields.io/badge/excel-openpyxl-217346)
![PDF parsing](https://img.shields.io/badge/pdf%20parsing-pdfplumber-B5651D)
![JavaScript](https://img.shields.io/badge/javascript-no%20libraries-F7DF1E)
![Updates](https://img.shields.io/badge/updates-GitHub%20Actions-2088FF)

**Question:** How clean is the air across Delhi NCR, and is it getting better?

The measure is the Air Quality Index (AQI) from the Central Pollution Control Board (CPCB). It runs from 0 to 500, and lower is better.

Cities: Bahadurgarh, Delhi, Faridabad, Ghaziabad, Greater Noida, Gurugram, Meerut, Noida, Rohtak and Sonipat.

**[Open the live Excel sheet](https://www.vishnugandarapu.in/aqi-viz/)** or the [interactive charts](https://www.vishnugandarapu.in/aqi-viz/charts.html)

![Dashboard](dashboard.png)

**In Excel:** download [delhi-ncr-air-quality.xlsx](delhi-ncr-air-quality.xlsx) and pick a city and a period in the yellow cells. The data updates every other day at about 5 PM India time.

## What it shows (January 2021 to 22 December 2026)

- **The seasons matter most.** Delhi's average AQI is about 350 in November and under 100 in July and August.
- **It is not only Delhi.** In 2026, Greater Noida (197), Gurugram (193) and Ghaziabad (192) all had a higher average than Delhi (184).
- **Delhi changed little from 2021 to 2024,** staying between 204 and 209. It was 200 in 2025 and is 184 so far in 2026.

## Where things are

| Version | Where |
|---|---|
| Excel | `delhi-ncr-air-quality.xlsx`, built by `scripts/`. `index.html` shows it online |
| Interactive charts | `charts.html` and `web/` |

## How it was built

Each step is one commit, with a short note on what changed and why.

1. [Write the question first](steps/01-question.md)
2. [Read one bulletin](steps/02-read-one-bulletin.md)
3. [Test the awkward cells](steps/03-test-awkward-cells.md)
4. [Collect only the missing days](steps/04-collect-missing-days.md)
5. [Add every day since 2021](steps/05-data-since-2021.md)
6. [Put the data in Excel](steps/06-data-in-excel.md)
7. [Work out the averages](steps/07-averages.md)
8. [Compare the cities](steps/08-compare-cities.md)
9. [Compare the months](steps/09-compare-months.md)
10. [Show every city and month together](steps/10-city-month-table.md)
11. [Show every month since 2021](steps/11-every-month.md)
12. [Compare the years](steps/12-compare-years.md)
13. [Store the answers and take a picture](steps/13-store-answers.md)
14. [Update on a schedule](steps/14-schedule.md)
15. [Start the web page](steps/15-start-the-page.md)
16. [Work out the averages in the browser](steps/16-averages-in-javascript.md)
17. [Add the choices and headline numbers](steps/17-choices-on-the-page.md)
18. [Rank the cities on the page](steps/18-ranking-on-the-page.md)
19. [Draw the monthly chart](steps/19-chart-from-scratch.md)
20. [Add the coloured table to the page](steps/20-table-on-the-page.md)
21. [Add every month and every year](steps/21-history-on-the-page.md)
22. [Publish the page](steps/22-publish.md)
23. [Show the real Excel sheet](steps/23-the-real-sheet.md)

## Run it yourself

```
pip install -r requirements.txt
python scripts/update_data.py      # fetch missing days
python scripts/build_workbook.py   # rebuild the workbook
python scripts/fill_values.py      # needs LibreOffice
python -m http.server              # then open http://localhost:8000
```

## Limits

- AQI is one number for a whole city, set by its worst pollutant that day. An average of it is a summary, not what one person breathed.
- Delhi has over 50 stations. Sonipat, Rohtak and Bahadurgarh have one each.
- Several Haryana cities have long gaps in 2025. See [data/README.md](data/README.md).
- The dashboard shows what changed, not why.
