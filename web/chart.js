// A column chart with a line over it, drawn as SVG.

const SVG = "http://www.w3.org/2000/svg";

function add(parent, tag, attributes, text) {
  const node = document.createElementNS(SVG, tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  parent.append(node);
  return node;
}

/** points: [{ label, columnValue, lineValue, tip }]. A null columnValue leaves a gap. */
export function drawChart(box, points, description) {
  const width = box.clientWidth;
  if (width < 100) return; // no room yet, for example while the window is opening
  const height = box.clientHeight;
  const left = 36;
  const bottom = height - 24;
  const largest = Math.max(...points.flatMap((p) => [p.columnValue ?? 0, p.lineValue ?? 0]));
  const top = Math.max(100, Math.ceil(largest / 100) * 100);
  const step = (width - left) / points.length;
  const x = (i) => left + i * step;
  const y = (value) => bottom - (value / top) * (bottom - 12);

  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", description);

  for (let value = 0; value <= top; value += 100) {
    add(svg, "line", { class: "grid", x1: left, x2: width, y1: y(value), y2: y(value) });
    add(svg, "text", { x: left - 6, y: y(value) + 4, "text-anchor": "end" }, value);
  }

  const gap = Math.max(1, step * 0.2);
  points.forEach((point, i) => {
    if (point.columnValue !== null) {
      add(svg, "rect", { class: "column", x: x(i) + gap / 2, y: y(point.columnValue), width: step - gap, height: bottom - y(point.columnValue), rx: Math.min(3, step / 6) });
    }
    if (point.label) add(svg, "text", { x: x(i) + step / 2, y: height - 6, "text-anchor": "middle" }, point.label);
  });

  const line = points
    .map((point, i) => (point.lineValue === null ? null : `${x(i) + step / 2},${y(point.lineValue)}`))
    .filter(Boolean);
  add(svg, "polyline", { class: "usual", points: line.join(" ") });

  const tip = document.createElement("div");
  tip.className = "tip";
  tip.hidden = true;
  points.forEach((point, i) => {
    const area = add(svg, "rect", { class: "hit", x: x(i), y: 0, width: step, height: bottom });
    area.addEventListener("pointerenter", () => {
      tip.textContent = point.tip;
      tip.hidden = false;
      const middle = x(i) + step / 2 - tip.offsetWidth / 2;
      tip.style.left = `${Math.max(0, Math.min(width - tip.offsetWidth, middle))}px`;
    });
  });
  svg.addEventListener("pointerleave", () => { tip.hidden = true; });

  box.replaceChildren(svg, tip);
}
