// showhow cast: moves for a 2D character placed by scripts/cast.py (references/characters.md).
// Every move writes fromTo tweens with immediateRender:false at a fixed time, so each frame is a function of t.
//
//   const mika = showhowCast(tl, "#s5m");          // the <svg data-cast="mika" id="s5m"> element
//   mika.hopIn(2.35); mika.wave(2.85, { times: 3 }); mika.hopOut(3.75);
//
// The character's svg starts hidden in CSS (opacity: 0) when it enters later; hopIn, walkIn and peek make it visible.
// Part ids are "<svg id>-<part>" (cast.py prefixes them); pivots come from the kit's cast.json via data-pivots.
(function () {
  function showhowCast(tl, sel, opts = {}) {
    const el = document.querySelector(sel);
    if (!el) throw new Error(`showhowCast: no element ${sel}`);
    let pivots = {};
    try { pivots = JSON.parse(el.getAttribute("data-pivots") || "{}"); } catch (e) { throw new Error(`showhowCast: ${sel} has unreadable data-pivots`); }
    const part = (name) => {
      const p = sel + "-" + name;
      if (!document.querySelector(p)) throw new Error(`showhowCast: ${sel} has no part "${name}" (kit parts: see cast.json)`);
      return p;
    };
    const origin = (name, fallback) => pivots[name] || fallback;
    const at = (target, from, to, t) => tl.fromTo(target, from, { ...to, immediateRender: false }, t);

    return {
      // Enters from below (or above) on a short arc and lands with a small overshoot.
      hopIn(t, { from = "bottom", dist = 700, dur = 0.42 } = {}) {
        const d = from === "top" ? -dist : dist;
        at(sel, { y: d, opacity: 1 }, { y: 0, opacity: 1, duration: dur, ease: "back.out(1.4)" }, t);
      },
      hopOut(t, { to = "bottom", dist = 700, dur = 0.3 } = {}) {
        at(sel, { y: 0 }, { y: to === "top" ? -dist : dist, duration: dur, ease: "power2.in" }, t);
      },
      // Walks in sideways: the body travels, bobs once per step, and the legs lift in turn.
      walkIn(t, { fromX = -520, dur = 0.9, steps = 4, bob = 14 } = {}) {
        at(sel, { x: fromX, opacity: 1 }, { x: 0, opacity: 1, duration: dur, ease: "power2.out" }, t);
        const step = dur / steps;
        for (let i = 0; i < steps; i++) {
          at(sel, { y: 0 }, { y: -bob, duration: step / 2, ease: "sine.out", yoyo: true, repeat: 1 }, t + i * step);
          const leg = i % 2 ? "leg-r" : "leg-l";
          if (document.querySelector(sel + "-" + leg)) at(part(leg), { y: 0 }, { y: -bob * 0.7, duration: step / 2, yoyo: true, repeat: 1 }, t + i * step);
        }
      },
      // Raises an arm and waves it `times` times.
      wave(t, { arm = "arm-r", times = 3, up = -130, swing = 20 } = {}) {
        const a = part(arm), o = origin(arm, "50% 5%");
        at(a, { rotation: 0 }, { rotation: up, duration: 0.25, ease: "power2.out", transformOrigin: o }, t);
        let last = up;
        for (let i = 0; i < times; i++) {
          const [r0, r1] = i % 2 ? [up - swing, up] : [up, up - swing];
          at(a, { rotation: r0 }, { rotation: r1, duration: 0.25, ease: "sine.inOut", transformOrigin: o }, t + 0.25 + i * 0.25);
          last = r1;
        }
        // and back down to rest
        at(a, { rotation: last }, { rotation: 0, duration: 0.3, ease: "power2.inOut", transformOrigin: o }, t + 0.25 + times * 0.25);
      },
      // A hop in place.
      hop(t, { height = 60, dur = 0.4 } = {}) {
        at(sel, { y: 0 }, { y: -height, duration: dur / 2, ease: "power2.out", yoyo: true, repeat: 1 }, t);
      },
      // Peeks in from an edge, holds, ducks back: the svg's resting place is just outside the frame.
      peek(t, { dist = 250, hold = 2.5, axis = "y" } = {}) {
        const into = axis === "y" ? { y: -dist } : { x: dist };
        const home = axis === "y" ? { y: 0 } : { x: 0 };
        at(sel, { ...home, opacity: 1 }, { ...into, opacity: 1, duration: 0.45, ease: "back.out(1.6)" }, t);
        at(sel, into, { ...home, duration: 0.3, ease: "power2.in" }, t + 0.45 + hold);
      },
      // Rocks one part (an ear, a tail, a strand of hair) back and forth.
      wiggle(t, name, { deg = 12, times = 2, dur = 0.18 } = {}) {
        at(part(name), { rotation: 0 }, { rotation: deg, duration: dur, ease: "sine.inOut", yoyo: true, repeat: times * 2 - 1, transformOrigin: origin(name, "50% 100%") }, t);
      },
    };
  }
  window.showhowCast = showhowCast;
})();
