// Self-check for assets/kit/showhow-cast.js with a fake DOM and a recording timeline. Run:
//   node <skill-dir>/scripts/test_cast.mjs
// The look of each move is checked by rendering fixtures/cast-demo.
import { readFileSync } from "node:fs";

// A 1920x1080 frame; the character's box is 300x400 at (800, 500), its head 200x200 at (850, 520).
const rect = (x, y, w, h) => ({ left: x, top: y, width: w, height: h, right: x + w, bottom: y + h });
const frame = { getBoundingClientRect: () => rect(0, 0, 1920, 1080), getAttribute: (n) => ({ "data-width": "1920", "data-height": "1080" })[n] ?? null };
const node = (r, attrs = {}, opacity = "1") => ({ r, attrs, opacity, style: {}, getBoundingClientRect: () => r, getAttribute: (n) => attrs[n] ?? null, closest: () => frame });
const els = {
  "#b": node(rect(800, 500, 300, 400), { "data-pivots": '{"arm-r": "30% 6%"}' }, "0"),
  "#b-head": node(rect(850, 520, 200, 200)), "#b-arm-r": node(rect(1040, 700, 40, 120)), "#b-ear-l": node(rect(850, 520, 40, 40)),
  "#b-leg-l": node(rect(860, 860, 40, 40)), "#b-leg-r": node(rect(1000, 860, 40, 40)), "#b-eyes": node(rect(900, 600, 100, 20)),
  "#b-mouth-smile": node(rect(930, 660, 40, 10)), "#b-mouth-open": node(rect(930, 660, 40, 20), {}, "0"),
  "#b-mouth-flat": node(rect(930, 660, 40, 4), {}, "0"), "#b-mouth-frown": node(rect(930, 660, 40, 10), {}, "0"),
  "#button": node(rect(1500, 200, 100, 50)),
};
let keepClear = [];
frame.contains = () => true;
globalThis.document = { querySelector: (s) => els[s] || null, querySelectorAll: (s) => (s === "[data-keep-clear]" ? keepClear : []), body: frame };
globalThis.getComputedStyle = (n) => ({ opacity: n.opacity });
globalThis.window = globalThis;
eval(readFileSync(new URL("../assets/kit/showhow-cast.js", import.meta.url), "utf8"));

let calls = [];
const tl = { fromTo: (target, from, to, t) => calls.push({ target, from, to, t }) };
const fail = (m) => { console.error(m); process.exit(1); };
const last = (target, prop) => calls.filter((c) => c.target === target && prop in c.to).at(-1);

const b = window.showhowCast(tl, "#b");
b.enter(1, { from: "left", style: "hop" }).wave(2, { times: 2 }).wiggle(3, "ear-l");
b.hop(4).pose(5, { "arm-r": -60, head: 8 }).blink(5.5).mouth(6, "open").talk(6.2, { dur: 0.6 }).look(7, "left").nod(8).shake(8.7)
  .point(9.5, { at: "#button" }).idle(11, { dur: 3 }).exit(14, { to: "bottom-right" }).peek(15, { from: "bottom-left", hold: 2 })
  .enter(18, { style: "pop" }).face(19, "left").exit(20, { style: "pop" });

