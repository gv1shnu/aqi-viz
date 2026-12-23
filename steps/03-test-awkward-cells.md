# Step 3: Test the awkward cells

**What changed:** Three short tests, using cells copied from real bulletins. Run them with `python -m pytest`.

**Look at:** `test_pollutants_with_small_digits_on_the_next_line`

**Why:** In the PDF, the small 2.5 in PM2.5 lands on the next line, so "PM , O 2.5 3" means PM2.5 and O3. A test keeps that knowledge after you have forgotten it.

**Try it:** Break `first_number()` on purpose and run the tests.
