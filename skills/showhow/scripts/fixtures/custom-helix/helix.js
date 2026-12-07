// A custom scene3d module (references/3d-scenes.md, "Custom"): a DNA double helix, Params.turns turns of
// Params.pairs base pairs each. Only geometry and motion live here; light, camera, materials and edges come from the scaffold.
// It lives in the composition folder, so it imports the staged scaffold by its path there.
import { THREE, part, toonMaterial, hull, ease, lerp, clamp01, theme, tint } from "./assets/scene3d/scene3d.js";

const RADIUS = 1.6, PITCH = 5.2; // world units: helix radius and length per turn

export async function buildHelix(stage, P) {
  const turns = Number(P.turns), pairs = Number(P.pairs);
  if (!(turns > 0 && pairs > 0)) throw new Error("helix: Params.turns and Params.pairs must be positive numbers");
  const length = turns * PITCH, n = Math.round(turns * pairs);
  // Strand point at u in [0, 1]; phase pi puts the second strand opposite the first.
  const at = (u, phase, out = new THREE.Vector3()) => {
    const a = 2 * Math.PI * turns * u + phase;
    return out.set((u - 0.5) * length, RADIUS * Math.cos(a), RADIUS * Math.sin(a));
  };

  const tilt = new THREE.Group(), spin = new THREE.Group();
  tilt.rotation.set(0, -0.42, 0.12); // a three-quarter view, so the depth of the coil reads
  tilt.add(spin);
  stage.scene.add(tilt);

  // Backbones: smooth tubes outlined by the silhouette hull only (crease edges would draw the open ends' rings
  // before the draw-on reaches them), with a bead at the start and one riding the drawing tip, so no open end shows.
  const SEG = 48 * turns, SIDES = 16;
  const bead = new THREE.SphereGeometry(0.26, 24, 16);
  const beadPart = () => part(bead, stage, { color: tint(theme.paper, theme.ink, 0.18), silhouette: { thickness: 0.035 } });
  const strands = [0, Math.PI].map((phase, s) => {
    const curve = new THREE.Curve();
    curve.getPoint = (u, out) => at(u, phase, out);
    const geo = new THREE.TubeGeometry(curve, SEG, 0.2, SIDES, false);
    spin.add(new THREE.Mesh(geo, toonMaterial(tint(theme.paper, theme.ink, s ? 0.42 : 0.62))), hull(geo, { thickness: 0.035 }));
    const start = beadPart(), tip = beadPart();
    at(0, phase, start.position);
    spin.add(start, tip);
    return { geo, tip, phase };
  });

  // Base pairs: two half rungs from each strand to the axis, accent and a light accent tint, with a phosphate bead at each end.
  const half = new THREE.CylinderGeometry(0.17, 0.17, 1, 16).translate(0, 0.5, 0);
  const rungs = [];
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n;
    const rung = new THREE.Group();
    rung.position.x = (u - 0.5) * length;
    rung.rotation.x = 2 * Math.PI * turns * u;
    const halves = [1, -1].map((side, k) => {
      const h = part(half, stage, { color: k ? tint(theme.paper, theme.accent, 0.45) : theme.accent });
      h.position.y = side * RADIUS;
      h.rotation.z = side > 0 ? Math.PI : 0; // both point at the axis
      const b = beadPart();
      b.position.y = side * RADIUS;
      const mid = new THREE.Object3D(); // a label anchor halfway along the half rung
      mid.position.y = 0.5;
      h.add(mid);
      rung.add(h, b);
      return { h, b, mid };
    });
    spin.add(rung);
    rungs.push({ rung, u, halves });
  }

  await stage.renderer.compileAsync(stage.scene, stage.camera);

  const draw = (t) => clamp01((t - 0.3) / 2.6); // strands draw on left to right over 0.3-2.9s
  return {
    group: tilt,
    backbone: rungs[Math.floor(n * 0.22)].halves[0].b,
    pair: rungs[Math.floor(n * 0.6)].halves[0].mid,
    render(t) {
      const k = ease(draw(t));
      for (const { geo, tip, phase } of strands) {
        const segs = Math.round(k * SEG);
        geo.setDrawRange(0, segs * SIDES * 6);
        at(segs / SEG, phase, tip.position);
      }
      for (const { u, halves } of rungs) {
        // Each pair grows from its strands toward the axis once the strand has passed it; never from zero.
        const g = ease((k - u) / 0.12);
        for (const { h, b } of halves) {
          h.visible = b.visible = k >= u;
          h.scale.y = lerp(0.2, 1, g) * (RADIUS - 0.04);
        }
      }
      spin.rotation.x = -0.32 * t; // the coil turns about its axis, a closed form of t
      stage.camera.zoom = lerp(0.9, 1, ease(t / 3));
      stage.camera.updateProjectionMatrix();
      stage.draw();
    },
  };
}
