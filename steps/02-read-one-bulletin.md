# Step 2: Read one bulletin

**What changed:** `scripts/bulletin.py` downloads one daily PDF from CPCB and picks out our ten cities.

**Look at:** `read()` and `city_name()`

**Why:** CPCB publishes a PDF each day, not a table you can download. The address holds the date in base64, a way of writing text as plain letters, so the script can build it. City names vary ("Greater_Noida", "Gurgaon"), so a small dictionary settles on one spelling.

**Try it:** Add your home city to `CITIES`. What does the PDF call it?
