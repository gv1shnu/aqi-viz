# Step 16: Work out the averages in the browser

**What changed:** `web/averages.js` reads the CSV and applies the same rules as the workbook. Tests compare the two.

**Look at:** `cityAverage()` and `tests/averages.test.js`

**Why:** The page and the workbook must never disagree. Keeping the arithmetic apart from the drawing makes it easy to test. Run the tests with `node --test tests/*.js`.

**Try it:** Change `MIN_SHARE` to 0 and see which test fails.
