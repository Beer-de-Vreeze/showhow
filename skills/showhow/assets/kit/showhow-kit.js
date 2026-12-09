// showhow kit: rings, cursor, click ripples and the step counter for a HyperFrames scene.
// Write every element in the scene's HTML with a stable id; the kit only measures and tweens.
// Every tween is a fromTo with immediateRender:false, so out-of-order seeks by render workers
// give the same frame. Call the functions after document.fonts.ready, before registering tl.
//
//   const kit = showhowKit(tl, { root: "#root", cursor: "#sh-cursor", cursorStart: [960, 900] });
//   kit.ring(2.0, "#btn-save", "#ring-01", 1.5);   // ring element on the target for 1.5s
//   kit.move(1.2, "#btn-save");                      // cursor tip to the target centre; call in time order
//   kit.ripple(1.9, "#btn-save", "#ripple-01");      // click ripple at the target centre
//   kit.counter(4.0, 2);                             // "#sh-count-1" out, "#sh-count-2" in
// 2D motion styles (references/motion-2d.md); the GSAP plugins come from the page's local gsap, never a CDN:
//   kit.draw(1.0, "#line-1", 0.8);                   // DrawSVG: the path draws itself (hide it in CSS first)
//   kit.words(1.0, "#quote");                        // SplitText: whole words rise out of a mask, 5 frames apart
//   kit.count(1.0, "#num", 0, 1700, 1.2);            // the number ticks from 0 to 1700
//   kit.bar(1.0, "#bar", "#bar-num", 8, 24, 1);      // the bar grows and its number ticks with it, always in step
//   kit.morph(1.0, "#shape", "M0 0L9 9", 0.8);       // MorphSVG: the path becomes the given path
//   kit.along(1.0, "#dot", "#route", 2);             // MotionPath: the element travels along the path
//   kit.rise(1.0, ["#a", "#b", "#c"]);               // flat scenes: each element settles up 24px, 0.15s apart
// Promo look; the layout recipes in assets/recipes use these (motion-blocks.md, Layout menu):
//   kit.cam(0, "#vp", [{ t: 0, cx: 720, cy: 420, z: 0.8 }, { t: 1.3, cx: 751, cy: 220, z: 2.1, ry: -12 }]);
//                                                    // page camera: .sh-cam viewport, .sh-cam-page inside; keys in page
//                                                    // pixels, in-out eased; z is CSS zoom; rx ry rz tilt in degrees
//                                                    // about (cx, cy), which sits at the viewport centre plus (ox, oy)
//   kit.dim(1.7, "#vp", [659, 125, 185, 154], 5);    // spotlight: outside the page rect darkens 0.3s, holds 5s, lifts;
//                                                    // throws if the rect shows under a [data-keep-clear] element or the captions
//   kit.chip("#mark", "mark");                       // logo chip top left; "example" = the Example data chip top right
//   kit.grain("#grain", 10);                         // seeded film grain, stepped each frame for 10s
//   kit.whip(0, "#scene", "in");                     // the scene slides in 380px from the right, blurred; "out" leaves left in 0.23s
//   kit.slam(2.8, "#hero");                          // hero number lands at 2.8s on a near-black scrim, ring and shake
//   kit.karaoke(0, "#captions", [{ start: 0.3, end: 3.2, text: "You find it\nin your own files" }]);
//                                                    // promo and update captions: grey words turn ink as they are spoken
// Props placed by scripts/prop.py (load showhow-cast.js too: its geometry checks data-keep-clear):
//   kit.state(6, "#s4m", "locked");                  // the monitor cross-fades from the state it shows to locked at 6s
//   kit.ease.expo, kit.ease.inOut, kit.ease.in, kit.bez(x1, y1, x2, y2)  // entrance, camera and exit eases, any cubic-bezier
//   kit.spring(14, 260, 1)                           // a damped spring (damping, stiffness, tween seconds) as an ease
//   kit.grey(ink, plate)                             // the lightest ink-on-plate grey with 4.5:1, for unspoken words
(function () {
  window.showhowKit = function (tl, opts) {
    // tip: offset from the cursor element's top-left to its arrow tip, shared by move and the press.
    const o = Object.assign({ root: "#root", cursor: "#sh-cursor", cursorStart: [0, 0], countPrefix: "#sh-count-", tip: [8, 5] }, opts);
    const el = (sel) => {
      const e = typeof sel === "string" ? document.querySelector(sel) : sel;
      if (!e) throw new Error(`showhowKit: no element ${sel}`);
      return e;
    };

    // Layout box [x, y, w, h] of a target in root pixels, padded by p, ignoring transforms.
    function R(sel, p = 6) {
      return shown(el(sel), () => box(sel, p));
    }
    // A scene that starts later sits in a host HyperFrames hides with display:none while the kit builds; show those
    // ancestors while fn measures, or every target there has no size.
    function shown(node, fn) {
      const undo = [];
      for (let n = node; n && n.nodeType === 1; n = n.parentElement)
        if (getComputedStyle(n).display === "none") {
          undo.push([n, n.getAttribute("style")]);
          n.style.setProperty("display", "block", "important");
        }
      // restore the style attribute exactly, removing it where showing the element added it
      try { return fn(); } finally { for (const [n, s] of undo) s === null ? n.removeAttribute("style") : n.setAttribute("style", s); }
    }
    function box(sel, p) {
      let e = el(sel);
      const w = e.offsetWidth, h = e.offsetHeight;
      // display:none (or not yet laid out) gives a 0x0 box at 0,0: a ring there points at nothing.
      if (!w || !h) throw new Error(`showhowKit: ${sel} has no size; is it hidden or not rendered yet?`);
      let x = 0, y = 0;
      while (e && !e.matches(o.root)) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; }
      // Walking past the root gives page coordinates; the root needs position: absolute or relative.
      if (!e) throw new Error(`showhowKit: ${sel} is not inside a positioned ${o.root}`);
      return [x - p, y - p, w + 2 * p, h + 2 * p];
    }

    // Static placement in root pixels, measured once at build time; tweens only touch opacity and transforms.
    function place(e, x, y, w, h) {
      Object.assign(e.style, { left: `${x}px`, top: `${y}px` });
      if (w !== undefined) Object.assign(e.style, { width: `${w}px`, height: `${h}px` });
    }

    // dy: known growth of content above the target by time t (it isn't laid out yet when you measure).
    function ring(t, target, ringSel, d, { pad = 6, dy = 0, fadeIn = 0.25, fadeOut = 0.15 } = {}) {
      const [x, y, w, h] = R(target, pad);
      const r = el(ringSel);
      place(r, x, y + dy, w, h);
      tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: fadeIn, immediateRender: false }, t);
      tl.fromTo(r, { opacity: 1 }, { opacity: 0, duration: fadeOut, immediateRender: false }, t + d);
    }

    // The cursor is only required once a scene moves or presses it; ring-only scenes need none.
    let cur = null;
    function cursor() {
      if (!cur) { cur = o.cursorStart.slice(); gsap.set(el(o.cursor), { x: cur[0], y: cur[1] }); }
    }
    function move(t, target, d = 0.6, { tip = o.tip, dy = 0 } = {}) {
      cursor();
      const [x, y, w, h] = R(target, 0);
      const to = [x + w / 2 - tip[0], y + h / 2 - tip[1] + dy];
      tl.fromTo(o.cursor, { x: cur[0], y: cur[1] }, { x: to[0], y: to[1], duration: d, ease: "power2.inOut", immediateRender: false }, t);
      cur = to;
    }

    // press: the cursor squashes over 2 frames and springs back over 3 (30fps) around its tip, so the click reads as physical
    // (timing from motionmaxxing, Apache-2.0). Pass press: false when no cursor is on screen.
    function ripple(t, target, rippleSel, { dy = 0, duration = 0.5, press = true, tip = o.tip } = {}) {
      const [x, y, w, h] = R(target, 0);
      const r = el(rippleSel);
      place(r, x + w / 2, y + h / 2 + dy);
      tl.fromTo(r, { xPercent: -50, yPercent: -50, scale: 0.3, opacity: 0.9 },
        { xPercent: -50, yPercent: -50, scale: 1.6, opacity: 0, duration, ease: "power2.out", immediateRender: false }, t);
      if (!press) return;
      cursor();
      const origin = `${tip[0]}px ${tip[1]}px`;
      tl.fromTo(o.cursor, { scale: 1, transformOrigin: origin }, { scale: 0.86, duration: 0.07, ease: "power2.out", immediateRender: false }, t - 0.07);
      tl.fromTo(o.cursor, { scale: 0.86, transformOrigin: origin }, { scale: 1, duration: 0.1, ease: "power2.out", immediateRender: false }, t);
    }

    function counter(t, n, { fade = 0.3 } = {}) {
      // The first counter span is shown by CSS; counter() switches from n-1 to n, so n starts at 2.
      if (!(n >= 2)) throw new Error(`showhowKit: counter(t, ${n}) switches from step n-1, so n must be 2 or more`);
      el(o.countPrefix + (n - 1)); el(o.countPrefix + n);
      tl.fromTo(o.countPrefix + (n - 1), { opacity: 1 }, { opacity: 0, duration: fade, immediateRender: false }, t);
      tl.fromTo(o.countPrefix + n, { opacity: 0 }, { opacity: 1, duration: fade, immediateRender: false }, t);
    }

    // 2D motion styles. Starting states (hidden paths, offset words) belong in CSS; these tweens only run the entrance.
    // A missing plugin would leave a still frame with no error; name it instead.
    const need = (plugin, fn) => {
      if (typeof window[plugin] === "undefined") throw new Error(`showhowKit: ${fn} needs the ${plugin} loaded and registered`);
    };
    function draw(t, sel, d, { ease = "none" } = {}) {
      need("DrawSVGPlugin", "draw");
      const e = el(sel);
      tl.fromTo(e, { drawSVG: "0%", opacity: 1 }, { drawSVG: "100%", opacity: 1, duration: d, ease, immediateRender: false }, t);
    }

    // Call after document.fonts.ready: SplitText measures the lines. gap 0.15s = 5 frames at 30fps.
    function words(t, sel, { gap = 0.15, duration = 0.33 } = {}) {
      const e = el(sel);
      need("SplitText", "words");
      const s = SplitText.create(e, { type: "words", mask: "words" });
      // The words exist only after the split, so CSS can't hide them: hide them here or the full text shows until t.
      gsap.set(s.words, { yPercent: 110 });
      tl.fromTo(s.words, { yPercent: 110 }, { yPercent: 0, duration, ease: "power3.out", stagger: gap, immediateRender: false }, t);
    }

    // The element's own text is the from value; write it in the HTML so frame 0 shows it.
    function count(t, sel, from, to, d, { decimals = 0 } = {}) {
      const e = el(sel);
      const fmt = (v) => Number(v).toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
      tl.fromTo(e, { textContent: from }, { textContent: to, duration: d, ease: "power1.out", modifiers: { textContent: fmt }, immediateRender: false }, t);
    }

    // A bar and its number as one value: height value / max and the label tick through the same ease and timing,
    // so the drawn bar never disagrees with its label (chart honesty, motion-2d.md). Write the from value in the
    // label's HTML and size the bar's CSS at from / max. SVG <rect> bars pass svgOrigin: "0 <baseline y>".
    function bar(t, sel, label, from, to, d, { max = Math.max(from, to), ease = "power1.out", decimals = 0, svgOrigin } = {}) {
      const e = el(sel), l = el(label);
      if (!(max > 0) || Math.max(from, to) > max) throw new Error(`showhowKit: bar ${sel} needs a max of at least ${Math.max(from, to)}`);
      const origin = svgOrigin ? { svgOrigin } : { transformOrigin: "50% 100%" };
      const fmt = (v) => Number(v).toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
      tl.fromTo(e, { scaleY: from / max, ...origin }, { scaleY: to / max, ...origin, duration: d, ease, immediateRender: false }, t);
      tl.fromTo(l, { textContent: from }, { textContent: to, duration: d, ease, modifiers: { textContent: fmt }, immediateRender: false }, t);
    }

    // The from shape is the path's HTML d, or the end shape of its previous morph (call morphs in time order),
    // so a second morph continues instead of snapping back to the HTML shape. toShape is path data or a path's selector.
    const shapes = new Map();
    function morph(t, sel, toShape, d, { ease = "power2.inOut" } = {}) {
      need("MorphSVGPlugin", "morph");
      const e = el(sel);
      const end = /^\s*[Mm]/.test(toShape) ? toShape : el(toShape).getAttribute("d"); // stored as path data, never "#circle"
      tl.fromTo(e, { attr: { d: shapes.get(e) ?? e.getAttribute("d") } }, { morphSVG: toShape, duration: d, ease, immediateRender: false }, t);
      shapes.set(e, end);
    }

    function along(t, sel, path, d, { ease = "power1.inOut", autoRotate = false } = {}) {
      need("MotionPathPlugin", "along");
      const e = el(sel);
      el(path);
      const mp = { path, align: path, alignOrigin: [0.5, 0.5], autoRotate };
      tl.fromTo(e, { motionPath: { ...mp, start: 0, end: 0 } }, { motionPath: { ...mp, start: 0, end: 1 }, duration: d, ease, immediateRender: false }, t);
    }

    // One fromTo per element, not a stagger, so each element keeps its own tween.
    // blur (px): the words also come into focus, the kinetic-type entrance of the hook-type recipe.
    function rise(t, sels, { gap = 0.15, dy = 24, duration = 0.33, blur = 0 } = {}) {
      const f = blur ? [{ filter: `blur(${blur}px)` }, { filter: "blur(0px)" }] : [{}, {}];
      sels.forEach((sel, i) => {
        tl.fromTo(el(sel), { y: dy, opacity: 0, ...f[0] }, { y: 0, opacity: 1, ...f[1], duration, ease: "power3.out", immediateRender: false }, t + i * gap);
      });
    }

    // Promo look (layout recipes in assets/recipes). The eases are cubic-beziers solved here, so no CustomEase plugin is needed.
    function bez(x1, y1, x2, y2) {
      const c = (a, b, s) => 3 * (1 - s) * (1 - s) * s * a + 3 * (1 - s) * s * s * b + s * s * s;
      return (p) => {
        let lo = 0, hi = 1;
        for (let i = 0; i < 30; i++) { const m = (lo + hi) / 2; if (c(x1, x2, m) < p) lo = m; else hi = m; }
        return c(y1, y2, (lo + hi) / 2);
      };
    }
    const ease = { expo: bez(0.16, 1, 0.3, 1), inOut: bez(0.65, 0, 0.35, 1), in: bez(0.55, 0, 1, 0.45), whipIn: bez(0.1, 0.9, 0.2, 1) };

    // Page camera: the camera's 8 numbers are CSS custom properties on the viewport, and showhow-kit.css turns them
    // into zoom (re-rasterised, so text stays sharp) plus translate and tilt about the point looked at.
    const CAM = ["cx", "cy", "z", "rx", "ry", "rz", "ox", "oy"];
    const pages = new Map(), shots = new Map();
    // cover: true moves each key only as far as needed so the page covers the whole viewport (zoom raised to the
    // least that covers, the look point pulled in from the page edge), for full-bleed screens on feed and vertical.
    // coverTop: the px at the viewport's top that an opaque scrim hides, so the page's top edge may sit under it.
    function cam(t, viewport, keys, { cover = false, coverTop = 0 } = {}) {
      const vp = el(viewport);
      const page = vp.querySelector(".sh-cam-page");
      if (!page) throw new Error(`showhowKit: cam ${viewport} has no .sh-cam-page inside`);
      if (!keys.length) throw new Error(`showhowKit: cam ${viewport} needs at least one key`);
      keys.forEach((k, i) => {
        if (!(k.t >= (i ? keys[i - 1].t : 0))) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} (t ${k.t}) is before the key ahead of it; keys go in time order from 0`);
        if (!(k.z > 0)) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} needs a zoom z above 0`);
      });
      // Measured before the keys set --z (kit.css starts it at 1), so the sizes are page pixels; a second cam on the
      // same viewport reuses the first size, since the page is zoomed by then.
      const [pw, ph] = pages.get(vp) ?? R(page, 0).slice(2), [, , vw, vh] = R(vp, 0);
      if (cover) keys = keys.map((k) => coverKey(k, [vw, vh], [pw, ph], coverTop));
      keys.forEach((k, i) => {
        if (!(k.cx >= 0 && k.cx <= pw && k.cy >= 0 && k.cy <= ph)) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} looks at ${k.cx},${k.cy}, outside the ${pw}x${ph} page`);
      });
      pages.set(vp, [pw, ph]);
      shots.set(vp, [...(shots.get(vp) ?? []), { t, keys, box: R(vp, 0) }]);
      const at = (k) => Object.fromEntries(CAM.map((p) => [`--${p}`, k[p] ?? 0])); // a missing value is 0, never inherited
      vp.style.setProperty("--vw", vw);
      vp.style.setProperty("--vh", vh);
      for (const [p, v] of Object.entries(at(keys[0]))) vp.style.setProperty(p, v);
      keys.slice(1).forEach((b, i) => {
        const a = keys[i];
        if (CAM.every((p) => (a[p] ?? 0) === (b[p] ?? 0))) return; // a hold
        tl.fromTo(vp, at(a), { ...at(b), duration: b.t - a.t, ease: ease.inOut, immediateRender: false }, t + a.t);
      });
    }

    // The key moved the least so a flat page covers the viewport: z at least the cover zoom, then (cx, cy) clamped so
    // no page edge comes inside. The point looked at sits at the viewport centre plus (ox, oy).
    // An overhang on every side absorbs tilt: 3% flat (rail-tilt feed showed a corner at ry -2) plus 0.6% per degree
    // of the key's steepest angle, since a tilted page swings its far corners in.
    // shortcut: the in-between frames of a segment are not checked (z and cx mix linearly, their product does not);
    // raise the pad if a still shows a sliver of page edge.
    function coverKey(k, [vw, vh], [pw, ph], top = 0) {
      const pad = 0.03 + 0.006 * Math.max(...["rx", "ry", "rz"].map((a) => Math.abs(k[a] ?? 0)));
      const mx = vw * pad, my = vh * pad, ox = k.ox ?? 0, oy = k.oy ?? 0;
      const z = Math.max(k.z, (vw + 2 * mx) / pw, (vh - top + 2 * my) / ph);
      const clamp = (c, lo, hi) => Math.min(Math.max(c, lo), hi);
      return { ...k, z, cx: clamp(k.cx, (vw / 2 + ox + mx) / z, pw - (vw / 2 - ox + mx) / z), cy: clamp(k.cy, (vh / 2 + oy - top + my) / z, ph - (vh / 2 - oy + my) / z) };
    }

    // Where page point (px, py) shows in root pixels at time s, flat: tilt is ignored, keys are flat once the voice reads.
    function onScreen(vp, s, px, py) {
      const all = shots.get(vp), { t, keys, box } = all.filter((c) => c.t <= s).at(-1) ?? all[0];
      const i = keys.findIndex((k) => k.t > s - t), a = keys[Math.max(i < 0 ? keys.length - 1 : i - 1, 0)], b = i > 0 ? keys[i] : a;
      const p = b === a ? 0 : ease.inOut((s - t - a.t) / (b.t - a.t)), at = (n, d = 0) => (a[n] ?? d) + ((b[n] ?? d) - (a[n] ?? d)) * p;
      const z = at("z", 1);
      return [box[0] + box[2] / 2 + at("ox") + (px - at("cx")) * z, box[1] + box[3] / 2 + at("oy") + (py - at("cy")) * z];
    }

    // Spotlight: everything outside rect ([x, y, w, h] in page pixels) darkens, holds for d and lifts.
    // The dim lives in the page layer, so it pans, zooms and tilts with the camera; call cam on the viewport first.
    function dim(t, viewport, rect, d, { fadeIn = 0.3, fadeOut = 0.3 } = {}) {
      const vp = el(viewport);
      if (!pages.has(vp)) throw new Error(`showhowKit: dim ${viewport}: call cam on it first`);
      const [pw, ph] = pages.get(vp), [x, y, w, h] = rect;
      if (!(x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= pw && y + h <= ph)) throw new Error(`showhowKit: dim rect ${rect} on ${viewport} is outside the ${pw}x${ph} page`);
      // The lit region must show while it holds: never under a [data-keep-clear] element of the root (a recipe's rail and
      // its scrim, KEEP_CLEAR_PAD larger) or the caption plate's band, at any tenth of a second of the hold.
      const [fw, fh] = canvas(), bottom = fh - karaBottom(fw, fh), plate = KARA_TWO_LINES[fh > fw ? "tall" : "wide"];
      const clear = [...el(o.root).querySelectorAll("[data-keep-clear]")].filter((n) => !n.classList.contains("sh-karaoke"))
        .map((n) => [n.id ? `#${n.id}` : `.${n.className}`, R(n, KEEP_CLEAR_PAD)]).concat([["the caption plate", [0, bottom - plate, fw, plate]]]);
      const steps = Math.max(1, Math.ceil(d * 10));
      for (let j = 0; j <= steps; j++) {
        const s = t + fadeIn + (d * j) / steps, [x0, y0] = onScreen(vp, s, x, y), [x1, y1] = onScreen(vp, s, x + w, y + h);
        for (const [name, [bx, by, bw, bh]] of clear)
          if (x0 < bx + bw && x1 > bx && y0 < by + bh && y1 > by)
            throw new Error(`showhowKit: dim rect ${rect} on ${viewport} shows under ${name} at ${s.toFixed(1)}s (${Math.round(y0)}-${Math.round(y1)}px down); raise z or move cy so it lands clear`);
      }
      const e = document.createElement("div");
      e.className = "sh-dim";
      e.setAttribute("data-layout-ignore", "");
      place(e, x, y, w, h);
      vp.querySelector(".sh-cam-page").appendChild(e);
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: fadeIn, ease: ease.expo, immediateRender: false }, t);
      tl.fromTo(e, { opacity: 1 }, { opacity: 0, duration: fadeOut, ease: "power2.in", immediateRender: false }, t + fadeIn + d);
    }

    // The safe zone of a frame taller than wide, where the platforms' own controls cover the picture; square and landscape
    // have none. The one home of these numbers (design-floor.md names the check).
    // Vertical (9:16): the area `hyperframes check` warns outside of (outside_safe_zone), its TikTok, Reels and Shorts areas
    // together, in 1080x1920 pixels: 288-1248 down, 120-888 across, the right edge at 780 below 840 down (TikTok's rail).
    // HyperFrames publishes it (types/vertical.md) and it is the same from 0.9.86 to the pinned version.
    // Feed (4:5), which HyperFrames does not check: the skill's own margins as shares of the frame (no platform page
    // confirmed them).
    const VERTICAL = { top: 288, bottom: 1248, left: 120, right: 888, railFrom: 840, railRight: 780 };
    const SAFE = { top: 0.14, bottom: 0.35, side: 0.06 };
    const grid = (v) => Math.round(v / 4) * 4;
    // The frame's size: the root's data-width and data-height (the wrapper sets them per format), else its laid-out box. An
    // index.html root is not laid out at the frame's size while scripts run (it is static, inside the body's margin).
    function canvas() {
      const r = el(o.root), w = Number(r.getAttribute?.("data-width")), h = Number(r.getAttribute?.("data-height"));
      return w && h ? [w, h] : R(o.root, 0).slice(2);
    }
    // [left, top, right, bottom, rail] in root pixels, rail [from y, right edge below it] or null; null when not tall.
    function zone(w, h) {
      if (!(h > w)) return null;
      if (Math.abs(w / h - 9 / 16) < 0.01) {
        const x = (v) => (v * w) / 1080, y = (v) => (v * h) / 1920, V = VERTICAL;
        return [x(V.left), y(V.top), x(V.right), y(V.bottom), [y(V.railFrom), x(V.railRight)]];
      }
      return [grid(w * SAFE.side), grid(h * SAFE.top), w - grid(w * SAFE.side), h - grid(h * SAFE.bottom), null];
    }
    // Once the scene's script has run (a microtask, so recipes have laid out their format first): every data-keep-clear
    // element of the root must rest inside the safe zone, or this throws naming it and `hyperframes check` fails. Boxes are
    // rendered boxes (getBoundingClientRect, as the cast's geometry measures), in root pixels, so an <svg> or a fixed
    // element measures as drawn.
    // shortcut: it checks where each element is laid out when the scene is built, not an element that enters later from
    // elsewhere or moves (a transform tween); check the stills of each format for those.
    // The render can keep a root in page flow while its script runs, and document.fonts.ready does not wait for the
    // runtime (it resolves at once when no font is loading): index.html's root is then as tall as every scene stacked, and
    // a scene's host sits 8px (the body's margin) or a whole frame from its content. So a static root is measured placed
    // as the runtime places it: absolute, at the frame's corner and size.
    function placed(root, w, h, fn) {
      if (!w || !h || getComputedStyle(root).position !== "static") return fn();
      const style = root.getAttribute("style");
      for (const [p, v] of [["position", "absolute"], ["left", "0"], ["top", "0"], ["width", `${w}px`], ["height", `${h}px`]]) root.style.setProperty(p, v, "important");
      try { return fn(); } finally { style === null ? root.removeAttribute("style") : root.setAttribute("style", style); }
    }
    function safeZone() {
      const root = el(o.root);
      // the frame's size before the laid-out box: a static root is as tall as its content (0 with neither: no check)
      const w = Number(root.getAttribute?.("data-width")) || root.offsetWidth || 0, h = Number(root.getAttribute?.("data-height")) || root.offsetHeight || 0;
      shown(root, () => placed(root, w, h, () => {
        const f = root.getBoundingClientRect();
        if (!zone(w, h) || !f.width) return; // landscape, square, or a root with no size yet: nothing to check
        const k = f.width / w, [l, t, r, b, rail] = zone(w, h);
        // Only elements whose composition has registered its timeline: a scene laid out later by its own script (a recipe
        // that sets its format shape once its image decodes) is checked by its own kit, after that.
        // shortcut: a composition that registers its timeline in a later task than its kit is not checked; check it if one does.
        const ready = (n) => {
          const c = n.closest?.("[data-composition-id]");
          return !c || !window.__timelines || Object.hasOwn(window.__timelines, c.getAttribute("data-composition-id"));
        };
        for (const n of [...root.querySelectorAll("[data-keep-clear]")].filter(ready)) {
          // the karaoke layer spans the frame's width; its plates are what must stay clear
          for (const m of n.classList.contains("sh-karaoke") ? n.querySelectorAll(".sh-kara-cue") : [n]) {
            const q = shown(m, () => m.getBoundingClientRect());
            if (!q.width || !q.height) continue; // empty: covers nothing
            const [x, y, bw, bh] = [(q.left - f.left) / k, (q.top - f.top) / k, q.width / k, q.height / k].map(Math.round);
            const name = m.id ? `#${m.id}` : `${m.tagName?.toLowerCase() ?? ""}.${m.getAttribute?.("class") ?? m.className}`;
            const right = rail && y + bh > rail[0] ? rail[1] : r;
            if (x < l - 1 || y < t - 1 || x + bw > right + 1 || y + bh > b + 1) // a box rounds to whole pixels: 1px slack
              throw new Error(`showhowKit: ${name} rests outside the ${h / w > 1.5 ? "vertical" : "feed"} safe zone at ${x},${y} ${bw}x${bh}; keep it within ${l}-${right}px across and ${t}-${b}px down${rail ? ` (${rail[1]}px right edge below ${rail[0]}px down)` : ""}`);
          }
        }
      }));
    }
    queueMicrotask(safeZone);

    // Chips: placement only. mark = the logo chip top left, example = "Example data" top right, inside the safe zone
    // (SAFE on a frame taller than wide; 5% and 6% on landscape), on the 4px grid.
    const CHIPS = { mark: "left", example: "right" };
    function chip(sel, kind) {
      if (!Object.hasOwn(CHIPS, kind)) throw new Error(`showhowKit: chip kind ${kind}; use mark or example`);
      const e = el(sel);
      const [w, h] = canvas(), z = zone(w, h);
      e.classList.add("sh-chip", `sh-chip-${kind}`);
      const side = z ? (kind === "mark" ? z[0] : w - z[2]) : w * 0.05;
      Object.assign(e.style, { top: `${grid(z ? z[1] : h * 0.06)}px`, [CHIPS[kind]]: `${grid(side)}px` });
    }

    // Film grain: the element holds an SVG with one feTurbulence (see showhow-kit.css). Its seed steps once a frame
    // for d seconds from 0, one stepped tween, so the grain is a function of timeline time.
    function grain(sel, d, { fps = 30 } = {}) {
      const turb = el(sel).getElementsByTagName("feTurbulence")[0];
      if (!turb) throw new Error(`showhowKit: grain ${sel} has no feTurbulence inside`);
      if (!(d > 0)) throw new Error(`showhowKit: grain ${sel} needs a length d above 0`);
      const n = Math.round(d * fps);
      tl.fromTo(turb, { attr: { seed: 0 } }, { attr: { seed: n }, duration: d, ease: `steps(${n})`, immediateRender: false }, 0);
    }

    // Whip: the whole scene slides and blurs, it never fades. "in" arrives from 380px right in 0.3s; "out" leaves
    // 380px left in 0.23s, so call it 0.23s before the scene ends and start the next scene's "in" on that end.
    const WHIP = { in: [380, 0, 0.3, ease.whipIn], out: [0, -380, 0.23, ease.in] };
    function whip(t, sel, dir) {
      if (!Object.hasOwn(WHIP, dir)) throw new Error(`showhowKit: whip direction ${dir}; use in or out`);
      const e = el(sel), [x0, x1, d, ez] = WHIP[dir], blur = (x) => `blur(${x ? 22 : 0}px)`;
      tl.fromTo(e, { x: x0, filter: blur(x0) }, { x: x1, filter: blur(x1), duration: d, ease: ez, immediateRender: false }, t);
    }

    // Slam: the hero number drops from 2.6x to 0.96x in 0.23s and lands at t (put t on its spoken word), then springs
    // to rest; a near-black scrim drops with it to 82% and stays, so the dimmed page shows faintly through, an accent
    // ring pulses out from the number and the frame shakes for 5 frames. The video's one visible spring. el sits in a
    // full-frame layer that starts at the root's top left; the kit adds the scrim and the ring to that layer, under el.
    // Hide el in CSS (opacity 0). An optional sub-label inside el takes class sh-slam-sub. el's colour and the
    // sub-label's must hold 4.5:1 over the scrim with a white or a black page under it, or slam throws.
    const SLAM_SCRIM = 0.82;
    function slam(t, sel) {
      const [x, y, w, h] = R(sel, 0), e = el(sel), layer = e.parentElement, [fw, fh] = canvas();
      if (!(t >= 0.25)) throw new Error(`showhowKit: slam ${sel} at ${t}s; the drop starts 0.23s before the impact, so t must be 0.25 or later`);
      const sub = e.querySelector(".sh-slam-sub"), [rx, ry, rw, rh] = sub ? R(sub.previousElementSibling || e, 0) : [x, y, w, h];
      e.insertAdjacentHTML("beforebegin", `<div class="sh-slam-scrim" data-layout-ignore></div><svg class="sh-slam-ring" data-layout-ignore><circle cx="${rx + rw / 2}" cy="${ry + rh / 2}" r="80" /></svg>`);
      const ring = e.previousElementSibling, scrim = ring.previousElementSibling, t0 = t - 0.23;
      const under = getComputedStyle(scrim).backgroundColor;
      for (const n of sub ? [e, sub] : [e]) {
        const c = getComputedStyle(n).color, r = onScrim(c, under, SLAM_SCRIM);
        if (!(r >= 4.5)) throw new Error(`showhowKit: slam ${sel}: text ${c} is ${r.toFixed(2)}:1 over the scrim, under 4.5:1`);
      }
      tl.fromTo(scrim, { opacity: 0 }, { opacity: SLAM_SCRIM, duration: 0.23, ease: ease.in, immediateRender: false }, t0);
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: 1 / 30, ease: "none", immediateRender: false }, t0);
      tl.fromTo(e, { scale: 2.6 }, { scale: 0.96, duration: 0.23, ease: ease.in, immediateRender: false }, t0);
      tl.fromTo(e, { scale: 0.96 }, { scale: 1, duration: 1, ease: spring(14, 260, 1), immediateRender: false }, t);
      tl.fromTo(ring.querySelector("circle"), { attr: { r: 80, "stroke-width": 10 } },
        { attr: { r: 0.47 * Math.max(fw, fh), "stroke-width": 1.5 }, duration: 0.53, ease: bez(0.2, 0.9, 0.3, 1), immediateRender: false }, t);
      tl.fromTo(ring, { opacity: 1 }, { opacity: 0, duration: 0.53, ease: "none", immediateRender: false }, t);
      // A decaying shake in discrete frame steps, scaled to the frame width (16px at 1920).
      const steps = [1, -0.449, 0.202, -0.091, 0.041];
      tl.fromTo(layer, { y: 0 }, { y: (16 * fw) / 1920, duration: 5 / 30, ease: (p) => steps[Math.floor(p * 5)] ?? 0, immediateRender: false }, t);
    }

    // Props (scripts/prop.py): switch a placed prop to one of its states at t, a short cross-fade from the state it shows
    // then: the state of the latest kit.state on it before t in timeline time, else its data-state, whatever order the
    // calls are written in. Throws when the prop would show under a data-keep-clear element visible then, by the cast's
    // geometry: load assets/kit/showhow-cast.js in the scene too.
    const switches = new Map(); // prop element -> [{ t, name }]
    function state(t, sel, name, { dur = 0.2 } = {}) {
      const e = el(sel), all = (e.getAttribute("data-states") || "").split(" ").filter(Boolean);
      if (!all.includes(name)) throw new Error(`showhowKit: state ${sel}: "${name}" is not one of its states (${all.join(", ") || "none; run prop.py inject"})`);
      if (!window.showhowCast?.covers) throw new Error(`showhowKit: state ${sel}: load assets/kit/showhow-cast.js in the scene, whose geometry checks data-keep-clear`);
      const under = window.showhowCast.covers(e, t, t + dur);
      if (under) throw new Error(`showhowKit: state ${sel} at ${t}s would show the prop under ${under} (data-keep-clear); move the prop or the label`);
      const calls = switches.get(e) || switches.set(e, []).get(e);
      calls.push({ t, name });
      // a function, so GSAP reads it at the first render, once every call is written
      const from = () => calls.filter((c) => c.t < t).reduce((a, c) => (a && a.t > c.t ? a : c), null)?.name ?? e.getAttribute("data-state") ?? all[0];
      for (const s of all) {
        tl.fromTo(el(`#${e.id}-state-${s}`), { opacity: () => (s === from() ? 1 : 0) }, { opacity: s === name ? 1 : 0, duration: dur, ease: "none", immediateRender: false }, t);
      }
    }

    // A damped spring (mass 1) as a closed-form ease over a tween of T seconds; never back or elastic, which change the curve.
    // Underdamped only (damping under 2 * sqrt(stiffness)): that is the form with a visible overshoot.
    function spring(damping, stiffness, T) {
      const w = Math.sqrt(stiffness), z = damping / (2 * w), wd = w * Math.sqrt(1 - z * z);
      if (!(stiffness > 0 && damping > 0 && z < 1 && T > 0)) throw new Error(`showhowKit: spring(${damping}, ${stiffness}, ${T}) needs stiffness, damping and T above 0 and damping under 2 * sqrt(stiffness)`);
      return (p) => (p >= 1 ? 1 : 1 - Math.exp(-z * w * p * T) * (Math.cos(wd * p * T) + ((z * w) / wd) * Math.sin(wd * p * T)));
    }

    // Grey-to-ink karaoke captions, for promo and update (step-3-compose.md, "Caption style"). sel is an empty caption
    // layer inside the root; cues are { start, end, text } in seconds from t, "\n" at a two-line cue's break, in time
    // order. One cue shows at a time on a paper plate; every word is visible from the cue's start in grey and turns
    // ink in reading order across the first 70% of the cue (evenly per word: the cue has no word times).
    const KARAOKE_SPAN = 0.7;
    // The plate's bottom offset (landscape 80px; taller than wide, on the safe zone's bottom line) and two lines of
    // .sh-kara-cue in showhow-kit.css (test_video_gates.py checks both against the G-still crop). dim keeps clear of that band.
    const karaBottom = (w, h) => { const z = zone(w, h); return z ? grid(h - z[3]) : 80; };
    const KARA_TWO_LINES = { wide: 144, tall: 102 };
    const KEEP_CLEAR_PAD = 48; // about the scrim's fade beyond a recipe's rail
    function karaoke(t, sel, cues) {
      const layer = el(sel);
      cues.forEach((c, i) => {
        if (!(c.end - c.start >= 0.3 && c.start >= (i ? cues[i - 1].end : 0))) throw new Error(`showhowKit: karaoke cue ${i + 1} (${c.start}-${c.end}s) must last 0.3s or more and start at or after the cue ahead of it ends`);
        // A third line lifts the plate into the content on feed and vertical (G-captions, video_gates.py).
        if (c.text.split("\n").length > 2) throw new Error(`showhowKit: karaoke cue ${i + 1} has ${c.text.split("\n").length} lines; split it, 2 at most`);
      });
      const [w, h] = canvas(), tall = h > w;
      // Landscape: 80px from the bottom. Taller than wide: the bottom edge at 35% up, the lowest the safe zone allows.
      // The plate floats over the scene, a full-bleed screen included; recipes keep their text and focus above it.
      layer.classList.add("sh-karaoke");
      layer.classList.toggle("sh-karaoke-tall", tall);
      layer.setAttribute("data-keep-clear", "");
      layer.style.bottom = `${karaBottom(w, h)}px`;
      // vertical: the plates centre between the left edge and the rail on the right, where `hyperframes check` wants them
      const z = zone(w, h);
      if (z?.[4]) Object.assign(layer.style, { left: `${z[0]}px`, right: `${w - z[4][1]}px` });
      const groups = cues.map((c) => {
        const p = document.createElement("p");
        p.className = "sh-kara-cue";
        const spans = [];
        c.text.split("\n").forEach((line, li) => {
          if (li) p.appendChild(document.createElement("br"));
          line.trim().split(/\s+/).filter(Boolean).forEach((word, wi) => {
            if (wi) p.appendChild(document.createTextNode(" "));
            const s = document.createElement("span");
            s.textContent = word;
            spans.push(p.appendChild(s));
          });
        });
        layer.appendChild(p);
        return [c, p, spans];
      });
      if (!groups.length) return;
      const cs = getComputedStyle(groups[0][1]), ink = cs.color, gr = grey(ink, cs.backgroundColor);
      layer.style.setProperty("--sh-kara-grey", gr);
      for (const [c, p, spans] of groups) {
        const a = t + c.start, b = t + c.end, slot = (KARAOKE_SPAN * (c.end - c.start)) / spans.length;
        tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "none", immediateRender: false }, a);
        tl.fromTo(p, { opacity: 1 }, { opacity: 0, duration: 0.1, ease: "power2.in", immediateRender: false }, b - 0.1);
        spans.forEach((s, i) => {
          tl.fromTo(s, { color: gr }, { color: ink, duration: Math.min(slot, 0.2), ease: "none", immediateRender: false }, a + i * slot);
        });
      }
    }

    // The lightest mix of ink into the plate whose text still has 4.5:1 on the plate (WCAG, design-floor.md), as rgb().
    // Takes computed colours: rgb()/rgba() or color(srgb ...). Throws when the ink itself fails, or the plate is see-through.
    function grey(ink, plate) {
      const [i, ia] = rgb(ink), [p, pa] = rgb(plate);
      if (ia < 1 || pa < 1) throw new Error(`showhowKit: karaoke needs an opaque plate and ink, got ${plate} and ${ink}`);
      const ratio = (a) => contrast(a, p);
      if (!(ratio(i) >= 4.5)) throw new Error(`showhowKit: karaoke ink ${ink} is ${ratio(i).toFixed(2)}:1 on its plate ${plate}, under 4.5:1`);
      for (let k = 0; k <= 100; k++) {
        const m = p.map((v, j) => Math.round(v + ((i[j] - v) * k) / 100));
        if (ratio(m) >= 4.5) return `rgb(${m.join(", ")})`;
      }
    }

    // The worst contrast of opaque text over a scrim of colour `scrim` at `alpha`, with a white or a black page under it.
    function onScrim(text, scrim, alpha) {
      const [t, ta] = rgb(text), [s] = rgb(scrim);
      if (ta < 1) throw new Error(`showhowKit: text over a scrim needs an opaque colour, got ${text}`);
      return Math.min(...[0, 255].map((page) => contrast(t, s.map((v) => v * alpha + page * (1 - alpha)))));
    }
    // Computed colours, rgb()/rgba() or color(srgb ...), as [[r, g, b], alpha]; WCAG contrast of two [r, g, b].
    function rgb(c) {
      const n = c.match(/[\d.]+/g).map(Number), f = c.startsWith("color(") ? 255 : 1;
      return [n.slice(0, 3).map((v) => v * f), n[3] ?? 1];
    }
    function contrast(a, b) {
      const lum = (c) => c.map((v) => v / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, k) => s + v * [0.2126, 0.7152, 0.0722][k], 0);
      const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m);
      return (x + 0.05) / (y + 0.05);
    }

    return { R, ring, move, ripple, counter, draw, words, count, bar, morph, along, rise, cam, dim, chip, grain, whip, slam, karaoke, state, grey, spring, bez, ease };
  };
})();
