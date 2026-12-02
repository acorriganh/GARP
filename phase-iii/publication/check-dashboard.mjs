import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const html = readFileSync(process.argv[2], "utf8");
const supplied = html.match(/<script type="application\/json" id="chart-data">([^<]+)<\/script>/)?.[1];
const script = html.match(/<script>([\s\S]+?)<\/script>/)?.[1];
assert.ok(supplied && script);
const data = JSON.parse(supplied);
const children = [];
const select = { value: "delivery", change: null, addEventListener(event, handler) {
  assert.equal(event, "change");
  this.change = handler;
}};
const canvas = { append(item) { children.push(item); }, replaceChildren() { children.length = 0; } };
const document = {
  getElementById(id) { return {"panel-input": select, "comparative-chart": canvas,
                                "chart-data": {textContent: supplied}}[id]; },
  createElementNS(namespace, name) { return {name, attributes: {}, textContent: "",
                                              setAttribute(k,v) { this.attributes[k] = v; }}; },
};
runInNewContext(script, {document});
assert.ok(select.change);
for (const [view, expected] of Object.entries(data)) {
  select.value = view;
  select.change();
  assert.equal(children.find(node => node.name === "title").textContent, expected.title);
  const counts = children.filter(node => node.attributes.class === "bar-count").map(node => node.textContent);
  assert.deepEqual(counts, expected.rows.map(row => `${row.events}/${row.total}`));
  assert.ok(html.includes(`<h2>${expected.title}</h2>`));
}
console.log("Verified interactive view switching, dynamic counts and fallback tables.");
