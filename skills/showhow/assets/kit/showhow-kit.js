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
//   kit.dim(1.7, "#vp", [659, 125, 185, 154], 5);    // spotlight: outside the page rect darkens 0.3s, holds 5s, lifts
//   kit.chip("#mark", "mark");                       // logo chip top left; "example" = the Example data chip top right
//   kit.grain("#grain", 10);                         // seeded film grain, stepped each frame for 10s
//   kit.ease.expo, kit.ease.inOut, kit.bez(x1, y1, x2, y2)  // the entrance and camera eases, any cubic-bezier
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
      // A scene that starts later sits in a host HyperFrames hides with display:none while the kit builds;
      // show those ancestors for the measurement only, or every target there has no size.
      const undo = [];
      for (let n = el(sel); n && n.nodeType === 1; n = n.parentElement)
        if (getComputedStyle(n).display === "none") {
          undo.push([n, n.style.getPropertyValue("display"), n.style.getPropertyPriority("display")]);
          n.style.setProperty("display", "block", "important");
        }
      try { return box(sel, p); } finally { for (const [n, v, pr] of undo) n.style.setProperty("display", v, pr); }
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
    function rise(t, sels, { gap = 0.15, dy = 24, duration = 0.33 } = {}) {
      sels.forEach((sel, i) => {
        tl.fromTo(el(sel), { y: dy, opacity: 0 }, { y: 0, opacity: 1, duration, ease: "power3.out", immediateRender: false }, t + i * gap);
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
    const ease = { expo: bez(0.16, 1, 0.3, 1), inOut: bez(0.65, 0, 0.35, 1) };

    // Page camera: the camera's 8 numbers are CSS custom properties on the viewport, and showhow-kit.css turns them
    // into zoom (re-rasterised, so text stays sharp) plus translate and tilt about the point looked at.
    const CAM = ["cx", "cy", "z", "rx", "ry", "rz", "ox", "oy"];
    const pages = new Map();
    function cam(t, viewport, keys) {
      const vp = el(viewport);
      const page = vp.querySelector(".sh-cam-page");
      if (!page) throw new Error(`showhowKit: cam ${viewport} has no .sh-cam-page inside`);
      if (!keys.length) throw new Error(`showhowKit: cam ${viewport} needs at least one key`);
      keys.forEach((k, i) => {
        if (!(k.t >= (i ? keys[i - 1].t : 0))) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} (t ${k.t}) is before the key ahead of it; keys go in time order from 0`);
        if (!(k.z > 0)) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} needs a zoom z above 0`);
      });
      // Measured before the keys set --z (kit.css starts it at 1), so the sizes are page pixels.
      const [, , pw, ph] = R(page, 0), [, , vw, vh] = R(vp, 0);
      keys.forEach((k, i) => {
        if (!(k.cx >= 0 && k.cx <= pw && k.cy >= 0 && k.cy <= ph)) throw new Error(`showhowKit: cam ${viewport} key ${i + 1} looks at ${k.cx},${k.cy}, outside the ${pw}x${ph} page`);
      });
      pages.set(vp, [pw, ph]);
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

    // Spotlight: everything outside rect ([x, y, w, h] in page pixels) darkens, holds for d and lifts.
    // The dim lives in the page layer, so it pans, zooms and tilts with the camera; call cam on the viewport first.
    function dim(t, viewport, rect, d, { fadeIn = 0.3, fadeOut = 0.3 } = {}) {
      const vp = el(viewport);
      if (!pages.has(vp)) throw new Error(`showhowKit: dim ${viewport}: call cam on it first`);
      const [pw, ph] = pages.get(vp), [x, y, w, h] = rect;
      if (!(x >= 0 && y >= 0 && w > 0 && h > 0 && x + w <= pw && y + h <= ph)) throw new Error(`showhowKit: dim rect ${rect} on ${viewport} is outside the ${pw}x${ph} page`);
      const e = document.createElement("div");
      e.className = "sh-dim";
      e.setAttribute("data-layout-ignore", "");
      place(e, x, y, w, h);
      vp.querySelector(".sh-cam-page").appendChild(e);
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: fadeIn, ease: ease.expo, immediateRender: false }, t);
      tl.fromTo(e, { opacity: 1 }, { opacity: 0, duration: fadeOut, ease: "power2.in", immediateRender: false }, t + fadeIn + d);
    }

    // Chips: placement only. mark = the logo chip top left, example = "Example data" top right, inside the safe zone
    // (sides 6% and top 14% on a frame taller than wide, design-floor.md; 5% and 6% on landscape), on the 4px grid.
    const CHIPS = { mark: "left", example: "right" };
    function chip(sel, kind) {
      if (!Object.hasOwn(CHIPS, kind)) throw new Error(`showhowKit: chip kind ${kind}; use mark or example`);
      const e = el(sel);
      const [, , w, h] = R(o.root, 0), tall = h > w, g = (v) => Math.round(v / 4) * 4;
      e.classList.add("sh-chip", `sh-chip-${kind}`);
      Object.assign(e.style, { top: `${g(h * (tall ? 0.14 : 0.06))}px`, [CHIPS[kind]]: `${g(w * (tall ? 0.06 : 0.05))}px` });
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

    return { R, ring, move, ripple, counter, draw, words, count, bar, morph, along, rise, cam, dim, chip, grain, bez, ease };
  };
})();
