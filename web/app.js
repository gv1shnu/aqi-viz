import {
  addMonths,
  cityAverage,
  getPeriod,
  LATEST,
  mean,
  monthAverage,
  parseCsv,
  regionMonthAverage,
  usualForMonth,
  yearBefore,
} from "./averages.js";
import { drawChart } from "./chart.js";

// CPCB's bands: name and highest AQI.
const BANDS = [["Good", 50], ["Satisfactory", 100], ["Moderate", 200], ["Poor", 300], ["Very Poor", 400], ["Severe", 500]];

const $ = (id) => document.getElementById(id);
const whole = (value) => (value === null ? "–" : Math.round(value).toString());
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
/** "2026-03" -> "Mar 2026" */
const monthName = (month) => `${MONTHS[month.slice(5, 7) - 1]} ${month.slice(0, 4)}`;
const dayName = (day) =>
  new Date(`${day}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });

let rows, cities, years, latestDay;

/** Make an element: make("td", { className: "x" }, "text"). */
function make(tag, properties = {}, ...children) {
  const node = Object.assign(document.createElement(tag), properties);
  node.append(...children);
  return node;
}

function showHeadlines(city, period, averages, months) {
  const now = averages.get(city);
  const before = cityAverage(rows, city, yearBefore(period));
  const sorted = months.filter((month) => month.value !== null).sort((a, b) => a.value - b.value);
  const known = sorted.length < 6 ? [] : sorted; // two winter months cannot have a fair "best"
  const change = now === null || before === null ? null : Math.round((now / before - 1) * 100);
  const compared = change === null ? "not enough data to compare"
    : change === 0 ? `${city} is about the same now` : `${city} is ${Math.abs(change)}% ${change < 0 ? "lower" : "higher"} now`;
  const shown = [...averages.values()].filter((value) => value !== null).length;
  const items = [
    [`${city} average`, now, now === null ? "too few days of data" : "over the period"],
    ["NCR average", mean([...averages.values()]), `average of ${shown} cities`],
    ["Same dates a year earlier", before, compared],
    ["Worst month", known.at(-1)?.value ?? null, known.length ? monthName(known.at(-1).month) : "under 6 months of data"],
    ["Best month", known[0]?.value ?? null, known.length ? monthName(known[0].month) : "under 6 months of data"],
  ];
  $("headlines").replaceChildren(...items.map(([title, value, note]) => make("div", {},
    make("dt", {}, title), make("dd", { className: "value" }, whole(value)), make("dd", { className: "note" }, note))));
}

function showRanking(city, averages) {
  const sorted = [...averages].sort((a, b) => (b[1] ?? -1) - (a[1] ?? -1));
  const largest = sorted[0][1] ?? 1;
  $("ranking").replaceChildren(...sorted.map(([name, value]) => {
    const bar = make("span", { className: "bar" });
    bar.style.width = `${((value ?? 0) / largest) * 100}%`;
    const button = make("button", { type: "button", title: `Choose ${name}` },
      make("span", {}, name), make("span", { className: "value" }, whole(value)), bar);
    button.setAttribute("aria-pressed", name === city);
    button.addEventListener("click", () => { $("city").value = name; update(); });
    return make("li", {}, button);
  }));
}

function showMonths(city, months) {
  drawChart($("months"), months.map(({ month, value }) => {
    const usual = usualForMonth(rows, city, month);
    return {
      label: monthName(month).slice(0, 3),
      columnValue: value,
      lineValue: usual,
      tip: `${monthName(month)}: ${value === null ? "too few days" : whole(value)}, usually ${whole(usual)}`,
    };
  }), `Average AQI in ${city} for each month of the period`);
}

function bandCell(value) {
  if (value === null) return make("td", {}, "–");
  const band = BANDS.findIndex(([, highest]) => Math.round(value) <= highest);
  return make("td", { className: `band-${band}`, title: BANDS[band][0] }, whole(value));
}

function showTable(table, city, titles, valuesFor) {
  const head = make("tr", {}, ...["City", ...titles].map((title) => make("th", { scope: "col" }, title)));
  const body = cities.map((name) => make("tr", { className: name === city ? "chosen" : "" },
    make("th", { scope: "row" }, name), ...valuesFor(name).map(bandCell)));
  table.replaceChildren(make("thead", {}, head), make("tbody", {}, ...body));
}

function showBands() {
  $("bands").replaceChildren(...BANDS.map(([name, highest], i) =>
    make("li", { className: `band-${i}` }, `${name} ${i ? BANDS[i - 1][1] + 1 : 0}–${highest}`)));
}

function showHistory(city) {
  const months = [];
  for (let month = rows[0].date.slice(0, 7); month <= latestDay.slice(0, 7); month = addMonths(month, 1)) months.push(month);
  drawChart($("history"), months.map((month) => {
    const value = monthAverage(rows, city, month);
    const region = regionMonthAverage(rows, month);
    return {
      label: month.endsWith("-01") ? month.slice(0, 4) : "",
      columnValue: value,
      lineValue: region,
      tip: `${monthName(month)}: ${city} ${value === null ? "has too few days" : whole(value)}, NCR ${whole(region)}`,
    };
  }), `Average AQI in ${city} for every month since January 2021`);
}

function update() {
  const city = $("city").value;
  const choice = $("period").value;
  const period = getPeriod(choice, latestDay);
  const averages = new Map(cities.map((name) => [name, cityAverage(rows, name, period)]));
  const months = Array.from({ length: 12 }, (_, i) => addMonths(period.first.slice(0, 7), i))
    .map((month) => ({ month, value: monthAverage(rows, city, month) }));

  const words = choice === LATEST ? `${monthName(period.first.slice(0, 7))} to ${monthName(period.last.slice(0, 7))}` : choice;
  document.querySelectorAll(".words").forEach((node) => { node.textContent = words; });
  document.querySelectorAll("span.chosen").forEach((node) => { node.textContent = city; });

  showHeadlines(city, period, averages, months);
  showRanking(city, averages);
  showMonths(city, months);
  showTable($("month-table"), city, [...months.map(({ month }) => `${monthName(month).slice(0, 4)}${month.slice(2, 4)}`), "Average"],
    (name) => [...months.map(({ month }) => monthAverage(rows, name, month)), averages.get(name)]);
  showHistory(city);
  showTable($("year-table"), city, years, (name) => years.map((year) => cityAverage(rows, name, getPeriod(year, latestDay))));

  // Keep the choice in the address, so a link opens the same view.
  history.replaceState(null, "", `?${new URLSearchParams({ city, period: choice })}`);
}

async function start() {
  const reply = await fetch("data/delhi_ncr_aqi.csv");
  if (!reply.ok) throw new Error(`The data file returned ${reply.status}`);
  rows = parseCsv(await reply.text());
  latestDay = rows.at(-1).date;
  cities = [...new Set(rows.map((row) => row.city))].sort();
  years = [...new Set(rows.map((row) => row.date.slice(0, 4)))];

  const asked = new URLSearchParams(location.search);
  const fill = (select, options, wanted, usual) => {
    select.replaceChildren(...options.map((option) => new Option(option, option)));
    select.value = options.includes(wanted) ? wanted : usual;
    select.addEventListener("change", update);
  };
  fill($("city"), cities, asked.get("city"), "Delhi");
  fill($("period"), [LATEST, ...[...years].reverse()], asked.get("period"), LATEST);

  $("latest").textContent = `Latest bulletin: ${dayName(latestDay)}.`;
  if (!latestDay.endsWith("-12-31")) $("partial").textContent = `${latestDay.slice(0, 4)} runs only to ${dayName(latestDay)}.`;
  showBands();
  $("content").hidden = false;
  update();
  window.addEventListener("resize", update);
}

start().catch((error) => {
  console.error(error);
  $("problem").textContent = "The data could not be loaded. Please try again later.";
  $("problem").hidden = false;
});
