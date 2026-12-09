// Self-check for the showhow kit's guards, with a minimal fake DOM. Run:
//   node <skill-dir>/scripts/test_kit.mjs
// The visual behaviour (rings, cursor press) is checked by rendering fixtures/kit-demo.
import { readFileSync } from "node:fs";

const nodes = {
  "#root": { matches: (s) => s === "#root", offsetLeft: 0, offsetTop: 0, offsetParent: null, offsetWidth: 1920, offsetHeight: 1080, style: {} },
};
const node = (id, parent, w = 100, h = 40) =>
  (nodes[id] = { matches: (s) => s === id, offsetLeft: 10, offsetTop: 20, offsetParent: parent, offsetWidth: w, offsetHeight: h, style: {} });
node("#btn", nodes["#root"]);
node("#hidden", nodes["#root"], 0, 0);
node("#orphan", null);
node("#ring", nodes["#root"]);
node("#sh-count-1", nodes["#root"]);
node("#sh-count-2", nodes["#root"]);

node("#path", nodes["#root"]).getAttribute = () => "M0 0L10 10";
node("#words", nodes["#root"]);
node("#circle", nodes["#root"]).getAttribute = () => "M9 9L1 1";
node("#num", nodes["#root"]);
node("#a", nodes["#root"]);
node("#b", nodes["#root"]);

globalThis.document = { querySelector: (s) => nodes[s] || null };
const sets = [];
globalThis.gsap = { set: (target, vars) => sets.push([target, vars]) };
globalThis.SplitText = { create: () => ({ words: ["w1", "w2"] }) };
Object.assign(globalThis, { DrawSVGPlugin: {}, MorphSVGPlugin: {}, MotionPathPlugin: {} });
globalThis.window = globalThis;
// The kit checks the safe zone once the scene's script has run (a microtask); keep those checks for the test that runs them.
const queued = [];
globalThis.queueMicrotask = (f) => queued.push(f);
new Function(readFileSync(new URL("../assets/kit/showhow-kit.js", import.meta.url), "utf8"))();

const tweens = [];
const calls = [];
const froms = [];
const kit = window.showhowKit({ fromTo: (target, from, to) => { tweens.push(target); calls.push(to); froms.push(from); } }, { root: "#root" }); // no #sh-cursor: fine until used

function expectThrow(fn, text) {
  try {
    fn();
  } catch (e) {
    if (!e.message.includes(text)) throw e;
    return;
  }
  throw new Error(`expected an error containing ${text}`);
}

kit.ring(1, "#btn", "#ring", 1);
const [x, y, w, h] = kit.R("#btn", 6);
if (x !== 4 || y !== 14 || w !== 112 || h !== 52) throw new Error(`R measured ${[x, y, w, h]}`);
expectThrow(() => kit.ring(1, "#hidden", "#ring", 1), "has no size");
expectThrow(() => kit.ring(1, "#orphan", "#ring", 1), "not inside a positioned");
// A later scene's host is display:none at build time: R shows it for the measurement, then hides it again.
{
  // a style attribute as the DOM keeps it: absent (null) until something sets a property
  const props = {};
  let attr = null;
  const host = { nodeType: 1, parentElement: null, getAttribute: () => attr, removeAttribute: () => { attr = null; delete props.display; },
    setAttribute: (_, s) => { attr = s; if (!/display/.test(s)) delete props.display; },
    style: { setProperty: (k, v, pr) => { props[k] = [v, pr]; attr = `${k}: ${v}${pr ? " !" + pr : ""};`; } } };
  globalThis.getComputedStyle = (n) => ({ display: n === host && !props.display ? "none" : "block" });
  const late = node("#late", nodes["#root"]);
  Object.assign(late, { nodeType: 1, parentElement: host });
  Object.defineProperty(late, "offsetWidth", { get: () => (props.display ? 100 : 0) });
  const r = kit.R("#late", 0);
  if (r[2] !== 100) throw new Error(`R measured a hidden scene as ${r}`);
  if (props.display) throw new Error("R left the hidden host shown");
  if (attr !== null) throw new Error(`R left a style attribute on the hidden host: ${attr}`);
}
expectThrow(() => kit.counter(1, 1), "must be 2 or more");
expectThrow(() => kit.move(1, "#btn"), "no element #sh-cursor");
kit.counter(2, 2);
if (tweens.length !== 4) throw new Error(`expected 4 tweens, got ${tweens.length}`);

