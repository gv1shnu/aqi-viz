# Step 7: Work out the averages

**What changed:** An Analysis sheet with the averages as live Excel formulas, plus a Dashboard with two choices and five headline numbers.

**Look at:** Analysis!C24: `=IF(B24<min_share*(last_day-first_day+1),"few days",AVERAGEIFS(...))`

**Why:** Daily values stay on the Data sheet and the Dashboard shows only averages. An average is hidden when over a quarter of the days are missing, because a city with data only in winter would look unfairly bad.

**Try it:** Set Analysis!B6 to 0%, choose 2025, and see what happens to Sonipat.
