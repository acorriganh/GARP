const input = document.getElementById("panel-input");
const canvas = document.getElementById("comparative-chart");
const data = JSON.parse(document.getElementById("chart-data").textContent);
const ns = "http://www.w3.org/2000/svg";
const colors = ["#697d8b", "#425f75", "#12615b"];

function element(name, settings, label = "") {
  const item = document.createElementNS(ns, name);
  for (const [key, value] of Object.entries(settings)) item.setAttribute(key, value);
  item.textContent = label;
  canvas.append(item);
}

function draw() {
  const chart = data[input.value];
  canvas.replaceChildren();
  element("title", {id: "chart-name"}, chart.title);
  element("desc", {id: "chart-description"}, chart.rows.map((row) =>
    `${row.label} ${row.events} out of ${row.total}`).join(". "));
  chart.rows.forEach((row, index) => {
    const y = 18 + index * 64;
    const width = row.total ? 285 * row.events / row.total : 0;
    element("text", {x: 4, y: y + 22, class: "bar-label"}, row.label);
    element("rect", {x: 135, y, width: 285, height: 34, fill: "#e7ecec", rx: 5});
    if (width > 0) element("rect", {x: 135, y, width, height: 34, fill: colors[index], rx: 5});
    element("text", {x: 438, y: y + 22, class: "bar-count"}, `${row.events}/${row.total}`);
  });
}

input.addEventListener("change", draw);
draw();
