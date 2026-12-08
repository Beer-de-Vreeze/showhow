// showhow cast: moves for a 2D character placed by scripts/cast.py (references/characters.md).
// Every move writes fromTo tweens with immediateRender:false at a fixed time, so each frame is a function of t.
//
//   const bear = showhowCast(tl, "#s5b");          // the <svg data-cast="bear" id="s5b"> element
//   bear.peek(1, { from: "bottom-left", hold: 2 }).enter(4, { from: "right", style: "hop" })
//       .pose(5, { "arm-r": -60, head: 8 }).mouth(5, "open").blink(5.6).exit(7, { to: "right" });
//
// Moves chain and remember: every part keeps the pose its last move left it in, and the next move starts from there,
// so combine them freely; write each character's moves in time order, since a move starts from the ones written before it,
// and let a move on a part finish before the next one on that part starts (a move that starts mid-way starts from the
// earlier move's end pose, a visible snap). Angles are degrees clockwise around the part's pivot (cast.json).
// The character rests where its CSS puts it (left/top, never a CSS transform); give it opacity: 0 when it enters later.
// It never comes to rest over an element marked data-keep-clear (captions, highlights, counters, key text): such a
// move throws, naming the element, so the composition fails loudly instead of hiding what the viewer must see.
// With showhowCast(tl, sel, { inFrame: true }) (a scenario's doer, references/scenario.md) a move that would rest the
// character's box partly outside the frame throws too, so a format laid out too tight fails in every format's check.
// The character may stand in a set that a format's CSS scales and moves: its x and y are in its own pixels.
(function () {
  const OUT = { top: [0, -1], bottom: [0, 1], left: [-1, 0], right: [1, 0], "top-left": [-1, -1], "top-right": [1, -1], "bottom-left": [-1, 1], "bottom-right": [1, 1] };
  // The body's lean when only the head shows: the feet point out of the frame (clockwise degrees from upright).
  const LEAN = { bottom: 0, "bottom-left": 40, "bottom-right": -40, left: 90, right: -90, top: 180, "top-left": 135, "top-right": -135 };
  const MOUTHS = ["smile", "open", "flat", "frown"];
  const CLEAR = 16; // px the character keeps from a data-keep-clear element

  // ---- geometry, in composition pixels of a scene's frame; read once the scene is laid out (hidden scenes keep their layout)
  const frameOf = (n) => n.closest("[data-composition-id]") || document.body;
  const geometry = (frameEl) => {
    const f = frameEl.getBoundingClientRect();
    const W = Number(frameEl.getAttribute("data-width")) || f.width || 1920;
    const H = Number(frameEl.getAttribute("data-height")) || f.height || 1080;
    const k = f.width ? f.width / W : 1;
    const box = (n) => { const r = n.getBoundingClientRect(); return { x: (r.left - f.left) / k, y: (r.top - f.top) / k, w: r.width / k, h: r.height / k }; };
    return { W, H, box };
  };
  // The data-keep-clear element (its name) that box b, in frameEl's pixels, would cover from t to `until`; null when none.
  // shortcut: checks where a move comes to rest (the unrotated box; for a peek, the head, over its hold), not the path on
  // the way, a tilted or scaled outline, or a caption that appears later while the character still stands there (the
  // next move is not known yet); check those too if a character ever covers a caption in a render.
  const covered = (frameEl, b, t, until = t) => {
    const { box } = geometry(frameEl);
    for (const n of document.querySelectorAll("[data-keep-clear]")) {
      // another scene's label is not on screen with this one; this scene's and the enclosing captions' are
      const home = n.closest("[data-composition-id]");
      if (home && !home.contains(frameEl)) continue;
      const clip = n.closest("[data-start]");
      if (clip && frameEl.contains(clip) && clip !== frameEl) {
        const s = Number(clip.getAttribute("data-start")), d = Number(clip.getAttribute("data-duration"));
        if (until < s || (d && t > s + d)) continue;
      }
      const o = box(n);
      if (b.x < o.x + o.w + CLEAR && b.x + b.w + CLEAR > o.x && b.y < o.y + o.h + CLEAR && b.y + b.h + CLEAR > o.y) {
        return n.id ? "#" + n.id : n.tagName.toLowerCase() + (n.className ? "." + String(n.className).split(" ")[0] : "");
      }
    }
    return null;
  };

  function showhowCast(tl, sel, opts = {}) {
    const el = document.querySelector(sel);
    if (!el) throw new Error(`showhowCast: no element ${sel}`);
    let pivots = {};
    try { pivots = JSON.parse(el.getAttribute("data-pivots") || "{}"); } catch (e) { throw new Error(`showhowCast: ${sel} has unreadable data-pivots`); }
    const has = (name) => !!document.querySelector(sel + "-" + name);
    const part = (name) => {
      if (!has(name)) throw new Error(`showhowCast: ${sel} has no part "${name}" (kit parts: see cast.json)`);
      return sel + "-" + name;
    };
    const origin = (name, fallback = "50% 50%") => pivots[name] || fallback;

    // ---- pose memory: the value each move leaves a property at, so the next move starts from it
    const mem = new Map();
    // Opacity starts where the CSS or the kit put it (a hidden character, the mouth shapes not shown), so seeking back
    // before a move restores it; transforms start at the drawn pose.
    const rest = (target, prop) => prop === "opacity" ? parseFloat(getComputedStyle(document.querySelector(target)).opacity)
      : prop.startsWith("scale") ? 1 : 0;
    const valueAt = (target, prop, t) => {
      let best = null;
      for (const s of mem.get(target + "|" + prop) || []) if (s.start <= t + 1e-6 && (!best || s.start >= best.start)) best = s;
      return best ? best.value : rest(target, prop);
    };
    // Tween target's props to the given values over dur from time t, starting wherever earlier moves left them.
    const to = (target, props, t, { dur = 0.3, ease = "power2.inOut", transformOrigin } = {}) => {
      const from = {};
      for (const [k, v] of Object.entries(props)) {
        from[k] = valueAt(target, k, t);
        (mem.get(target + "|" + k) || mem.set(target + "|" + k, []).get(target + "|" + k)).push({ start: t, value: v });
      }
      const extra = transformOrigin ? { transformOrigin } : {};
      tl.fromTo(target, { ...from, ...extra }, { ...props, ...extra, duration: dur, ease, immediateRender: false }, t);
    };

    const frameEl = frameOf(el);
    const geo = () => geometry(frameEl);
    // Throws when a box the character rests in from t to `until` overlaps a data-keep-clear element visible then.
    const keepClear = (b, t, what, until = t) => {
      const { W, H } = geo();
      if (opts.inFrame && what !== "peek" && (b.x < -0.5 || b.y < -0.5 || b.x + b.w > W + 0.5 || b.y + b.h > H + 0.5)) {
        throw new Error(`showhowCast: ${sel} ${what} at ${t}s would rest partly outside the ${W}x${H} frame (inFrame); lay the format out again or move the character`);
      }
      const name = covered(frameEl, b, t, until);
      if (name) throw new Error(`showhowCast: ${sel} ${what} at ${t}s would cover ${name} (data-keep-clear); move the character or the time`);
    };
    // Composition pixels per pixel of the character's own x and y: above 1 when a format's CSS scales the set it stands in.
    const unit = () => { const w = parseFloat(getComputedStyle(el).width); return w > 0 ? geo().box(el).w / w : 1; };
    const restBox = (t, dx = 0, dy = 0) => { const b = geo().box(el), u = unit(); return { ...b, x: b.x + dx * u, y: b.y + dy * u }; };
    // How far to move (in the character's own pixels) so the whole character is outside the frame on side `from`.
    const offstage = (from) => {
      const { W, H } = geo(), b = restBox(0), u = unit(), [ox, oy] = OUT[from] || OUT.bottom;
      return { x: (ox < 0 ? -(b.x + b.w) - 40 : ox > 0 ? W - b.x + 40 : 0) / u, y: (oy < 0 ? -(b.y + b.h) - 40 : oy > 0 ? H - b.y + 40 : 0) / u };
    };
    const side = (from) => { if (!OUT[from]) throw new Error(`showhowCast: unknown side "${from}"; use ${Object.keys(OUT).join(", ")}`); return from; };

    el.style.transformOrigin = "50% 100%"; // the whole character turns and squashes around its feet
    const facingAt = (t) => valueAt(sel, "facing", t) || 1; // 1 right, -1 left (face); kept apart from scaleX, which a pop zeroes

    const api = {
      // Any parts to any pose: { "arm-r": -60, head: 8 } rotates around each pivot; an object sets any GSAP transform
      // ({ "arm-l": { rotation: 30, x: 4 }, eyes: { x: 3 } }). 0 is the drawn rest pose.
      pose(t, parts, { dur = 0.3, ease = "power2.inOut" } = {}) {
        for (const [name, v] of Object.entries(parts)) {
          to(part(name), typeof v === "number" ? { rotation: v } : v, t, { dur, ease, transformOrigin: origin(name) });
        }
        return api;
      },
      // The whole character, relative to its resting place: { x, y, rotation, scale }.
      move(t, { dur = 0.6, ease = "power2.inOut", ...props } = {}) {
        if ("scale" in props) { props.scaleY = props.scale; props.scaleX = props.scale * facingAt(t); delete props.scale; }
        to(sel, props, t, { dur, ease });
        keepClear(restBox(t, props.x ?? valueAt(sel, "x", t), props.y ?? valueAt(sel, "y", t)), t + dur, "move");
        return api;
      },
      // Comes in from any side or corner and lands in its resting place. style: slide, hop (an arc and a squash), pop
      // (grows in place, from nowhere) or walk (from left or right, stepping).
      enter(t, { from = "bottom", style = "slide", dur } = {}) {
        const facing = facingAt(t);
        to(sel, { opacity: 1 }, t, { dur: 0 });
        if (style === "pop") {
          to(sel, { x: 0, y: 0, rotation: 0, scaleX: 0, scaleY: 0 }, t, { dur: 0 });
          to(sel, { scaleX: facing, scaleY: 1 }, t, { dur: dur ?? 0.45, ease: "back.out(2.2)" });
        } else if (style === "walk") {
          const d = dur ?? 0.9, steps = Math.max(2, Math.round(d / 0.22)), step = d / steps;
          if (from !== "left" && from !== "right") throw new Error(`showhowCast: ${sel} walks in from left or right, not "${from}"`);
          const o = offstage(from);
          to(sel, { x: o.x, y: 0, rotation: 0, scaleX: facing, scaleY: 1 }, t, { dur: 0 });
          to(sel, { x: 0 }, t, { dur: d, ease: "power1.out" });
          for (let i = 0; i < steps; i++) {
            const s = t + i * step;
            to(sel, { y: -14 }, s, { dur: step / 2, ease: "sine.out" });
            to(sel, { y: 0 }, s + step / 2, { dur: step / 2, ease: "sine.in" });
            const leg = i % 2 ? "leg-r" : "leg-l";
            if (has(leg)) { to(part(leg), { rotation: i % 2 ? -14 : 14 }, s, { dur: step / 2, transformOrigin: origin(leg) }); to(part(leg), { rotation: 0 }, s + step / 2, { dur: step / 2, transformOrigin: origin(leg) }); }
          }
        } else {
          const o = offstage(side(from)), d = dur ?? (style === "hop" ? 0.5 : 0.6);
          to(sel, { x: o.x, y: o.y, rotation: 0, scaleX: facing, scaleY: 1 }, t, { dur: 0 });
          if (style === "hop" && o.y === 0) { // from a side: travel across while arcing up and down
            to(sel, { x: 0 }, t, { dur: d, ease: "power1.out" });
            to(sel, { y: -120 }, t, { dur: d / 2, ease: "power2.out" });
            to(sel, { y: 0 }, t + d / 2, { dur: d / 2, ease: "power2.in" });
          } else {
            to(sel, { x: 0, y: 0 }, t, { dur: d, ease: style === "hop" ? "back.out(1.5)" : "power3.out" });
          }
          if (style === "hop") api.squash(t + d);
        }
        keepClear(restBox(t), t + (dur ?? { pop: 0.45, walk: 0.9, hop: 0.5 }[style] ?? 0.6), "enter");
        return api;
      },
      // Leaves to any side or corner; style: slide, hop (a small crouch first) or pop (shrinks away).
      exit(t, { to: dest = "bottom", style = "slide", dur } = {}) {
        if (style === "pop") {
          to(sel, { scaleX: 0, scaleY: 0 }, t, { dur: dur ?? 0.35, ease: "back.in(2)" });
          return api;
        }
        const o = offstage(side(dest));
        let s = t;
        if (style === "hop") { api.squash(t, { amount: 0.85 }); s = t + 0.12; }
        to(sel, { x: o.x, y: o.y }, s, { dur: dur ?? 0.45, ease: "power2.in" });
        return api;
      },
      // Pops up from an edge or a corner with only the head in frame, like a cartoon: the body leans out of the frame
      // (from "top" it hangs upside down). show: how much of the head shows (0.5 half, 1 all). along: where on an edge
      // (0 to 1; default where the character's CSS puts it). hold: seconds before it ducks back (Infinity stays).
      peek(t, { from = "bottom", show = 0.85, along, hold = 2, tilt = 0, curious = true } = {}) {
        side(from);
        const { W, H, box } = geo(), b = restBox(0), hd = box(document.querySelector(part("head")));
        const [ox, oy] = OUT[from];
        // a corner clips the head on two sides, so it comes further in to show as much as an edge does
        const r = Math.max(hd.w, hd.h) / 2, inset = r * (2 * show - 1) + (ox && oy ? r * 0.3 : 0);
        const hx = hd.x + hd.w / 2, hy = hd.y + hd.h / 2;
        const px = ox < 0 ? inset : ox > 0 ? W - inset : along != null ? along * W : hx;
        const py = oy < 0 ? inset : oy > 0 ? H - inset : along != null ? along * H : hy;
        // translate so the head centre lands on (px, py) after turning around the feet
        const deg = LEAN[from] + tilt, a = (deg * Math.PI) / 180, fx = b.x + b.w / 2, fy = b.y + b.h;
        const vx = (hx - fx) * facingAt(t), vy = hy - fy;
        const x = px - fx - (vx * Math.cos(a) - vy * Math.sin(a)), y = py - fy - (vx * Math.sin(a) + vy * Math.cos(a));
        const len = Math.hypot(ox, oy), away = 2 * r + 60;
        const hidden = { x: x + (ox / len) * away, y: y + (oy / len) * away };
        keepClear({ x: px - r, y: py - r, w: 2 * r, h: 2 * r }, t + 0.45, "peek", t + 0.45 + (Number.isFinite(hold) ? hold : 1e9));
        to(sel, { opacity: 1 }, t, { dur: 0 });
        to(sel, { ...hidden, rotation: deg, scaleY: 1 }, t, { dur: 0 });
        to(sel, { x, y }, t, { dur: 0.45, ease: "back.out(1.7)" });
        if (curious && hold > 0.9) api.pose(t + 0.55, { head: 10 }, { dur: 0.25 }).pose(t + Math.min(hold, 3) - 0.1, { head: 0 }, { dur: 0.25 });
        if (Number.isFinite(hold)) to(sel, hidden, t + 0.45 + hold, { dur: 0.3, ease: "power2.in" });
        return api;
      },
      // One hop in place, with a squash on landing.
      hop(t, { height = 60, dur = 0.4 } = {}) {
        const y = valueAt(sel, "y", t);
        to(sel, { y: y - height }, t, { dur: dur / 2, ease: "power2.out" });
        to(sel, { y }, t + dur / 2, { dur: dur / 2, ease: "power2.in" });
        return api.squash(t + dur);
      },
      // Squash and stretch around the feet: a landing, a crouch before a jump.
      squash(t, { amount = 0.88, dur = 0.24 } = {}) {
        const sy = valueAt(sel, "scaleY", t) || 1;
        to(sel, { scaleY: sy * amount }, t, { dur: dur * 0.35, ease: "power2.out" });
        to(sel, { scaleY: sy }, t + dur * 0.35, { dur: dur * 0.65, ease: "back.out(3)" });
        return api;
      },
      // Raises an arm and waves it `times` times, then lowers it.
      wave(t, { arm = "arm-r", times = 3, up = -130, swing = 20 } = {}) {
        api.pose(t, { [arm]: up }, { dur: 0.25, ease: "power2.out" });
        for (let i = 0; i < times; i++) api.pose(t + 0.25 + i * 0.25, { [arm]: i % 2 ? up : up - swing }, { dur: 0.25, ease: "sine.inOut" });
        return api.pose(t + 0.25 + times * 0.25, { [arm]: 0 }, { dur: 0.3 });
      },
      // Points an arm at an element (at: a selector) or at an angle, holds, lowers it. Without `arm` it uses the arm on
      // the target's side, so the arm never swings across the body or behind the head. It aims from the upright pose:
      // point while standing, not while leaning in a peek.
      point(t, { arm, at, angle, hold = 1.2 } = {}) {
        let deg = angle;
        const facing = facingAt(t), b = restBox(0);
        if (at != null) {
          const target = document.querySelector(at);
          if (!target) throw new Error(`showhowCast: ${sel} point: no element ${at}`);
          const { box } = geo(), g = box(target);
          const left = g.x + g.w / 2 < b.x + b.w / 2 + valueAt(sel, "x", t);
          arm = arm || ((left === facing > 0) ? "arm-l" : "arm-r");
          const a = box(document.querySelector(part(arm)));
          const [pxp, pyp] = origin(arm, "50% 5%").split(" ").map((v) => parseFloat(v) / 100);
          let sx = a.x + a.w * pxp;
          if (facing < 0) sx = 2 * (b.x + b.w / 2) - sx;
          sx += valueAt(sel, "x", t) * unit();
          const sy = a.y + a.h * pyp + valueAt(sel, "y", t) * unit();
          deg = (Math.atan2(-(g.x + g.w / 2 - sx), g.y + g.h / 2 - sy) * 180) / Math.PI * facing;
        }
        if (deg == null) throw new Error(`showhowCast: ${sel} point needs at or angle`);
        arm = arm || "arm-r";
        api.pose(t, { [arm]: deg }, { dur: 0.3, ease: "back.out(1.6)" });
        return Number.isFinite(hold) ? api.pose(t + 0.3 + hold, { [arm]: 0 }, { dur: 0.3 }) : api;
      },
      // Carries a placed prop (prop: a selector) to a slot of the set (to: "desk-left"): at t the prop's hold anchor snaps to
      // the hand, the tip of `arm` (default the arm on the prop's side), and the character walks dx, dy while the arm keeps
      // its pose, so the hand and the prop move together and the prop's rest anchor lands on the slot at t + dur. Reach
      // first (point(t - 0.6, { at: prop, hold: Infinity }), or pose the arm), so the snap is small. Prop and character
      // use one tween each way, so the prop is on the hand at every time, forward or backward.
      // shortcut: the character is upright and not scaled by a move (a format may scale its whole set), the hand is one arm-width above the arm's tip, a prop is carried
      // only by the character that carries it first; change that if a scene hands a prop from one character to another.
      carry(t, { prop, to: slot, arm, dur = 1, ease = "power2.inOut" } = {}) {
        const P = document.querySelector(prop || "");
        if (!P) throw new Error(`showhowCast: ${sel} carry: no prop ${prop}`);
        const a = (P.getAttribute("data-anchors") || "").split(" ").map(Number);
        if (a.length !== 4 || a.some(Number.isNaN)) throw new Error(`showhowCast: ${sel} carry: ${prop} has no anchors (run prop.py inject)`);
        // the set the prop stands in: a set layer in the prop's own container (prop.py puts both there; the prop may sit in a
        // wrapper inside it), never another scene's
        const S = P.closest(":has(> [data-slots])")?.querySelector(":scope > [data-slots]");
        if (!S) throw new Error(`showhowCast: ${sel} carry: ${prop} has no set beside it; put it in the container of an <svg data-set> layer (prop.py inject)`);
        const slots = Object.fromEntries(S.getAttribute("data-slots").split(" ").filter(Boolean).map((s) => [s.split(":")[0], s.split(":")[1].split(",").map(Number)]));
        if (!slots[slot]) throw new Error(`showhowCast: ${sel} carry: no slot "${slot}"; the set's slots: ${Object.keys(slots).join(", ")}`);
        const { box } = geo(), pb = box(P), k = pb.w / Number(P.getAttribute("viewBox").split(" ")[2]);
        const b = restBox(0), facing = facingAt(t), x0 = valueAt(sel, "x", t), y0 = valueAt(sel, "y", t), u = unit();
        arm = arm || ((pb.x + pb.w / 2 < b.x + b.w / 2) === facing > 0 ? "arm-l" : "arm-r");
        const A = box(document.querySelector(part(arm))), [qx, qy] = origin(arm, "50% 5%").split(" ").map((v) => parseFloat(v) / 100);
        const ox = A.x + A.w * qx, oy = A.y + A.h * qy, vx = A.x + A.w / 2 - ox, vy = A.y + A.h - A.w / 2 - oy;
        const r = (valueAt(part(arm), "rotation", t) * Math.PI) / 180;
        let hx = ox + vx * Math.cos(r) - vy * Math.sin(r);
        if (facing < 0) hx = 2 * (b.x + b.w / 2) - hx;
        hx += x0 * u;
        const hy = oy + vx * Math.sin(r) + vy * Math.cos(r) + y0 * u;
        // the prop's offset with its hold anchor on the hand, and with its rest anchor on the slot (in set pixels from the set's
        // corner), in composition pixels; each is tweened in its own pixels (the prop's k, the character's u)
        const sb = box(S), sk = sb.w / (Number((S.getAttribute("viewBox") || "").split(" ")[2]) || sb.w);
        const sx = hx - pb.x - a[2] * k, sy = hy - pb.y - a[3] * k;
        const fx = sb.x + slots[slot][0] * sk - pb.x - a[0] * k, fy = sb.y + slots[slot][1] * sk - pb.y - a[1] * k;
        to(prop, { x: sx / k, y: sy / k }, t, { dur: 0 });
        to(prop, { x: fx / k, y: fy / k }, t, { dur, ease });
        to(sel, { x: x0 + (fx - sx) / u, y: y0 + (fy - sy) / u }, t, { dur, ease });
        keepClear(restBox(t, x0 + (fx - sx) / u, y0 + (fy - sy) / u), t + dur, "carry");
        keepClear({ x: pb.x + fx, y: pb.y + fy, w: pb.w, h: pb.h }, t + dur, `carry of ${prop}`);
        return api;
      },
      // Rocks one part (an ear, a tail, a strand of hair) back and forth around its pivot.
      wiggle(t, name, { deg = 12, times = 2, dur = 0.18 } = {}) {
        for (let i = 0; i < times * 2; i++) api.pose(t + i * dur, { [name]: i % 2 ? 0 : deg }, { dur, ease: "sine.inOut" });
        return api;
      },
      // Nods (head dips) or shakes (head turns side to side) `times` times.
      nod(t, { times = 2, depth = 8 } = {}) {
        const h = part("head");
        for (let i = 0; i < times; i++) { to(h, { y: depth }, t + i * 0.32, { dur: 0.16 }); to(h, { y: 0 }, t + i * 0.32 + 0.16, { dur: 0.16 }); }
        return api;
      },
      shake(t, { times = 2, deg = 10 } = {}) {
        for (let i = 0; i < times; i++) { api.pose(t + i * 0.3, { head: -deg }, { dur: 0.15 }); api.pose(t + i * 0.3 + 0.15, { head: deg }, { dur: 0.15 }); }
        return api.pose(t + times * 0.3, { head: 0 }, { dur: 0.15 });
      },
      // Looks left, right, up or down: the head tilts and the eyes (when the kit has them) shift; hold then back.
      look(t, dir = "right", { hold = 1 } = {}) {
        const eyes = { left: [-5, 0], right: [5, 0], up: [0, -4], down: [0, 4] }[dir];
        if (!eyes) throw new Error(`showhowCast: look "${dir}"; use left, right, up or down`);
        const tiltBy = { left: -10, right: 10, up: 0, down: 0 }[dir], [ex, ey] = eyes;
        api.pose(t, { head: tiltBy }, { dur: 0.25 });
        if (has("eyes")) api.pose(t, { eyes: { x: ex, y: ey } }, { dur: 0.2 });
        if (!Number.isFinite(hold)) return api;
        api.pose(t + 0.25 + hold, { head: 0 }, { dur: 0.25 });
        return has("eyes") ? api.pose(t + 0.25 + hold, { eyes: { x: 0, y: 0 } }, { dur: 0.2 }) : api;
      },
      // Turns to face left or right (a mirror; the starters are drawn front-facing, so this swaps the hand holding a prop).
      face(t, dir = "right") {
        if (dir !== "left" && dir !== "right") throw new Error(`showhowCast: face "${dir}"; use left or right`);
        const f = dir === "left" ? -1 : 1;
        (mem.get(sel + "|facing") || mem.set(sel + "|facing", []).get(sel + "|facing")).push({ start: t, value: f });
        to(sel, { scaleX: f * Math.abs(valueAt(sel, "scaleY", t) || 1) }, t, { dur: 0.2 });
        return api;
      },
      // Blinks `times` times (needs an "eyes" part).
      blink(t, { times = 1 } = {}) {
        const e = part("eyes");
        for (let i = 0; i < times; i++) {
          to(e, { scaleY: 0.1 }, t + i * 0.28, { dur: 0.07, ease: "power1.in", transformOrigin: origin("eyes") });
          to(e, { scaleY: 1 }, t + i * 0.28 + 0.07, { dur: 0.1, ease: "power1.out", transformOrigin: origin("eyes") });
        }
        return api;
      },
      // Shows one mouth shape from the kit: smile (the drawn rest), open, flat or frown.
      mouth(t, shape = "smile") {
        if (!MOUTHS.includes(shape)) throw new Error(`showhowCast: mouth "${shape}"; use ${MOUTHS.join(", ")}`);
        part("mouth-" + shape);
        for (const m of MOUTHS) if (has("mouth-" + m)) to(sel + "-mouth-" + m, { opacity: m === shape ? 1 : 0 }, t, { dur: 0 });
        return api;
      },
      // Flaps the mouth open and closed while the character's own line plays (no lip sync), then rests on a smile.
      talk(t, { dur = 1.5, rate = 7 } = {}) {
        const n = Math.max(1, Math.floor(dur * rate));
        for (let i = 0; i < n; i++) api.mouth(t + i / rate, i % 2 ? "smile" : "open");
        return api.mouth(t + n / rate, "smile");
      },
      // Stays alive while on screen: a slow sway and a blink every few seconds, for `dur` seconds.
      idle(t, { dur = 4, sway = 2 } = {}) {
        for (let s = 0, i = 0; s + 1.6 <= dur; s += 1.6, i++) api.move(t + s, { rotation: i % 2 ? -sway : sway, dur: 1.6, ease: "sine.inOut" });
        api.move(t + Math.floor(dur / 1.6) * 1.6, { rotation: 0, dur: 0.4, ease: "sine.inOut" });
        if (has("eyes")) for (let s = 1.2; s < dur; s += 2.9) api.blink(t + s);
        return api;
      },
    };
    return api;
  }
  // The data-keep-clear element a placed element would cover from t to `until`, or null: kit.state's check, the same geometry.
  showhowCast.covers = (n, t, until = t) => { const f = frameOf(n); return covered(f, geometry(f).box(n), t, until); };
  window.showhowCast = showhowCast;
})();
