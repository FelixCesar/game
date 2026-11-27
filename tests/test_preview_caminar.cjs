// Ejecutar desde la raíz: node tests/test_preview_caminar.cjs
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const path = require("node:path");

const html = fs.readFileSync(path.join(__dirname, "../assets/art/personajes/preview_caminar.html"), "utf8");
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

async function verify(reducedMotion) {
  const elements = {}, calls = [], queue = [];
  function element(id) {
    const canvas = html.match(new RegExp(`<canvas id="${id}" width="(\\d+)" height="(\\d+)"`));
    return elements[id] ??= {
      textContent: "", handlers: {}, width: canvas ? Number(canvas[1]) : 0, height: canvas ? Number(canvas[2]) : 0,
      setAttribute(key, value) { this[key] = value; },
      addEventListener(key, callback) { this.handlers[key] = callback; },
      getContext() { return { clearRect() {}, drawImage(...args) { calls.push(args); } }; }
    };
  }
  class Image {
    constructor() { this.width = 2172; this.height = 724; }
    set src(value) { this.source = value; queueMicrotask(() => this.onload()); }
  }
  vm.runInNewContext(script, {
    Image, Promise, Error, Math,
    matchMedia: () => ({ matches: reducedMotion }),
    document: { querySelector: selector => element(selector.slice(1)), getElementById: element },
    requestAnimationFrame: callback => queue.push(callback)
  });
  await new Promise(resolve => setImmediate(resolve));
  function tick(time) {
    const callback = queue.shift();
    assert.ok(callback, "Debe programarse el siguiente frame");
    callback(time);
  }
  tick(0);
  assert.equal(element("position").textContent, "Pose 1 de 6");
  if (reducedMotion) {
    tick(1000);
    assert.equal(element("position").textContent, "Pose 1 de 6");
    assert.equal(element("toggle").textContent, "Reproducir");
    return;
  }
  for (let i = 1; i <= 6; i++) {
    tick(i * 100);
    assert.equal(element("position").textContent, `Pose ${i % 6 + 1} de 6`);
  }
  element("next").handlers.click(); tick(620);
  assert.equal(element("position").textContent, "Pose 2 de 6");
  assert.equal(element("toggle").textContent, "Reproducir");
  tick(3000);
  assert.equal(element("position").textContent, "Pose 2 de 6");
  element("previous").handlers.click(); tick(3100);
  element("previous").handlers.click(); tick(3200);
  assert.equal(element("position").textContent, "Pose 6 de 6");
  for (const [, x, y, w, h, dx, dy, dw, dh] of calls) {
    assert.ok(x >= 0 && y >= 0 && x + w <= 2172 && y + h <= 724);
    assert.equal(dw, w, "El ancho original debe conservarse sin reducción intermedia");
    assert.equal(dh, h, "El alto original debe conservarse sin reducción intermedia");
    assert.ok(dx >= 0 && dy >= 0 && dx + dw <= 362 && dy + dh <= 450);
    assert.equal(dy + dh, 430);
  }
  assert.equal(element("hombre").width, 362);
  assert.equal(element("mujer").height, 450);
}

(async () => {
  await verify(false);
  await verify(true);
  console.log("Preview: reloj, loop, pausa, paso manual, encuadres, apoyo y movimiento reducido correctos.");
})().catch(error => { console.error(error); process.exitCode = 1; });