if (!calls.length) fail("no tweens written");
for (const c of calls) {
  if (c.to.immediateRender !== false) fail(`tween on ${c.target} at ${c.t} lacks immediateRender:false`);
  if (typeof c.t !== "number" || Number.isNaN(c.t)) fail(`tween on ${c.target} has no fixed time`);
  for (const [k, v] of Object.entries(c.to)) if (typeof v === "number" && Number.isNaN(v)) fail(`NaN ${k} on ${c.target} at ${c.t}`);
}
// pose memory: every arm tween starts where the one before it ended, and turns around the kit's pivot
const arm = calls.filter((c) => c.target === "#b-arm-r");
if (!arm.every((c) => c.to.transformOrigin === "30% 6%")) fail("an arm move ignores the kit's pivot");
for (let i = 1; i < arm.length; i++) if (arm[i].from.rotation !== arm[i - 1].to.rotation) fail(`arm jumps at ${arm[i].t}: ${arm[i - 1].to.rotation} -> ${arm[i].from.rotation}`);
// point at the button (up and to the right of the shoulder) raises the arm to the right: a negative angle
const pointed = arm.find((c) => c.t === 9.5);
if (!(pointed && pointed.to.rotation < -90 && pointed.to.rotation > -180)) fail(`point aims wrong: ${pointed.to.rotation}`);
// the hidden character starts at its CSS opacity 0 and enters visible
const firstShow = calls.find((c) => c.target === "#b" && "opacity" in c.to);
if (firstShow.from.opacity !== 0 || firstShow.to.opacity !== 1) fail("entrance opacity does not start from the CSS value");
// mouths: hidden shapes start hidden, the talk ends on a smile
if (calls.find((c) => c.target === "#b-mouth-open").from.opacity !== 0) fail("a hidden mouth shape does not start hidden");
if (last("#b-mouth-smile", "opacity").to.opacity !== 1 || last("#b-mouth-open", "opacity").to.opacity !== 0) fail("talk does not end on a smile");
// enter from the left starts fully off frame; peek from bottom-left leans the body out (+40 deg) with the head in frame
const enterFrom = calls.find((c) => c.target === "#b" && c.t === 1 && "x" in c.to && c.to.duration === 0);
if (!(enterFrom.to.x <= -1100)) fail(`enter from the left starts on screen: x ${enterFrom.to.x}`);
const peekIn = calls.find((c) => c.target === "#b" && c.t === 15 && c.to.duration > 0 && "x" in c.to);
const lean = calls.find((c) => c.target === "#b" && c.t === 15 && c.to.rotation === 40);
if (!lean || !peekIn) fail("peek from bottom-left does not lean 40 degrees");
// the head centre (950, 620) turned 40 deg around the feet (950, 900), then moved by the peek, lands near the corner
const a = (40 * Math.PI) / 180, vx = 0, vy = -280;
const hx = 950 + vx * Math.cos(a) - vy * Math.sin(a) + peekIn.to.x, hy = 900 + vx * Math.sin(a) + vy * Math.cos(a) + peekIn.to.y;
if (!(hx > 0 && hx < 120 && hy > 960 && hy < 1080)) fail(`peek head lands at ${hx.toFixed(0)},${hy.toFixed(0)}, not in the bottom-left corner`);
// the character ends where it was told: exited by pop (scale 0)
if (last("#b", "scaleY").to.scaleY !== 0) fail("exit pop does not shrink away");

