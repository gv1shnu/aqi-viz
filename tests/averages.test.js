// Run with: node --test tests/*.js
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { cityAverage, getPeriod, LATEST, monthAverage, parseCsv, yearBefore } from "../web/averages.js";

const rows = parseCsv(readFileSync(new URL("../data/delhi_ncr_aqi.csv", import.meta.url), "utf8"));

test("the last 12 months start on the first of a month", () => {
  assert.deepEqual(getPeriod(LATEST, "2027-01-05"), { first: "2026-02-01", last: "2027-01-05" });
});

test("a finished year ends on 31 December, the current one on the latest day", () => {
  assert.equal(getPeriod("2025", "2026-12-22").last, "2025-12-31");
  assert.equal(getPeriod("2026", "2026-12-22").last, "2026-12-22");
});

test("one year before a leap day is 28 February", () => {
  assert.equal(yearBefore({ first: "2023-03-01", last: "2024-02-29" }).last, "2023-02-28");
});

test("averages match the workbook, and thin years are hidden", () => {
  const year = getPeriod("2025", "2026-12-22");
  assert.equal(Math.round(cityAverage(rows, "Delhi", year)), 200);
  assert.equal(cityAverage(rows, "Sonipat", year), null);
  assert.equal(monthAverage(rows, "Sonipat", "2025-06"), null);
});
