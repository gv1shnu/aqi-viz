# Step 19: Draw the monthly chart

**What changed:** `web/chart.js` draws columns with a line over them.

**Look at:** `y()` in `drawChart()`

**Why:** The whole chart rests on one small sum: turning an AQI value into a height in pixels. The scale always starts at zero, because columns are compared by their height.

**Try it:** Change the scale to start at 50 and see how the months seem to change.