// keep clear: resting over a marked element throws, naming it; outside its clip time it does not
calls = [];
keepClear = [Object.assign(node(rect(900, 450, 200, 60)), { id: "cap" })];
const c = window.showhowCast(tl, "#b");
try { c.enter(1); fail("an entrance over a data-keep-clear element did not throw"); } catch (e) { if (!/#cap/.test(e.message)) throw e; }
keepClear[0].closest = (s) => (s === "[data-start]" ? { getAttribute: (n) => ({ "data-start": "5", "data-duration": "2" })[n] } : frame);
c.enter(1);
// a caption that appears during a peek's hold is caught too
keepClear = [Object.assign(node(rect(0, 900, 300, 60)), { id: "late", closest: (s) => (s === "[data-start]" ? { getAttribute: (n) => ({ "data-start": "3", "data-duration": "2" })[n] } : frame) })];
try { window.showhowCast(tl, "#b").peek(1, { from: "bottom-left", hold: 3 }); fail("a peek holding over a later caption did not throw"); } catch (e) { if (!/#late/.test(e.message)) throw e; }
keepClear = [];
// a scenario beat's wrong/right label (references/scenario.md) is kept clear: a person walking in to rest over it throws, naming it
keepClear = [Object.assign(node(rect(760, 460, 420, 120)), { id: "wr-label" })];
try { window.showhowCast(tl, "#b").enter(1, { from: "right", style: "walk" }); fail("a person resting over a beat label did not throw"); } catch (e) { if (!/#wr-label/.test(e.message)) throw e; }
// the same label in another scene is never on screen with this one, whatever its time: it does not count
const otherScene = { contains: () => false };
keepClear = [Object.assign(node(rect(760, 460, 420, 120)), { id: "rt-label", closest: (s) => (s === "[data-composition-id]" ? otherScene : null) })];
window.showhowCast(tl, "#b").enter(1, { from: "right", style: "walk" });
keepClear = [];

// facing survives a pop exit: a character that faced left comes back facing left
calls = [];
window.showhowCast(tl, "#b").enter(1).face(2, "left").exit(3, { style: "pop" }).enter(4, { style: "pop" });
if (last("#b", "scaleX").to.scaleX !== -1) fail("a pop exit lost the facing");

// carry. Coordinates are scenario-demo's real anchors: the sticky note's rest [60, 116] and hold [60, 30] (viewBox 120x128),
// and the office set's slots desk-right [1370, 682.3] (where the note starts) and desk-left [860, 682.3] (the target).
// The hand is the tip of #b-arm-r, a hand-width above the bottom of its box: (1060, 820 - 20) = (1060, 800) with the arm at 0.
// The note sits in the set's container (prop.py puts the set's layers and its props there): carry finds the set there.
const office = node(rect(0, 0, 1920, 1080), { "data-slots": "desk:1120,968 desk-left:860,682.3 desk-centre:1100,682.3 desk-right:1370,682.3" });
const container = { querySelector: (s) => (s === ":scope > [data-slots]" ? office : null) };
els["#note"] = Object.assign(node(rect(1310, 566.3, 120, 128), { "data-anchors": "60 116 60 30", viewBox: "0 0 120 128" }),
  { closest: (s) => (s === ":has(> [data-slots])" ? container : frame) });
// a prop outside any set's container is a named error, never another scene's set found somewhere in the document
els["[data-slots]"] = office;
els["#loose"] = Object.assign(node(rect(1310, 566.3, 120, 128), { "data-anchors": "60 116 60 30", viewBox: "0 0 120 128" }),
  { closest: (s) => (s === ":has(> [data-slots])" ? null : frame) });
try { window.showhowCast(tl, "#b").carry(2, { prop: "#loose", to: "desk-left" }); fail("a carry with no set beside the prop did not throw"); } catch (e) { if (!/#loose has no set/.test(e.message)) throw e; }
const ease = { none: (p) => p, "power2.inOut": (p) => (p < 0.5 ? 2 * p * p : 1 - 2 * (1 - p) * (1 - p)) };
// What a seek to time T shows: per target and property, the last tween written that has started, at its eased progress.
const at = (target, prop, T) => {
  let v = null;
  for (const c of calls) {
    if (c.target !== target || !(prop in c.to) || c.t > T) continue;
    const p = c.to.duration ? Math.min(1, (T - c.t) / c.to.duration) : 1;
    v = c.from[prop] + (c.to[prop] - c.from[prop]) * ease[c.to.ease ?? "none"](p);
  }
  return v;
};
const anchor = (T, [ax, ay]) => [1310 + ax + (at("#note", "x", T) ?? 0), 566.3 + ay + (at("#note", "y", T) ?? 0)];
const near = (got, want, what) => { if (Math.abs(got[0] - want[0]) > 0.01 || Math.abs(got[1] - want[1]) > 0.01) fail(`${what}: ${got} is not ${want}`); };
calls = [];
const k = window.showhowCast(tl, "#b");
k.carry(2, { prop: "#note", to: "desk-left", arm: "arm-r", dur: 1 }).mouth(4, "open");
near(anchor(1.9, [60, 116]), [1370, 682.3], "the note at 1.9s is not on its start anchor");
near(anchor(3, [60, 116]), [860, 682.3], "the note at 3s is not on the target anchor");
// attached to the hand for the whole carry: its hold anchor is on the hand at the start, and the offset to the body stays the same
near(anchor(2, [60, 30]), [1060, 800], "the hold anchor is not on the hand at the start");
const off = (T) => [at("#note", "x", T) - at("#b", "x", T), at("#note", "y", T) - at("#b", "y", T)];
for (const T of [2, 2.25, 2.5, 2.75, 3]) near(off(T), off(2), `the note slips off the hand at ${T}s`);
near(anchor(3, [60, 30]), [860, 682.3 - 86], "the hold anchor is not carried to the target");
// every part remembers its pose: the next move starts from where the carry left the body
k.move(4, { x: 0, y: 0 });
if (last("#b", "x").from.x !== at("#b", "x", 3)) fail("a move after a carry does not start from the carry's end");
// the same pose at 2.5s whether the timeline is sought forward or backward
const poseAt = (T) => JSON.stringify(["#b", "#note"].flatMap((tg) => ["x", "y"].map((pr) => at(tg, pr, T))));
const times = Array.from({ length: 17 }, (_, i) => i * 0.25), seen = {};
for (const T of times) seen[T] = poseAt(T);
for (const T of [...times].reverse()) if (poseAt(T) !== seen[T]) fail(`seeking backward changes the pose at ${T}s`);
if (poseAt(2.5) !== seen[2.5]) fail("the pose at 2.5s differs after seeking backward");
// a target under a data-keep-clear element throws, naming it; the character is clear of it, so it is the note that is caught
calls = [];
keepClear = [Object.assign(node(rect(930, 600, 100, 50)), { id: "label" })];
try { window.showhowCast(tl, "#b").carry(2, { prop: "#note", to: "desk-left", arm: "arm-r" }); fail("a carry onto a data-keep-clear element did not throw"); } catch (e) { if (!/#label/.test(e.message)) throw e; }
keepClear = [];

for (const bad of [() => b.pose(1, { tail: 10 }), () => window.showhowCast(tl, "#ghost"), () => b.mouth(1, "yell"), () => b.enter(1, { from: "middle" }), () => b.enter(1, { from: "top", style: "walk" }), () => b.look(1, "sideways")]) {
  try { bad(); fail("a missing part, character, shape or side did not throw"); } catch (e) { if (!/showhowCast/.test(e.message)) throw e; }
}
console.log("ok");
