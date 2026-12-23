# Data

`delhi_ncr_aqi.csv` has one row per city per day, from 1 January 2021. `scripts/update_data.py` adds new days.

**Source:** daily AQI bulletins, Central Pollution Control Board (CPCB). The readings come from CPCB and state pollution control boards.

| Column | Meaning |
|---|---|
| date | Day of the bulletin (average of the 24 hours up to 4 PM) |
| city | City name |
| aqi | Air Quality Index, 0 to 500 |
| category | CPCB label, Good to Severe |
| pollutant | Pollutant or pollutants behind the index |
| stations | Monitoring stations that reported |

## Gaps

There is no bulletin for 1 January 2025. On some days CPCB lists no AQI for a city. The longest gaps are in 2025: Sonipat, Bahadurgarh, Rohtak and Faridabad are missing for much of January to October. These days are left out, never guessed.