// 2D motion helpers: each writes fromTo tweens with immediateRender:false and throws on a missing element.
const helpers = {
  draw: (sel) => kit.draw(1, sel, 1),
  words: (sel) => kit.words(1, sel),
  count: (sel) => kit.count(1, sel, 0, 40, 1),
  morph: (sel) => kit.morph(1, sel, "M5 5L20 20", 1),
  along: (sel) => kit.along(1, sel, "#path", 1),
  rise: (sel) => kit.rise(1, [sel, "#b"]),
};
for (const [name, run] of Object.entries(helpers)) {
  const sel = name === "morph" ? "#path" : name === "words" ? "#words" : name === "count" ? "#num" : "#a";
  const before = calls.length;
  run(sel);
  if (calls.length === before || !calls.slice(before).every((c) => c.immediateRender === false)) throw new Error(`${name} needs fromTo with immediateRender:false`);
  expectThrow(() => run("#missing"), "no element #missing");
}
// words hides its split words at build time, so the full text never flashes before t (the fixture showed it 2.0-2.3s).
if (!sets.some(([target, vars]) => Array.isArray(target) && target[0] === "w1" && vars.yPercent === 110)) throw new Error("words must set its words to yPercent 110 at build time");
// rise is one fromTo per element, not one tween for the list.
const n = tweens.length;
kit.rise(1, ["#a", "#b"]);
if (tweens.length - n !== 2) throw new Error("rise must tween each element on its own");
// A second morph on one path starts from the first one's end shape, not the HTML d (call morphs in time order).
kit.morph(3, "#path", "M1 1L2 2", 1);
if (froms.at(-1).attr.d !== "M5 5L20 20") throw new Error(`chained morph started from ${froms.at(-1).attr.d}`);
// A morph to a selector stores that path's d, so the next morph starts from real path data, not "#circle".
kit.morph(4, "#path", "#circle", 1);
kit.morph(5, "#path", "M0 0L3 3", 1);
if (froms.at(-1).attr.d !== "M9 9L1 1") throw new Error(`morph after a selector target started from ${froms.at(-1).attr.d}`);
expectThrow(() => kit.morph(6, "#path", "#missing", 1), "no element #missing");
// kit.bar: the bar and its label run one value through the same ease and timing, so the drawn height (value / max)
// and the number shown agree at every frame. Worked example: 8 -> 24 on a scale of 24 is scaleY 1/3 -> 1, label 8 -> 24.
{
  const at = calls.length;
  const seen = [];
  const barKit = window.showhowKit({ fromTo: (target, from, to, pos) => seen.push({ target, from, to, pos }) }, { root: "#root" });
  barKit.bar(54.2, "#a", "#num", 8, 24, 1, { max: 24 });
  const [b, l] = seen;
  if (seen.length !== 2 || b.target !== nodes["#a"] || l.target !== nodes["#num"]) throw new Error(`bar tweens ${JSON.stringify(seen.map((s) => s.target))}`);
  if (Math.abs(b.from.scaleY - 1 / 3) > 1e-9 || b.to.scaleY !== 1) throw new Error(`bar scale ${b.from.scaleY} -> ${b.to.scaleY}`);
  if (l.from.textContent !== 8 || l.to.textContent !== 24) throw new Error(`bar label ${l.from.textContent} -> ${l.to.textContent}`);
  if (b.pos !== l.pos || b.to.duration !== l.to.duration || b.to.ease !== l.to.ease || b.to.immediateRender !== false || l.to.immediateRender !== false) throw new Error("bar and label must share start, duration and ease");
  expectThrow(() => barKit.bar(1, "#a", "#missing", 0, 1, 1), "no element #missing");
  expectThrow(() => barKit.bar(1, "#a", "#num", 0, 30, 1, { max: 24 }), "max");
  if (calls.length !== at) throw new Error("bar used the wrong timeline");
}

