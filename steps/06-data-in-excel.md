# Step 6: Put the data in Excel

**What changed:** `scripts/build_workbook.py` writes the CSV into a Data sheet.

**Look at:** `add_data()`

**Why:** A script builds the workbook, so it can be rebuilt whenever new data arrives. That also means changes belong in the script: edits made by hand in Excel are replaced at the next update.

**Try it:** Filter the Data sheet to find the highest AQI. Which city and day?
