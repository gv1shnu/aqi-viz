// The arithmetic behind the page. The rules match the Excel workbook.

export const LATEST = "Last 12 months";
const MIN_SHARE = 0.75; // hide an average if under 75% of the days have data
const MIN_DAYS = 15; // hide a month with under 15 days of data

export function parseCsv(text) {
  const lines = text.trim().split("\n").slice(1);
  return lines.map((line) => {
    const [date, city, aqi] = line.split(",");
    return { date, city, aqi: Number(aqi) };
  });
}

const toDate = (text) => new Date(`${text}T00:00:00Z`);
const toText = (date) => date.toISOString().slice(0, 10);

function average(rows) {
  return rows.length ? rows.reduce((sum, row) => sum + row.aqi, 0) / rows.length : null;
}

export function addMonths(month, count) {
  const date = toDate(`${month}-01`);
  date.setUTCMonth(date.getUTCMonth() + count);
  return toText(date).slice(0, 7);
}

export function daysBetween(first, last) {
  return (toDate(last) - toDate(first)) / 86_400_000 + 1;
}

/** The dates a choice stands for: the last 12 months, or one calendar year. */
export function getPeriod(choice, latestDay) {
  if (choice === LATEST) {
    return { first: `${addMonths(latestDay.slice(0, 7), -11)}-01`, last: latestDay };
  }
  const yearEnd = `${choice}-12-31`;
  return { first: `${choice}-01-01`, last: yearEnd < latestDay ? yearEnd : latestDay };
}

/** Average for one city, or null if too many days are missing. */
export function cityAverage(rows, city, { first, last }) {
  const found = rows.filter((row) => row.city === city && row.date >= first && row.date <= last);
  return found.length < MIN_SHARE * daysBetween(first, last) ? null : average(found);
}

/** Average for one city in one month such as "2026-03", or null if there are too few days. */
export function monthAverage(rows, city, month) {
  const found = rows.filter((row) => row.city === city && row.date.startsWith(month));
  return found.length < MIN_DAYS ? null : average(found);
}

/** Average of every city and day in one month. */
export function regionMonthAverage(rows, month) {
  return average(rows.filter((row) => row.date.startsWith(month)));
}

/** Usual level for a month of the year, across all years. */
export function usualForMonth(rows, city, month) {
  return average(rows.filter((row) => row.city === city && row.date.slice(5, 7) === month.slice(5, 7)));
}

/** The same dates one year earlier. */
export function yearBefore({ first, last }) {
  const back = (day) => {
    const month = addMonths(day.slice(0, 7), -12);
    return `${month}-${month.endsWith("-02") && day.endsWith("-29") ? "28" : day.slice(8)}`;
  };
  return { first: back(first), last: back(last) };
}

/** Average of the city averages, leaving out the hidden ones. */
export function mean(values) {
  const known = values.filter((value) => value !== null);
  return known.length ? known.reduce((sum, value) => sum + value, 0) / known.length : null;
}