// Page camera, spotlight, chips: a broken scene fails at build time instead of rendering wrong.
{
  const page = node("#page", nodes["#root"], 1440, 1300);
  node("#vp", nodes["#root"], 1180, 760).querySelector = (s) => (s === ".sh-cam-page" ? page : null);
  expectThrow(() => kit.cam(1, "#vp", [{ t: 0, cx: 720, cy: 420, z: 0.8 }, { t: 2, cx: 751, cy: 220, z: 2.1 }, { t: 1, cx: 720, cy: 420, z: 1 }]), "key 3");
  expectThrow(() => kit.dim(1, "#missing", [659, 125, 185, 154], 2), "no element #missing");
  expectThrow(() => kit.chip("#a", "other"), "other");
  // A missing or sizeless target names itself, for cam, chip and grain alike.
  expectThrow(() => kit.cam(0, "#missing", [{ t: 0, cx: 1, cy: 1, z: 1 }]), "no element #missing");
  node("#vp0", nodes["#root"], 1180, 760).querySelector = (s) => (s === ".sh-cam-page" ? nodes["#hidden"] : null);
  expectThrow(() => kit.cam(0, "#vp0", [{ t: 0, cx: 1, cy: 1, z: 1 }]), "has no size");
  expectThrow(() => kit.chip("#missing", "mark"), "no element #missing");
  expectThrow(() => kit.grain("#missing", 10), "no element #missing");
  node("#grain0", nodes["#root"]).getElementsByTagName = () => [];
  expectThrow(() => kit.grain("#grain0", 10), "no feTurbulence");
  node("#grain1", nodes["#root"]).getElementsByTagName = () => [{}];
  expectThrow(() => kit.grain("#grain1", 0), "above 0");
  const before = calls.length;
  kit.grain("#grain1", 2);
  if (calls.at(-1).attr.seed !== 60 || calls.length !== before + 1) throw new Error("grain steps its seed once a frame: 60 over 2s");
}

// cam reads the page size once per viewport: a second cam on it, after the first zoomed the page, still uses page pixels.
{
  const page = node("#page2", nodes["#root"], 1440, 1300);
  const vp = node("#vp2", nodes["#root"], 1180, 760);
  vp.querySelector = (s) => (s === ".sh-cam-page" ? page : null);
  vp.style = { setProperty: () => {} };
  kit.cam(0, "#vp2", [{ t: 0, cx: 720, cy: 650, z: 2 }]);
  page.offsetWidth = 2880; // zoomed 2x by the first cam
  kit.cam(3, "#vp2", [{ t: 0, cx: 1400, cy: 650, z: 2 }]);
  expectThrow(() => kit.cam(3, "#vp2", [{ t: 0, cx: 1500, cy: 650, z: 2 }]), "1440x1300 page");
}

