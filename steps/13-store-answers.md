# Step 13: Store the answers and take a picture

**What changed:** `scripts/fill_values.py` works out the formulas with LibreOffice, saves the answers in the workbook and saves `dashboard.png`.

**Look at:** `with_value()`

**Why:** Python writes formulas but not their answers. Excel fills them in on opening, but previews would show empty cells. The formulas are kept.

**Try it:** Delete the `<v>` part in `with_value()`, rebuild, and preview the file without opening Excel.
