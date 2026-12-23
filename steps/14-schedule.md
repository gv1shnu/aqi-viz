# Step 14: Update on a schedule

**What changed:** A GitHub Action that runs at 5 PM India time every other day: fetch, check, rebuild, commit.

**Look at:** `.github/workflows/update.yml`

**Why:** Writing `*/2` for the day of the month would run on the 31st and again on the 1st, so the job starts daily and skips odd days by counting days. GitHub can start a scheduled job late when it is busy. If today's bulletin is not out yet, the next run picks it up.

**Try it:** Use the "Run workflow" button on the Actions tab.