// cam cover (portrait full bleed): a key that would show a page edge on a 1080x1920 frame is moved the least so the
// 1440x1300 page covers it; a key that already covers is left alone. Read back from the viewport's first-key properties.
{
  const edges = (k, [vw, vh], [pw, ph]) => {
    const l = vw / 2 + (k.ox ?? 0) - k.cx * k.z, t = vh / 2 + (k.oy ?? 0) - k.cy * k.z;
    return [l, t, l + pw * k.z - vw, t + ph * k.z - vh]; // left/top must be <= 0, right/bottom overhang >= 0
  };
  const covers = (k, v, p) => { const [l, t, r, b] = edges(k, v, p); return l <= 1e-9 && t <= 1e-9 && r >= -1e-9 && b >= -1e-9; };
  const V = [1080, 1920], P = [1440, 1300], props = {};
  const page = node("#pagec", nodes["#root"], ...P), vp = node("#vpc", nodes["#root"], ...V);
  vp.querySelector = (s) => (s === ".sh-cam-page" ? page : null);
  vp.style = { setProperty: (k, v) => (props[k] = v) };
  const cover = (k) => {
    kit.cam(0, "#vpc", [{ t: 0, ...k }], { cover: true });
    return Object.fromEntries(["cx", "cy", "z", "rx", "ry", "rz", "ox", "oy"].map((p) => [p, props[`--${p}`]]));
  };
  for (const k of [{ cx: 720, cy: 420, z: 1.34 }, { cx: 975, cy: 1250, z: 2.6, oy: -160 }, { cx: 0, cy: 0, z: 0.5 }, { cx: 1440, cy: 1300, z: 1.8, ox: 40 }]) {
    const c = cover(k);
    if (!covers(c, V, P)) throw new Error(`cam cover ${JSON.stringify(k)} gave ${JSON.stringify(c)}, which shows a page edge`);
  }
  if (Math.abs(cover({ cx: 720, cy: 420, z: 1.34 }).z - 1920 * 1.06 / 1300) > 1e-9) throw new Error("cam cover must raise z to the least cover zoom");
  const fine = { cx: 900, cy: 600, z: 2.5, rx: 0, ry: -3, rz: 0, ox: 0, oy: 0 };
  if (JSON.stringify(cover(fine)) !== JSON.stringify(fine)) throw new Error("cam cover moved a key that already covers");
}

// dim keeps the lit region where it shows: on a 1080x1920 frame with a rail (data-keep-clear) at 64,360 824x300 and
// the caption plate's band (bottom 35% up, two lines), a rect the camera puts under either throws; one between passes.
{
  const tall = window.showhowKit({ fromTo: () => {} }, { root: "#troot" });
  nodes["#troot"] = { matches: (s) => s === "#troot", offsetLeft: 0, offsetTop: 0, offsetParent: null, offsetWidth: 1080, offsetHeight: 1920, style: {} };
  const rail = node("#trail", nodes["#troot"], 824, 300);
  Object.assign(rail, { id: "trail", offsetLeft: 64, offsetTop: 360, classList: { contains: () => false } });
  nodes["#troot"].querySelectorAll = () => [rail];
  const page = node("#tpage", nodes["#troot"], 1440, 1300), vp = node("#tvp", nodes["#troot"], 1080, 1920);
  Object.assign(vp, { offsetLeft: 0, offsetTop: 0, querySelector: () => page, style: { setProperty: () => {} } });
  page.appendChild = () => {};
  globalThis.document.createElement = () => ({ setAttribute: () => {}, style: {} });
  // z 2 looking at (720, 650) puts page y 650 at the frame centre (960): page y 500 shows at 660, under the rail's pad.
  tall.cam(0, "#tvp", [{ t: 0, cx: 720, cy: 650, z: 2 }, { t: 4, cx: 720, cy: 650, z: 2 }]);
  expectThrow(() => tall.dim(1, "#tvp", [600, 500, 200, 100], 2), "under #trail");
  expectThrow(() => tall.dim(1, "#tvp", [600, 700, 200, 100], 2), "under the caption plate"); // 1060-1260px: the plate is 1129-1248
  tall.dim(1, "#tvp", [600, 600, 200, 50], 2); // 860-960px: clear of both
}

