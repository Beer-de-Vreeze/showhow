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
globalThis.getComputedStyle = (n) => ({ opacity: n.opacity, display: "block", position: n.position, transformOrigin: n.transformOrigin ?? "0px 0px" });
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

// ---- acting (spec #84): a person kit with brows, eye shapes and hand shapes, each shown or hidden like the mouths
const shapes = { brows: ["flat", "up", "worry"], eyes: ["dot", "wide", "squint", "closed"], "hand-l": ["open", "grip", "point"], "hand-r": ["open", "grip", "point"] };
els["#p"] = node(rect(800, 500, 300, 400), { "data-pivots": '{"arm-r": "30% 6%", "arm-l": "70% 6%", "head": "50% 95%"}' }, "0");
for (const [n, r] of Object.entries({ head: rect(850, 520, 200, 200), "arm-r": rect(1040, 700, 40, 120), "arm-l": rect(820, 700, 40, 120), eyes: rect(900, 600, 100, 20), "mouth-smile": rect(930, 660, 40, 10) })) els[`#p-${n}`] = node(r);
for (const [g, list] of Object.entries(shapes)) list.forEach((s, i) => { els[`#p-${g}-${s}`] = node(rect(900, 600, 40, 20), {}, i ? "0" : "1"); });
els["#p-mouth-open"] = node(rect(930, 660, 40, 20), {}, "0");
els["#button2"] = node(rect(1500, 200, 100, 50));
// which shape of a group shows at time T: the one whose opacity is 1 (tweens are 0s swaps)
const shown = (g, T) => shapes[g].filter((s) => (at(`#p-${g}-${s}`, "opacity", T) ?? (s === shapes[g][0] ? 1 : 0)) === 1);
ease["back.out(1.5)"] = ease["power3.out"] = ease["sine.inOut"] = ease["power1.inOut"] = ease["power2.out"] = (p) => p; // the order is what matters here

// a take: the head moves first, the arm a few frames later, and both settle back to the pose before the take
calls = [];
window.showhowCast(tl, "#p").take(1, { head: -10, "arm-r": -60 }, { hold: 0.5 });
const headT = Math.min(...calls.filter((c) => c.target === "#p-head").map((c) => c.t)), armT = Math.min(...calls.filter((c) => c.target === "#p-arm-r").map((c) => c.t));
const mid = (headT + armT) / 2;
if (!(armT > headT && at("#p-head", "rotation", mid) !== 0 && (at("#p-arm-r", "rotation", mid) ?? 0) === 0)) fail(`take: the head does not lead the arm (head ${headT}s, arm ${armT}s)`);
// the anticipation goes the other way first: the arm swings back (positive) before it rises (negative)
if (!calls.some((c) => c.target === "#p-arm-r" && c.to.rotation > 0)) fail("take: no anticipation opposite the act");
const end = Math.max(...calls.map((c) => c.t + c.to.duration));
if (at("#p-arm-r", "rotation", end + 0.1) !== 0 || at("#p-head", "rotation", end + 0.1) !== 0) fail("take: the parts are not back at the settle pose after the take");
if (!calls.some((c) => c.target === "#p-arm-r" && c.to.rotation === -60)) fail("take: the act pose is never reached");
// every tween on a part starts where the one before it on that part ended, so a seek in any order shows the same pose
for (const tg of ["#p-head", "#p-arm-r"]) {
  const list = calls.filter((c) => c.target === tg && "rotation" in c.to).sort((x, y) => x.t - y.t);
  for (let i = 1; i < list.length; i++) if (list[i].from.rotation !== list[i - 1].to.rotation) fail(`take: ${tg} jumps at ${list[i].t}s`);
}
const takePose = (T) => JSON.stringify(["#p-head", "#p-arm-r"].map((tg) => at(tg, "rotation", T)));
const tTimes = Array.from({ length: 13 }, (_, i) => 0.9 + i * 0.15), tSeen = {};
for (const T of tTimes) tSeen[T] = takePose(T);
for (const T of [...tTimes].reverse()) if (takePose(T) !== tSeen[T]) fail(`take: seeking backward changes the pose at ${T}s`);

