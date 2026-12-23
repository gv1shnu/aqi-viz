# Step 4: Collect only the missing days

**What changed:** `scripts/update_data.py` finds days that are not in the file yet, fetches them, checks them and adds them.

**Look at:** `check()` and the loop in `main()`

**Why:** Because it looks for missing days instead of "today", it can run daily, every other day or after a month off and still end with the same file. Bad rows stop the script instead of slipping into the data.

**Try it:** What would go wrong if the script only fetched today?
