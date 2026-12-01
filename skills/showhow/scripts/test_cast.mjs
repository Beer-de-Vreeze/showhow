// Self-check for assets/kit/showhow-cast.js with a fake DOM and a recording timeline. Run:
//   node <skill-dir>/scripts/test_cast.mjs
// The look of each move is checked by rendering fixtures/cast-demo.
import { readFileSync } from "node:fs";

const parts = ["#b", "#b-head", "#b-arm-r", "#b-ear-l", "#b-leg-l", "#b-leg-r"];
const els = Object.fromEntries(parts.map((p) => [p, { getAttribute: (n) => (n === "data-pivots" ? '{"arm-r": "30% 6%"}' : null) }]));
globalThis.document = { querySelector: (s) => els[s] || null };
globalThis.window = globalThis;
eval(readFileSync(new URL("../assets/kit/showhow-cast.js", import.meta.url), "utf8"));

const calls = [];
const tl = { fromTo: (target, from, to, t) => calls.push({ target, from, to, t }) };
const b = window.showhowCast(tl, "#b");
b.hopIn(1); b.wave(2, { times: 2 }); b.wiggle(3, "ear-l"); b.hop(4); b.walkIn(5); b.peek(6); b.hopOut(8);

const fail = (m) => { console.error(m); process.exit(1); };
if (!calls.length) fail("no tweens written");
for (const c of calls) {
  if (c.to.immediateRender !== false) fail(`tween on ${c.target} at ${c.t} lacks immediateRender:false`);
  if (typeof c.t !== "number" || Number.isNaN(c.t)) fail(`tween on ${c.target} has no fixed time`);
}
const arm = calls.filter((c) => c.target === "#b-arm-r");
if (!arm.every((c) => c.to.transformOrigin === "30% 6%")) fail("wave ignores the kit's pivot");
if (arm.at(-1).to.rotation !== 0) fail("wave leaves the arm raised");
if (!calls.some((c) => c.target === "#b" && c.to.opacity === 1)) fail("an entrance does not make the character visible");
for (const bad of [() => b.wiggle(1, "tail"), () => window.showhowCast(tl, "#ghost")]) {
  try { bad(); fail("a missing part or character did not throw"); } catch (e) { if (!/showhowCast/.test(e.message)) throw e; }
}
console.log("ok");