// hands: pointing shows the point shape on that arm; a carry grips from the moment the prop is on the hand until it is placed
calls = [];
const ph = window.showhowCast(tl, "#p");
ph.point(1, { at: "#button2", arm: "arm-r", hold: 1 });
if (shown("hand-r", 1.2).join() !== "point") fail(`point: the hand shows ${shown("hand-r", 1.2)}, not point`);
if (shown("hand-r", 3).join() !== "open") fail("point: the open hand does not come back after the arm lowers");
ph.carry(4, { prop: "#note", to: "desk-left", arm: "arm-r", dur: 1 });
if (shown("hand-r", 3.99).join() !== "open" || shown("hand-r", 4.5).join() !== "grip") fail(`carry: the hand shows ${shown("hand-r", 4.5)} mid-carry, not grip`);
if (shown("hand-r", 5.1).join() !== "open") fail("carry: the open hand does not come back after the release");
if (shown("hand-l", 4.5).join() !== "open") fail("carry: the other hand changed shape");
ph.hand(6, "point", { arm: "arm-l" });
if (shown("hand-l", 6.1).join() !== "point") fail("hand: setting a hand shape does not show it");
// faces: a brow shape and an eye shape show that shape and hide the others
ph.brows(7, "up").eyes(7, "wide").brows(8, "worry").eyes(8, "squint");
if (shown("brows", 7.1).join() !== "up" || shown("eyes", 7.1).join() !== "wide") fail(`faces: ${shown("brows", 7.1)} ${shown("eyes", 7.1)} at 7.1s, not up wide`);
if (shown("brows", 8.1).join() !== "worry" || shown("eyes", 8.1).join() !== "squint") fail("faces: the second shapes do not replace the first");
if (shown("brows", 6.9).join() !== "flat" || shown("eyes", 6.9).join() !== "dot") fail("faces: the rest shapes do not show before the first change");
for (const bad of [() => ph.brows(1, "angry"), () => ph.eyes(1, "sleepy"), () => ph.hand(1, "fist")]) {
  try { bad(); fail("an unknown face or hand shape did not throw"); } catch (e) { if (!/showhowCast/.test(e.message)) throw e; }
}
// a kit without brows, eye shapes or hand shapes (#b, like a user's own kit): the new moves run, throw nothing and change nothing
calls = [];
window.showhowCast(tl, "#b").brows(1, "up").eyes(1, "wide").hand(1, "grip").hand(1, "point", { arm: "arm-l" });
if (calls.length) fail(`a kit without the new parts got ${calls.length} tweens from brows, eyes and hand`);
window.showhowCast(tl, "#b").take(1, { head: 8, "arm-r": -40 });
if (calls.some((c) => c.target !== "#b-head" && c.target !== "#b-arm-r")) fail(`take on a kit without the new parts touched ${[...new Set(calls.map((c) => c.target))]}`);
window.showhowCast(tl, "#b").point(3, { at: "#button", hold: 1 }).carry(6, { prop: "#note", to: "desk-left", arm: "arm-r" });
if (calls.some((c) => /-(hand|brows|eyes)-/.test(c.target))) fail("point or carry wrote a hand tween on a kit without hands");
// a kit with some shapes but not the rest shape (a point but no open hand): the hand is not shaped at all, so the point
// never shows beside the drawn hand
els["#k"] = node(rect(800, 500, 300, 400), { "data-pivots": '{"arm-r": "30% 6%"}' }, "0");
els["#k-head"] = node(rect(850, 520, 200, 200)); els["#k-arm-r"] = node(rect(1040, 700, 40, 120)); els["#k-hand-r-point"] = node(rect(1040, 800, 40, 20), {}, "0");
calls = [];
window.showhowCast(tl, "#k").point(1, { angle: -40, hold: 1 }).hand(3, "point");
if (calls.some((c) => /-hand-/.test(c.target))) fail("a kit without an open hand got hand tweens");
// glasses go where the eyes look, so wide eyes stay inside the rims: look shifts a kit's glasses with its eyes, and back
els["#p-glasses"] = node(rect(900, 590, 100, 30));
calls = [];
window.showhowCast(tl, "#p").look(1, "left", { hold: 1 });
if (at("#p-glasses", "x", 1.3) !== at("#p-eyes", "x", 1.3) || at("#p-glasses", "x", 1.3) >= 0 || at("#p-glasses", "x", 3) !== 0) fail(`look: the glasses do not follow the eyes (${at("#p-glasses", "x", 1.3)} vs ${at("#p-eyes", "x", 1.3)})`);
// only arm-l and arm-r have hands: an arm-front points without touching hand-r
els["#p-arm-front"] = node(rect(1000, 700, 40, 120));
calls = [];
window.showhowCast(tl, "#p").point(1, { angle: -30, arm: "arm-front", hold: 1 }).hand(3, "grip", { arm: "arm-front" });
if (calls.some((c) => /-hand-/.test(c.target))) fail("an arm-front changed hand-r's shape");
// G1: a target within reach: point stops the hand beside it, with a gap, not on it (people stand behind props, so a hand
// on the prop is hidden); the arm's tip is a hand-width above the bottom of its box, around the pivot (30% 6%)
{
  els["#near"] = node(rect(1098, 753, 40, 40));
  calls = [];
  window.showhowCast(tl, "#p").point(1, { at: "#near", arm: "arm-r", hold: Infinity });
  const deg = calls.find((c) => c.target === "#p-arm-r" && c.t === 1).to.rotation, q = (deg * Math.PI) / 180;
  const [ox, oy, vx, vy] = [1040 + 40 * 0.3, 700 + 120 * 0.06, 1060 - 1052, 800 - 707.2];
  const hx = ox + vx * Math.cos(q) - vy * Math.sin(q), hy = oy + vx * Math.sin(q) + vy * Math.cos(q);
  const gap = Math.hypot(hx - Math.max(1098, Math.min(1138, hx)), hy - Math.max(753, Math.min(793, hy)));
  if (!(gap >= 20 && gap <= 40)) fail(`point: the hand is ${gap.toFixed(1)}px from a target in reach, not beside it (20 to 40px)`);
  // a reach before a carry (touch: true) puts the hand on the target, open, so carry's snap stays small
  calls = [];
  window.showhowCast(tl, "#p").point(1, { at: "#near", arm: "arm-r", hold: Infinity, touch: true });
  const d2 = calls.find((c) => c.target === "#p-arm-r" && c.t === 1).to.rotation, q2 = (d2 * Math.PI) / 180;
  const tx2 = ox + vx * Math.cos(q2) - vy * Math.sin(q2), ty2 = oy + vx * Math.sin(q2) + vy * Math.cos(q2);
  if (Math.hypot(tx2 - 1118, ty2 - 773) > 15) fail(`point touch: the hand lands ${Math.hypot(tx2 - 1118, ty2 - 773).toFixed(1)}px from the target's centre`);
  if (shown("hand-r", 1.2).join() !== "open") fail(`point touch: the hand shows ${shown("hand-r", 1.2)}, not open`);
}

