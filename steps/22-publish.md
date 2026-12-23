# Step 22: Publish the page

**What changed:** A second GitHub Action puts the page online after each change and each data update.

**Look at:** `workflow_run` in `.github/workflows/pages.yml`

**Why:** A commit made by one GitHub Action does not start another Action. `workflow_run` is the link: when the data update finishes, the page is published again.

**Try it:** Find the first line that would need to change if the page needed one more file.