// Whip and slam (ticket #62): a wrong direction or a sizeless hero number fails at build time.
{
  expectThrow(() => kit.whip(1, "#a", "sideways"), "sideways");
  expectThrow(() => kit.whip(1, "#missing", "in"), "no element #missing");
  expectThrow(() => kit.slam(1, "#hidden"), "has no size");
  expectThrow(() => kit.slam(1, "#missing"), "no element #missing");
  // The slam scrim is near-black at SLAM_SCRIM, so the page shows through: text must hold 4.5:1 with a white page under
  // it (the worst case for light text). The house figure and sub-label colours pass, a mid grey fails, a see-through colour throws.
  const slamIn = (color) => {
    const circle = {}, scrim = {}, ring = { querySelector: () => circle, previousElementSibling: scrim };
    const hero = node("#hero", nodes["#root"], 400, 200);
    Object.assign(hero, { color, parentElement: {}, querySelector: () => null, insertAdjacentHTML: () => { hero.previousElementSibling = ring; } });
    globalThis.getComputedStyle = (n) => ({ display: "block", color: n.color, backgroundColor: "rgb(14, 13, 11)" });
    kit.slam(1, "#hero");
  };
  slamIn("rgb(250, 247, 241)");
  slamIn("rgb(201, 193, 180)");
  expectThrow(() => slamIn("rgb(120, 120, 120)"), "under 4.5:1");
  expectThrow(() => slamIn("rgba(255, 255, 255, 0.8)"), "opaque");
}

// Every plugin-backed helper fails loudly when its plugin is missing, like words() does, instead of a still frame.
for (const [plugin, run] of [["DrawSVGPlugin", () => kit.draw(1, "#a", 1)], ["MorphSVGPlugin", () => kit.morph(1, "#path", "M0 0", 1)], ["MotionPathPlugin", () => kit.along(1, "#a", "#path", 1)]]) {
  const saved = globalThis[plugin];
  delete globalThis[plugin];
  expectThrow(run, plugin);
  globalThis[plugin] = saved;
}
// The slam's spring {damping 14, stiffness 260} peaks about 22% past its target at 0.216s (the Remotion port's worked
// example: scale 0.96 -> 1 overshoots to 1.0088) and ends exactly on 1.
{
  const s = kit.spring(14, 260, 1);
  if (Math.abs(s(0.216) - 1.22) > 0.01 || s(1) !== 1 || s(0) !== 0) throw new Error(`spring gave ${s(0)}, ${s(0.216)}, ${s(1)}`);
  // Critically damped or overdamped (damping >= 2 * sqrt(stiffness)) has no overshoot and the closed form gives NaN: it throws.
  expectThrow(() => kit.spring(2 * Math.sqrt(260), 260, 1), "damping under");
  expectThrow(() => kit.spring(40, 260, 1), "damping under");
  expectThrow(() => kit.spring(14, 0, 1), "above 0");
}