// ---- the camera: showhowCast.frame pushes a set in on a region; the in-frame and keep-clear checks follow it.
// A scene per format, as scenario-demo lays the wrong beat out (index.html): the set at translate(tx, ty) scale(s), origin 0 0;
// in set pixels the note is at (1150, 560) 120x128, the person 375x600 at (1257, 318), their head 105x105 at (1392, 353).
const FORMATS = { landscape: [1920, 1080, 1.4, -768.6, -280], vertical: [1080, 1920, 1.5, -1575, 300], square: [1080, 1080, 1.244, -1163.1, -124.4] };
let scenes = 0;
const scene = (fmt, setAttrs = {}) => {
  const [W, H, s, tx, ty] = FORMATS[fmt], id = `c${++scenes}`;
  const fr = { getBoundingClientRect: () => rect(0, 0, W, H), getAttribute: (n) => ({ "data-width": String(W), "data-height": String(H) })[n] ?? null, contains: () => true };
  const at0 = (x, y, w, h) => rect(tx + s * x, ty + s * y, s * w, s * h), members = [];
  const put = (sel, r, attrs, opacity) => { const n = Object.assign(node(r, attrs, opacity), { id: sel.slice(1), closest: () => fr }); els[sel] = n; members.push(n); return n; };
  const set = Object.assign(node(at0(0, 0, 1920, 1080)), { closest: () => fr, offsetWidth: 1920, offsetLeft: 0, offsetTop: 0, style: { setProperty(k, v) { this[k] = v; } }, contains: (n) => members.includes(n) }, setAttrs);
  set.querySelectorAll = (q) => (q === "[data-prop]" ? members.filter((n) => n.attrs["data-prop"]) : []);
  els[`#${id}-set`] = set;
  put(`#${id}-note`, at0(1150, 560, 120, 128), { "data-prop": "sticky-note" });
  put(`#${id}-q`, at0(1257, 318, 375, 600), { "data-pivots": "{}" }, "0");
  const parts = [put(`#${id}-q-head`, at0(1392, 353, 105, 105)), put(`#${id}-q-arm-r`, at0(1550, 520, 40, 160))];
  els[`#${id}-q`].contains = (n) => parts.includes(n);
  // where a set-pixel box shows under the framing { x, y, scale }
  const onScreen = ([x, y, w, h], c) => [c.x + c.scale * x, c.y + c.scale * y, c.scale * w, c.scale * h];
  const label = (r, clip) => {
    const n = Object.assign(node(rect(...r)), { id: `${id}-label`, closest: (q) => (q === "[data-start]" && clip ? { getAttribute: (a) => ({ "data-start": String(clip[0]), "data-duration": String(clip[1]) })[a] } : fr) });
    keepClear = [n];
    return n;
  };
  // the framing the camera tween writes at time T: its newest driver (the camera of the set's latest frame call) at T
  const cameraAt = (T) => {
    const tw = calls.filter((c) => c.to.modifiers?.p).at(-1), st = set.style;
    tw.to.modifiers.p(Math.min(1, T / tw.to.duration));
    const [x, y] = st.translate.split(" ").map(parseFloat), k = Number(st.scale);
    return { x: x + k * tx, y: y + k * ty, scale: k * s };
  };
  const frame = (t, sels, o) => window.showhowCast.frame(tl, `#${id}-set`, t, typeof sels === "string" || !sels ? sels : sels.map((q) => `#${id}-${q}`), o);
  const person = () => window.showhowCast(tl, `#${id}-q`, { inFrame: true });
  return { id, W, H, s, tx, ty, onScreen, label, cameraAt, frame, person, put, at0 };
};
const inside = ([x, y, w, h], W, H) => x >= -0.5 && y >= -0.5 && x + w <= W + 0.5 && y + h <= H + 0.5;
const close = (a, b, what) => { for (const k of ["x", "y", "scale"]) if (Math.abs(a[k] - b[k]) > 1e-6) fail(`${what}: ${k} ${a[k]} is not ${b[k]}`); };
const throws = (f, want, what) => { try { f(); } catch (e) { if (!want.test(e.message)) fail(`${what}: threw "${e.message}", not ${want}`); return; } fail(`${what}: did not throw`); };
const NOTE = [1150, 560, 120, 128], HEAD = [1392, 353, 105, 105], PERSON = [1257, 318, 375, 600];
keepClear = [];
// framing a region (the note and the head looking at it) puts its box inside the frame, closer than the format's layout,
// in every format; the camera never rewrites the format's transform: one tween writes the set's CSS translate and scale,
// no camera before the shot and the framing at its end
for (const fmt of Object.keys(FORMATS)) {
  calls = [];
  const sc = scene(fmt), cam = sc.frame(3, ["note", "q-head"]);
  for (const [what, r] of [["note", NOTE], ["head", HEAD]]) if (!inside(sc.onScreen(r, cam), sc.W, sc.H)) fail(`frame (${fmt}): the ${what} lands at ${sc.onScreen(r, cam).map(Math.round)}, outside the ${sc.W}x${sc.H} frame`);
  if (!(cam.scale > sc.s)) fail(`frame (${fmt}): scale ${cam.scale} is no push-in from ${sc.s}`);
  const tw = calls.find((c) => c.to.modifiers?.p);
  if (!tw || tw.t !== 0 || tw.to.immediateRender !== false || tw.to.ease !== "none") fail(`frame (${fmt}): no camera tween from 0`);
  close(sc.cameraAt(0), { x: sc.tx, y: sc.ty, scale: sc.s }, `frame (${fmt}) before the shot`);
  close(sc.cameraAt(3), { x: sc.tx, y: sc.ty, scale: sc.s }, `frame (${fmt}) at the shot's start`);
  close(sc.cameraAt(3.8), cam, `frame (${fmt}) at the shot's end`);
  if (calls.some((c) => c.target === `#${sc.id}-set`)) fail(`frame (${fmt}): a tween on the set itself rewrites its transform`);
}
// A3: the camera eases with GSAP's power2.inOut, a cubic: a quarter of the way through the shot it has gone 0.0625 of it
{
  calls = [];
  const sc = scene("landscape"), cam = sc.frame(3, ["note", "q-head"]), q = sc.cameraAt(3 + 0.25 * 0.8);
  if (Math.abs(q.scale - (sc.s + (cam.scale - sc.s) * 0.0625)) > 1e-9) fail(`frame: a quarter through the push-in the scale is ${q.scale}, not GSAP's power2.inOut`);
}
// A1: two shots on one set that overlap in time throw at build, naming the other shot
{
  const sc = scene("landscape");
  sc.frame(3, ["note", "q"]);
  throws(() => sc.frame(3.4, ["note", "q-head"]), /overlaps the shot at 3s/, "overlapping shots");
}
// A2: the camera is the same at every time whatever order the shots are written in (the later shot starts where the
// earlier one ends in time, not in the code)
{
  calls = [];
  const a = scene("landscape");
  a.frame(3, ["note", "q-head"]); a.frame(6, ["note", "q"]);
  const times = Array.from({ length: 33 }, (_, i) => i * 0.25), seenA = times.map((T) => a.cameraAt(T));
  calls = [];
  const b2 = scene("landscape");
  b2.frame(6, ["note", "q"]); b2.frame(3, ["note", "q-head"]);
  times.forEach((T, i) => close(b2.cameraAt(T), seenA[i], `shots written in the other order, at ${T}s`));
  // and seeking backward gives the same as forward
  [...times].reverse().forEach((T) => close(b2.cameraAt(T), seenA[times.indexOf(T)], `seeking back to ${T}s`));
}
// B: "wide" returns to the format's own layout; a region too big to frame at or above the layout's scale throws, saying so
{
  calls = [];
  const sc = scene("landscape");
  sc.frame(3, ["note", "q-head"]);
  close(sc.frame(5, "wide"), { x: sc.tx, y: sc.ty, scale: sc.s }, "wide");
  close(sc.cameraAt(6), { x: sc.tx, y: sc.ty, scale: sc.s }, "after the return to wide");
  throws(() => scene("landscape").frame(3, ["note", "q"], { margin: 3 }), /below the format's layout.*use "wide"/, "a region bigger than the layout");
}
// C: a push-in that cuts off a person made with inFrame throws, naming the person (a push-in on the note alone)
{
  const sc = scene("landscape");
  sc.person().enter(1);
  throws(() => sc.frame(3, ["note"]), new RegExp(`#${sc.id}-q\\b`), "a push-in cutting off an inFrame person");
}
// C: a push-in on the person's own head may crop their body, never their head: not at the end of the move (a push-in on
// their arm), not at any later rest while that shot is current (a step aside)
{
  const sc = scene("landscape");
  sc.person().enter(1);
  const cam = sc.frame(3, ["note", "q-head"]);
  if (inside(sc.onScreen(PERSON, cam), sc.W, sc.H)) fail("the close-up on the head does not crop the body; this case tests nothing");
  throws(() => sc.person().move(5, { x: 600 }), new RegExp(`#${sc.id}-q .*head`), "a step that takes the head out of a close-up");
  const arm = scene("landscape");
  arm.person().enter(1);
  throws(() => arm.frame(3, ["q-arm-r"]), new RegExp(`#${arm.id}-q .*head`), "a push-in on the arm that cuts the head");
}
// D: input and environment errors are named
{
  const sc = scene("landscape");
  throws(() => sc.frame(3, []), /give a list of selectors/, "an empty list");
  throws(() => window.showhowCast.frame(tl, `#${sc.id}-set`, 3, `#${sc.id}-note`), /give a list of selectors/, "a string instead of a list");
  throws(() => sc.frame(3, ["ghost"]), /#c\d+-ghost matches nothing/, "a selector that matches nothing");
  throws(() => sc.frame(3, ["note"], { margin: 0.5 }), /margin 0.5 is below 1/, "a margin below 1");
  throws(() => scene("landscape", { offsetWidth: 0, getBoundingClientRect: () => rect(0, 0, 0, 0) }).frame(3, ["note"]), /no size: its scene is not laid out/, "a set that is not laid out");
  throws(() => scene("landscape", { transformOrigin: "960px 540px" }).frame(3, ["note"]), /transform-origin: 0 0/, "a set without transform-origin 0 0");
  const peeker = scene("landscape");
  peeker.person().peek(1, { from: "bottom", hold: Infinity });
  throws(() => peeker.frame(3, ["q-head"]), /peeking person cannot be framed/, "a peeking person");
}
// a push-in that brings a prop under a data-keep-clear label throws, naming the label; the same scene without it does not.
// E: so does a label that only appears during the hold after the push-in (its clip starts at 5s, the move ends at 3.8s).
// The label sits where the push-in (on the note and the whole person, so the person stays in frame) puts the note's left edge.
{
  const dry = scene("landscape"), cam = dry.frame(3, ["note", "q"]), [nx, ny, , nh] = dry.onScreen(NOTE, cam);
  for (const clip of [null, [5, 4]]) {
    const build = (push) => { const sc = scene("landscape"); sc.label([nx, ny, 40, nh], clip); sc.person().enter(1); if (push) sc.frame(3, ["note", "q"]); };
    build(false);
    throws(() => build(true), /note.*#c\d+-label/, `a push-in that puts the note under a label${clip ? " appearing in the hold" : ""}`);
  }
  keepClear = [];
}
// F: furniture (a data-prop no move rests and no shot lists) may pass under the caption band in a push-in, as the desk does
// under the captions in every push of a scenario video; the same desk in the shot's list may not.
{
  const DESK = [700, 760, 400, 200], dry = scene("landscape"), cam = dry.frame(3, ["note", "q"]), [dx, dy, dw, dh] = dry.onScreen(DESK, cam);
  const band = [dx, dy + dh / 2, Math.min(dw, 1920 - dx), 80];
  if (!(band[1] < 1080 && band[0] < 1920)) fail("the desk leaves the frame in the push-in; this case tests nothing");
  // the caption plate lives in index.html: its composition is the main root, which holds the scene
  const main = { contains: () => true };
  const caption = (sc) => { const n = sc.label(band); n.id = `${sc.id}-cap`; n.closest = (q) => (q === "[data-composition-id]" ? main : null); };
  const build = (sels, mark = caption) => { const sc = scene("landscape"); sc.put(`#${sc.id}-desk`, sc.at0(...DESK), { "data-prop": "desk" }); mark(sc); sc.person().enter(1); sc.frame(3, sels); };
  build(["note", "q"]);
  throws(() => build(["note", "q", "desk"]), /desk.*#c\d+-cap/, "a push-in that puts a listed prop under the caption band");
  // the scene's own label is checked against every placed prop in view, listed or not (the unlocked monitor a label is about)
  throws(() => build(["note", "q"], (sc) => sc.label(band)), /#c\d+-desk .*#c\d+-label/, "a push-in that puts an unlisted prop under the scene's label");
  keepClear = [];
}
// A, on real GSAP when its build is in showhow's npm cache (stage.py fetches it there; not in CI, where this is skipped):
// across two shots, every seek gives the same camera forward and backward, and the same as the checks' cameraAt
{
  const { gunzipSync } = await import("node:zlib"), { existsSync } = await import("node:fs"), { homedir } = await import("node:os"), vm = await import("node:vm");
  const tgz = `${homedir()}/.cache/showhow/npm/gsap-3.14.2.tgz`;
  if (!existsSync(tgz)) console.log(`skipped the real-GSAP seek test: no ${tgz} (run stage.py once to fetch it)`);
  else {
    const tar = gunzipSync(readFileSync(tgz));
    let src = null;
    for (let o = 0; o < tar.length && !src; ) {
      const name = tar.subarray(o, o + 100).toString().replace(/\0.*$/s, ""), size = parseInt(tar.subarray(o + 124, o + 136).toString().trim(), 8) || 0;
      if (name === "package/dist/gsap.min.js") src = tar.subarray(o + 512, o + 512 + size).toString();
      o += 512 + Math.ceil(size / 512) * 512;
    }
    // GSAP's core alone (no window, so no CSS plugin; the camera tweens a plain object); a ticker that never runs
    const box = { exports: {}, console, setTimeout: () => 0, clearTimeout: () => {} };
    box.module = { exports: box.exports };
    vm.runInNewContext(src, box);
    const gsap = box.exports.gsap || box.exports.default;
    calls = [];
    const sc = scene("landscape"), real = gsap.timeline({ paused: true });
    window.showhowCast.frame(real, `#${sc.id}-set`, 6, [`#${sc.id}-note`, `#${sc.id}-q`]);
    window.showhowCast.frame(real, `#${sc.id}-set`, 3, [`#${sc.id}-note`, `#${sc.id}-q-head`]);
    const st = els[`#${sc.id}-set`].style, read = (T) => { real.seek(T); return `${st.translate ?? "0px 0px"} ${st.scale ?? 1}`; }; // unset is no camera
    const times = [0, 2.9, 3.2, 3.6, 4.5, 6.2, 6.5, 7.5, 9], fwd = times.map(read), back = [...times].reverse().map(read).reverse();
    times.forEach((T, i) => { if (fwd[i] !== back[i]) fail(`real GSAP: at ${T}s the camera is ${fwd[i]} sought forward, ${back[i]} sought back`); });
    // the scattered order (jumps both ways) agrees too
    for (const T of [7.5, 3.2, 9, 0, 6.5, 3.6]) if (read(T) !== fwd[times.indexOf(T)]) fail(`real GSAP: a jump to ${T}s gives another camera`);
    console.log("real GSAP seek test: ran");
  }
}

// a scene root that is static while the script runs (HyperFrames' rewritten `#root` rule misses it) is a named error: the
// set would lay out against the page, which the render stacks every scene down (scenario-demo's beats rendered blank)
document.body = {}; // the frame is a scene root here, not the page
frame.position = "static";
try { window.showhowCast(tl, "#b").enter(1); fail("a static scene root did not throw"); } catch (e) { if (!/not positioned while its script runs/.test(e.message)) throw e; }
delete frame.position;
// a scene the runtime has hidden by the time a deferred build runs (display: none on its host) is measured shown, not 0x0
let hostAttr = null; // the host's style attribute: absent until showing it sets one
const host = { nodeType: 1, getAttribute: () => hostAttr, setAttribute: (_, s) => { hostAttr = s; host.style.display = /display/.test(s) ? "block" : ""; },
  removeAttribute: () => { hostAttr = null; host.style.display = ""; }, style: { setProperty(k, v) { this[k] = v; hostAttr = `${k}: ${v} !important;`; } } };
frame.nodeType = 1; frame.parentElement = host; els["#b"].nodeType = 1; els["#b"].parentElement = frame; frame.style = { setProperty() {}, getPropertyValue: () => "", getPropertyPriority: () => "" };
const laidOut = () => host.style.display === "block";
const realRect = frame.getBoundingClientRect, realB = els["#b"].getBoundingClientRect;
frame.getBoundingClientRect = () => (laidOut() ? realRect() : rect(0, 0, 0, 0));
els["#b"].getBoundingClientRect = () => (laidOut() ? realB() : rect(0, 0, 0, 0));
const gcs = globalThis.getComputedStyle;
globalThis.getComputedStyle = (n) => (n === host ? { display: host.style.display === "block" ? "block" : "none" } : gcs(n));
keepClear = [Object.assign(node(rect(760, 460, 420, 120)), { id: "hidden-label" })];
try { window.showhowCast(tl, "#b").enter(1); fail("a hidden scene measured 0x0 and missed the label"); } catch (e) { if (!/#hidden-label/.test(e.message)) throw e; }
if (host.style.display !== "") fail("measuring left the hidden scene shown");
if (hostAttr !== null) fail(`measuring left a style attribute on the hidden scene: ${hostAttr}`);
keepClear = [];
globalThis.getComputedStyle = gcs; frame.getBoundingClientRect = realRect; els["#b"].getBoundingClientRect = realB; delete frame.parentElement; delete els["#b"].parentElement; document.body = frame;

for (const bad of [() => b.pose(1, { tail: 10 }), () => window.showhowCast(tl, "#ghost"), () => b.mouth(1, "yell"), () => b.enter(1, { from: "middle" }), () => b.enter(1, { from: "top", style: "walk" }), () => b.look(1, "sideways")]) {
  try { bad(); fail("a missing part, character, shape or side did not throw"); } catch (e) { if (!/showhowCast/.test(e.message)) throw e; }
}
console.log("ok");