// Karaoke captions (ticket #66): unspoken words sit at the lightest mix of ink into the plate that still has 4.5:1
// on it (design-floor.md); one step lighter fails. Black on white gives about #767676, roughly 54% ink.
{
  const lum = (c) => c.match(/\d+/g).slice(0, 3).map(Number).map((v) => v / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const bw = kit.grey("rgb(0, 0, 0)", "rgb(255, 255, 255)");
  if (bw !== "rgb(117, 117, 117)") throw new Error(`grey on white gave ${bw}`);
  // The house theme: ink #23201B on a paper plate #F3ECDD, and a dark theme (light ink on a dark plate).
  for (const [ink, plate] of [["rgb(35, 32, 27)", "rgb(243, 236, 221)"], ["rgb(240, 238, 230)", "rgb(20, 22, 30)"], ["color(srgb 0 0 0)", "color(srgb 1 1 1)"]]) {
    const g = kit.grey(ink, plate);
    const rgb = (c) => (c.startsWith("color(") ? `rgb(${c.match(/[\d.]+/g).map((v) => Math.round(v * 255)).join(", ")})` : c);
    if (!(ratio(g, rgb(plate)) >= 4.5)) throw new Error(`grey ${g} on ${plate} is ${ratio(g, rgb(plate)).toFixed(2)}:1, under 4.5`);
    if (g === rgb(ink)) throw new Error(`grey on ${plate} is the ink itself; the unspoken words must read lighter`);
  }
  expectThrow(() => kit.grey("rgb(150, 150, 150)", "rgb(255, 255, 255)"), "4.5:1");
  expectThrow(() => kit.grey("rgb(0, 0, 0)", "rgba(255, 255, 255, 0.5)"), "opaque");
  expectThrow(() => kit.karaoke(0, "#missing", [{ start: 0.3, end: 2, text: "Hi" }]), "no element #missing");
  expectThrow(() => kit.karaoke(0, "#a", [{ start: 2, end: 4, text: "One" }, { start: 3, end: 5, text: "Two" }]), "cue 2");
  expectThrow(() => kit.karaoke(0, "#a", [{ start: 2, end: 2, text: "One" }]), "cue 1");
  expectThrow(() => kit.karaoke(0, "#a", [{ start: 2, end: 4, text: "One\nTwo\nThree" }]), "3 lines");
}

// kit.state (props placed by prop.py): a drawer that starts open. It checks data-keep-clear with the cast's geometry, so
// the real showhow-cast.js is loaded over the same fake DOM.
{
  const frame = { getBoundingClientRect: () => ({ left: 0, top: 0, width: 1920, height: 1080 }), getAttribute: (n) => ({ "data-width": "1920", "data-height": "1080" })[n] ?? null, contains: () => true };
  const box = (left, top, width, height) => () => ({ left, top, width, height });
  const drawer = { id: "dr", getAttribute: (n) => ({ "data-states": "open closed locked", "data-state": "open" })[n] ?? null, closest: () => frame, getBoundingClientRect: box(1300, 700, 180, 200) };
  nodes["#dr"] = drawer;
  const states = ["open", "closed", "locked"];
  for (const s of states) nodes[`#dr-state-${s}`] = { id: `dr-state-${s}` };
  let keep = [];
  document.querySelectorAll = (s) => (s === "[data-keep-clear]" ? keep : []);
  expectThrow(() => window.showhowKit({ fromTo: () => {} }, { root: "#root" }).state(1, "#dr", "closed"), "showhow-cast.js");
  new Function(readFileSync(new URL("../assets/kit/showhow-cast.js", import.meta.url), "utf8"))();

  // What each state group shows at time T after a seek, like GSAP: function-valued from values are read at the first render,
  // once every call is written. Forward (from 0): the latest tween that has started. Backward (down from the end): a tween
  // under way, else the from value of the next tween to come, else the end of the last one.
  const play = (write) => {
    const tw = [];
    write(window.showhowKit({ fromTo: (target, from, to, pos) => tw.push({ target, from, to, pos }) }, { root: "#root" }));
    const val = (v) => (typeof v === "function" ? v() : v);
    const at = (s, T, backward) => {
      const mine = tw.filter((w) => w.target === nodes[`#dr-state-${s}`]).sort((a, b) => a.pos - b.pos);
      const lerp = (w) => val(w.from.opacity) + (w.to.opacity - val(w.from.opacity)) * Math.min(1, (T - w.pos) / w.to.duration);
      const before = mine.filter((w) => w.pos <= T).at(-1), after = mine.find((w) => w.pos > T);
      if (!backward) return before ? lerp(before) : s === "open" ? 1 : 0;
      if (before && T < before.pos + before.to.duration) return lerp(before);
      return after ? val(after.from.opacity) : before ? before.to.opacity : s === "open" ? 1 : 0;
    };
    return (T, backward) => states.map((s) => at(s, T, backward).toFixed(3)).join(" ");
  };
  const inOrder = play((k) => { k.state(2, "#dr", "closed"); k.state(5, "#dr", "locked"); });
  const outOfOrder = play((k) => { k.state(5, "#dr", "locked"); k.state(2, "#dr", "closed"); });
  for (let i = 0; i <= 140; i++) {
    const T = i / 20, want = inOrder(T, false);
    for (const [name, got] of [["out of order", outOfOrder(T, false)], ["seeking backward", inOrder(T, true)], ["out of order, backward", outOfOrder(T, true)]])
      if (got !== want) throw new Error(`kit.state at ${T}s shows ${got} ${name}, ${want} in order seeking forward (open closed locked)`);
  }
  for (const [T, want] of [[1, "1.000 0.000 0.000"], [2.1, "0.500 0.500 0.000"], [3, "0.000 1.000 0.000"], [5.1, "0.000 0.500 0.500"], [6, "0.000 0.000 1.000"]])
    if (inOrder(T, false) !== want) throw new Error(`kit.state at ${T}s shows ${inOrder(T, false)}, not ${want}`);

  // a state switch under a data-keep-clear element visible then throws, naming it; one clear of it does not
  keep = [{ id: "label", closest: () => null, getBoundingClientRect: box(1350, 650, 400, 80) }];
  expectThrow(() => window.showhowKit({ fromTo: () => {} }, { root: "#root" }).state(1, "#dr", "closed"), "#label");
  keep = [{ id: "label", closest: () => null, getBoundingClientRect: box(56, 48, 400, 80) }];
  window.showhowKit({ fromTo: () => {} }, { root: "#root" }).state(1, "#dr", "closed");
}

// Safe zone (spec #86): in a frame taller than wide (vertical, feed) a data-keep-clear element resting in the bottom 35%,
// the top 14% or the side 6% throws once the scene's script has run, naming it; landscape and square are not checked.
{
  // boxes are rendered boxes (getBoundingClientRect); the root is drawn at half size here, so the kit must scale back
  const scene = (w, h, top, height = 120, comp = null, { svg = false, sized = true, x = 72, bw = w - 144 } = {}) => {
    const root = { matches: (s) => s === "#sz", offsetLeft: 0, offsetTop: 0, offsetParent: null, offsetWidth: sized ? w : 0, offsetHeight: sized ? h : 0, style: {},
      getAttribute: (a) => ({ "data-width": String(w), "data-height": String(h) })[a] ?? null,
      getBoundingClientRect: () => ({ left: 10, top: 20, width: sized ? w / 2 : 0, height: sized ? h / 2 : 0 }) };
    const label = { id: "sz-label", classList: { contains: () => false }, matches: () => false, style: {},
      ...(svg ? {} : { offsetLeft: x, offsetTop: top, offsetParent: root, offsetWidth: bw, offsetHeight: height }), // an <svg> has no offset box
      getBoundingClientRect: () => ({ left: 10 + x / 2, top: 20 + top / 2, width: bw / 2, height: height / 2 }),
      closest: () => (comp ? { getAttribute: () => comp } : null) };
    nodes["#sz"] = Object.assign(root, { querySelectorAll: (s) => (s === "[data-keep-clear]" ? [label] : []) });
    globalThis.getComputedStyle = () => ({ display: "block" });
    queued.length = 0;
    window.showhowKit({ fromTo: () => {} }, { root: "#sz" });
    if (queued.length !== 1) throw new Error("the kit must queue one safe-zone check per scene");
    queued[0]();
  };
  // vertical: the area `hyperframes check` warns outside of, 120-888px across and 288-1248px down, 780px across below 840px
  const v = { x: 120, bw: 660 };
  expectThrow(() => scene(1080, 1920, 1200, 120, null, v), "#sz-label"); // 1200-1320px: past 1248px
  expectThrow(() => scene(1080, 1920, 1200, 120, null, v), "vertical safe zone");
  scene(1080, 1920, 1000, 120, null, v); // 1000-1120px, 120-780px: clear
  expectThrow(() => scene(1080, 1920, 200, 120, null, v), "#sz-label"); // the top ends at 288px
  expectThrow(() => scene(1080, 1920, 1000), "#sz-label"); // 72px from the left: inside the old 6% margin, not HyperFrames' 120px
  scene(1080, 1920, 400, 120, null, { x: 120, bw: 768 }); // up to 888px across above 840px
  expectThrow(() => scene(1080, 1920, 1000, 120, null, { x: 120, bw: 768 }), "780px right edge below 840px"); // TikTok's rail
  expectThrow(() => scene(1080, 1350, 820), "feed safe zone"); // feed: the bottom 35% starts at 878px
  scene(1920, 1080, 940); // landscape: not checked
  scene(1080, 1080, 940); // square: not checked
  expectThrow(() => scene(1080, 1920, 1200, 120, null, { svg: true, ...v }), "#sz-label"); // an <svg data-keep-clear> measures as drawn
  scene(1920, 1080, 940, 120, null, { sized: false }); // a root with no size yet: never throws in landscape or square
  scene(1080, 1080, 940, 120, null, { sized: false });
  scene(1080, 1920, 1200, 120, null, { sized: false }); // nor in vertical: nothing can be measured
  // In the render a root is static in page flow while its script runs: index.html's root as tall as every scene stacked
  // (so a square frame looked vertical), a later scene's host a frame down while its label is laid out at the top. The
  // kit measures such a root placed (absolute, at the frame's corner and size) and puts its style back.
  const inFlow = (w, h, top, hostTop, style = null) => {
    let on = false, set = {}; // on: the kit holds the root placed, by the properties in `set`
    const px = (p, flow) => (set.position === "absolute" && p in set ? parseFloat(set[p]) : flow); // an unset one keeps its flow value
    const root = { matches: (s) => s === "#sz", offsetWidth: w, offsetHeight: 9 * h, _style: style,
      style: { setProperty: (p, v) => { on = true; set[p] = v; root._style = `${root._style ?? ""}${p}:${v};`; } },
      getAttribute: (a) => (a === "style" ? root._style : { "data-width": String(w), "data-height": String(h) }[a] ?? null),
      setAttribute: (a, v) => { root._style = v; on = false; set = {}; }, removeAttribute: () => { root._style = null; on = false; set = {}; },
      getBoundingClientRect: () => ({ left: px("left", 8), top: px("top", hostTop), width: px("width", w), height: px("height", 9 * h) }) };
    const label = { id: "sz-label", classList: { contains: () => false }, matches: () => false, style: {}, closest: () => null,
      getBoundingClientRect: () => ({ left: 120, top, width: 600, height: 120 }) };
    nodes["#sz"] = Object.assign(root, { querySelectorAll: (s) => (s === "[data-keep-clear]" ? [label] : []) });
    globalThis.getComputedStyle = (n) => ({ display: "block", position: n === root && !on ? "static" : "absolute" });
    queued.length = 0;
    window.showhowKit({ fromTo: () => {} }, { root: "#sz" });
    queued[0]();
    if (on || root._style !== style) throw new Error(`the kit left the root placed: style ${root._style}, was ${style}`);
  };
  inFlow(1080, 1080, 940, 8); // square: its stacked height is not a frame taller than wide
  inFlow(1080, 1920, 400, 1928); // vertical, the host a frame down: the label at 400px is inside the zone
  inFlow(1080, 1920, 400, 1928, "width:1080px;height:1920px"); // the runtime's own style attribute comes back as it was
  expectThrow(() => inFlow(1080, 1920, 1200, 1928), "#sz-label"); // and one really outside still throws
  // A label in a scene whose script has not registered its timeline yet is laid out later; that scene's own kit checks it.
  globalThis.__timelines = {};
  scene(1080, 1920, 1200, 120, "rail-window");
  globalThis.__timelines["rail-window"] = {};
  expectThrow(() => scene(1080, 1920, 1200, 120, "rail-window", v), "#sz-label");
  delete globalThis.__timelines;
}

console.log("ok");
