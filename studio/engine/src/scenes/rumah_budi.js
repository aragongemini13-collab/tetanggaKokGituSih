// "Tetangga Kok Gitu Sih?!" home set: Budi's house (left) and Pak Agus's house (right), side by side in a simple
// housing complex. Carport, low iron fence, dividing wall, Pak Agus's laundry line, complex road, power pole.
// params.carport: mobil | motor_agus | kosong (what stands in Budi's carport); params.mobil: car colour; params.sopir: who drives (kosong, pak_agus, budi, rani).
// events: mobil_pergi (car drives off to the right), mobil_datang (car rolls in), gedor (Budi's gate shakes),
//         mata_merah (two red eyes glow in Pak Agus's window), lampu (porch lights on), kilau (car sparkles)
import * as THREE from 'three';
import {box, cyl, sign, paintTex, toon, ground, rng} from '../kit.js';
import * as P from '../props.js';
import {skyLight, clouds, nightSky} from './common.js';
import {atmos, lightWeather, cat, jemuran, kabel} from './atmos.js';
import {carWithDriver} from './mobil.js';

const CAR = {putih: '#f2f0e6', merah: '#c8463a', biru: '#2f6db3', silver: '#b9bec4', hitam: '#2b2b2e'};

export function build(ctx) {
  const {ox, params, G, since} = ctx;
  const night = params.time === 'malam';
  const add = (o, x, y, z, ry = 0) => { o.position.set(ox + x, y, z); o.rotation.y = ry; G.add(o); return o; };
  const r = rng(5101);
  G.add(ground(160, 120, '#86b26c', {x: ox, z: -20, seed: 5102, repeat: 12}));
  const asph = paintTex('#64666c', {seed: 5103}); asph.repeat.set(12, 1);
  const road = new THREE.Mesh(new THREE.BoxGeometry(120, 0.1, 6), toon('#ffffff', asph)); road.position.set(ox, 0, 6.2); road.receiveShadow = true; G.add(road);
  add(box(120, 0.16, 0.9, '#d9d4c6', {thick: 0.004, edges: false}), 0, 0.08, 2.8);   // curb / gutter edge
  // yards: paving for Budi (carport), grass + paving for Pak Agus
  add(box(7.4, 0.06, 5.4, '#c9c2b4', {thick: 0.003, edges: false}), -4.6, 0.03, -0.3);
  add(box(7.0, 0.06, 5.4, '#bdb6a6', {thick: 0.003, edges: false}), 4.6, 0.03, -0.3);

  // ---- two houses
  const house = (x, wall, roof, door, num) => {
    const h = new THREE.Group();
    h.add(box(7.2, 3.4, 5, wall, {y: 1.7, thick: 0.015}));
    const rf = box(7.9, 0.28, 3.1, roof, {y: 3.75, z: 1.15, thick: 0.008}); rf.rotation.x = -0.32; h.add(rf);
    const rb = box(7.9, 0.28, 3.1, roof, {y: 3.75, z: -1.15, thick: 0.008}); rb.rotation.x = 0.32; h.add(rb);
    h.add(box(1.1, 2.1, 0.08, door, {x: 1.9, y: 1.05, z: 2.52, thick: 0.004}));
    h.add(box(0.08, 0.08, 0.06, '#e6c45a', {x: 2.3, y: 1.05, z: 2.58, thick: 0.002, edges: false}));
    for (const wx of [-1.6]) { h.add(box(1.8, 1.2, 0.06, '#2f4f6b', {x: wx, y: 1.7, z: 2.52, thick: 0.004})); h.add(box(2.0, 0.12, 0.2, '#ffffff', {x: wx, y: 1.05, z: 2.58, thick: 0.003})); }
    h.add(sign(num, 0.7, 0.3, {bg: '#2b2b2e', fg: '#fff6dc', w: 240, h: 100, font: 'bold 64px Arial'}).translateX(0.9).translateY(2.6).translateZ(2.56));
    h.position.set(ox + x, 0, -5.4); G.add(h); return h;
  };
  house(-4.6, '#f3e6c8', '#b4553a', '#6b4a36', 'No. 12');
  house(4.6, '#cfe0d6', '#4a5d8a', '#7a4f73', 'No. 14');

  // window lights (night) + Pak Agus's window with the red eyes
  const winGlow = new THREE.MeshBasicMaterial({color: '#ffd98a', toneMapped: false});
  const wB = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.1), winGlow); wB.position.set(ox - 6.2, 1.7, -2.85); G.add(wB);
  const wA = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.1), winGlow); wA.position.set(ox + 3.0, 1.7, -2.85); G.add(wA);
  const curtain = box(0.75, 1.1, 0.02, '#c4628c', {thick: 0.002, edges: false}); add(curtain, 3.45, 1.7, -2.82);
  const eyeMat = new THREE.MeshBasicMaterial({color: '#ff2a2a', toneMapped: false});
  const eyes = new THREE.Group(); for (const ex of [-0.12, 0.12]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), eyeMat); e.scale.set(1.4, 0.7, 0.5); e.position.x = ex; eyes.add(e); }
  add(eyes, 2.75, 1.85, -2.78); eyes.visible = false;

  // carport canopy over Budi's paving
  for (const px of [-8.0, -4.2]) add(cyl(0.06, 0.06, 2.6, '#3a3a40', {y: 1.3, seg: 8, thick: 0.004}), px, 0, 1.6);
  const canopy = box(4.3, 0.1, 5.2, '#7fa7c9', {thick: 0.004}); add(canopy, -6.1, 2.65, -0.9);

  // fences: low wall + bars; Budi's gate leaves stand open at both ends of the opening
  const fence = (x0, x1) => { const len = x1 - x0, f = new THREE.Group(); f.add(box(len, 0.45, 0.22, '#e8e2d2', {x: len / 2, y: 0.22, thick: 0.004})); for (let i = 0; i <= len / 0.22; i++) f.add(box(0.04, 0.9, 0.04, '#2b2b2e', {x: i * 0.22, y: 0.9, thick: 0, edges: false})); f.add(box(len, 0.05, 0.05, '#2b2b2e', {x: len / 2, y: 1.35, thick: 0, edges: false})); f.position.set(ox + x0, 0, 2.3); G.add(f); return f; };
  fence(-9.2, -8.4); fence(-1.3, 0); fence(0, 2.1); fence(3.4, 9.2);
  const gate = new THREE.Group(); G.add(gate);
  const leaf = (x, ry) => { const l = new THREE.Group(); l.add(box(1.6, 0.05, 0.05, '#2b2b2e', {x: 0.8, y: 1.3, thick: 0, edges: false}), box(1.6, 0.05, 0.05, '#2b2b2e', {x: 0.8, y: 0.2, thick: 0, edges: false})); for (let i = 0; i < 8; i++) l.add(box(0.035, 1.1, 0.035, '#2b2b2e', {x: 0.1 + i * 0.2, y: 0.75, thick: 0, edges: false})); l.position.set(ox + x, 0, 2.3); l.rotation.y = ry; gate.add(l); return l; };
  const gl = leaf(-8.4, -1.35), gr = leaf(-1.3, Math.PI + 1.35);
  add(box(0.3, 1.5, 0.3, '#e8e2d2', {y: 0.75, thick: 0.006}), -8.4, 0, 2.3); add(box(0.3, 1.5, 0.3, '#e8e2d2', {y: 0.75, thick: 0.006}), -1.3, 0, 2.3);
  // dividing wall between the two yards
  const bata = paintTex('#d9c3a0', {seed: 5108, stains: 14}); add(box(0.22, 1.25, 4.6, '#ffffff', {map: bata, y: 0.62, thick: 0.006}), 0, 0, -0.6); add(box(0.3, 0.08, 4.7, '#b4553a', {y: 1.28, thick: 0.004}), 0, 0, -0.6);

  // Budi's car (the star) and Pak Agus's old scooter
  const carport = params.carport || 'mobil';
  const M = carWithDriver(ctx, params.mobil || 'putih', params.sopir || 'kosong', {lights: night, seed: 5130}); const car = M.car; car.scale.setScalar(0.92);
  const CAR0 = new THREE.Vector3(ox - 6.1, 0.05, -0.6); car.position.copy(CAR0); car.rotation.y = -Math.PI / 2; G.add(car);
  const spark = []; for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.12, 0), new THREE.MeshBasicMaterial({color: '#fff6c0', toneMapped: false})); s.visible = false; G.add(s); spark.push(s); }
  const scoot = P.scooter('#8a6b4a', {plate: 'B 6969 AG'});
  if (carport === 'motor_agus') { scoot.position.set(ox - 6.1, 0.05, -0.2); scoot.rotation.y = -Math.PI / 2 + 0.3; }
  else { scoot.position.set(ox + 6.4, 0.05, 0.2); scoot.rotation.y = -Math.PI / 2 - 0.2; }
  G.add(scoot);
  car.visible = carport === 'mobil' || ctx.first('mobil_datang') !== null;
  if (carport === 'motor_agus') { add(box(0.9, 0.06, 0.6, '#6b4a36', {thick: 0.003}), -4.9, 0.4, -2.0); add(jemuran(1.8, 5141), -6.6, 0.03, -2.2); }   // his cart + laundry even here

  // Pak Agus's side: laundry line, plastic chairs, a cat
  const jm = jemuran(3.6, 5140); add(jm, 4.8, 0.03, -1.2);
  add(P.chair('#2f86d6'), 6.9, 0.03, 0.9, 0.4);
  const kucing = cat('#d98b3a'); add(kucing, 1.6, 0.05, 1.4);
  // porch lamps
  const lamps = []; for (const lx of [-2.7, 6.5]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.13, 8, 6), new THREE.MeshBasicMaterial({color: '#fff1c0', toneMapped: false})); add(l, lx, 2.55, -2.75); lamps.push(l); }
  // pots, power pole + wires, neighbours further away, trees
  for (let i = 0; i < 4; i++) add(cyl(0.18, 0.13, 0.3, '#b4553a', {y: 0.15, seg: 8, thick: 0.004}), -8.6 + i * 0.5 + (i > 1 ? 7.4 : 0), 0, -2.4);
  add(cyl(0.12, 0.14, 7.5, '#9a9a9a', {y: 3.75, seg: 8, thick: 0.004}), 0.4, 0, 3.2);
  kabel(G, ox, -11, 12, 3.2, 7);
  for (const nx of [-13.5, 13.5, -21, 21]) { const hh = new THREE.Group(); hh.add(box(7, 3.3, 5, ['#efe1d1', '#d8e4ea', '#f2f0e6', '#e6dcc4'][(nx > 0 ? 1 : 0) + (Math.abs(nx) > 15 ? 2 : 0)], {y: 1.65, thick: 0.012}), box(7.6, 0.3, 5.6, '#6b4a36', {y: 3.45, thick: 0.006})); hh.add(box(1.6, 1.1, 0.06, '#2f4f6b', {x: -1.3, y: 1.7, z: 2.52, thick: 0.004})); hh.position.set(ox + nx, 0, -5.4); G.add(hh); }
  for (let i = 0; i < 5; i++) add(P.tree(0.8 + r() * 0.3, 5150 + i), -26 + i * 13 + r() * 2, 0.05, -10 - r() * 3);
  clouds(G, ox, 4, 5160, {y: 40, z: -120, spread: 60, size: 7}); const ns = nightSky(G, ox, 5161); ns.set(night);
  const AT = atmos(G, ox, params.weather || 'cerah', {w: 40, d: 30, cz: 2, floodY: 0.2, floodW: 120, floodD: 14, since});

  const update = (t) => {
    AT.update(t); M.update(t); jm.userData.update && jm.userData.update(t);
    kucing.userData.tail.rotation.z = 0.6 + Math.sin(t * 3) * 0.3;
    // car: leaves (forward to the road, then right) or arrives (reverse of that)
    const go = since('mobil_pergi', t), come = since('mobil_datang', t);
    const path = (u) => {   // u 0 (carport) -> 1 (gone down the road)
      const a = Math.min(1, u / 0.45), b = Math.max(0, (u - 0.45) / 0.55);
      const z = CAR0.z + (6.2 - CAR0.z) * (a * a * (3 - 2 * a));
      return {x: CAR0.x + b * b * 30, z, ry: -Math.PI / 2 * (1 - Math.min(1, b * 3))};
    };
    let u = carport === 'mobil' ? 0 : 1;
    if (come !== null && (go === null || come > go)) u = Math.max(0, 1 - (t - come) / 2.6);
    else if (go !== null) u = Math.min(1, (t - go) / 2.2);
    const q = path(u); car.position.set(q.x, CAR0.y, q.z); car.rotation.y = q.ry; car.visible = u < 0.999;
    // gate rattles when someone bangs on it
    const gd = since('gedor', t); const shake = gd !== null && t - gd < 1.6 ? Math.sin((t - gd) * 40) * 0.08 * (1 - (t - gd) / 1.6) : 0;
    gl.rotation.y = -1.35 + shake; gr.rotation.y = Math.PI + 1.35 - shake;
    const ki = since('kilau', t); spark.forEach((s, i) => { const k = ki !== null ? (t - ki) : -1; s.visible = k >= 0 && k < 2.2 && car.visible; if (!s.visible) return; const ph = (k * 1.6 + i / 6) % 1; s.position.set(car.position.x + Math.cos(i * 2.1) * 1.0, 1.0 + Math.sin(i * 1.3) * 0.6 + 0.3, car.position.z + Math.sin(i * 2.1) * 1.8); s.scale.setScalar(Math.sin(ph * Math.PI) * 1.2 + 0.01); s.rotation.y = t * 3; });
    const lit = night || since('lampu', t) !== null; lamps.forEach((l) => { l.visible = lit; }); wB.visible = lit; wA.visible = lit;
    const me = since('mata_merah', t); eyes.visible = me !== null; if (me !== null) eyes.scale.setScalar(0.6 + 0.4 * Math.min(1, (t - me) / 0.4) + Math.sin(t * 5) * 0.05);
  };
  const focus = {
    luas: {p: [ox - 0.5, 4.0, 13.0], l: [ox - 0.5, 1.6, -1.0]},
    pagar: {p: [ox - 3.65, 1.6, 7.4], l: [ox - 3.65, 1.25, 3.9]},
    carport: {p: [ox - 2.6, 1.65, 4.9], l: [ox - 3.9, 1.15, 0.9]},
    teras: {p: [ox - 1.6, 1.65, 2.4], l: [ox - 2.5, 1.25, -1.4]},
    mobil: {p: [ox - 3.0, 1.45, 4.4], l: [ox - 5.6, 0.95, -0.2]},
    jendela: {p: [ox + 1.5, 2.3, 1.6], l: [ox + 3.0, 1.8, -2.8]},
    jalan: {p: [ox + 0.3, 1.8, 11.0], l: [ox - 0.5, 1.15, 5.5]},
  };
  return {focus, update, light: () => (night ? {preset: 'malam', pt: {c: '#ffd9a0', i: 8, pos: [ox - 2.7, 2.6, -1.5], d: 14}} : skyLight(params.time, lightWeather(params.weather || 'cerah'))),
    spots: {default: {x: ox - 3.0, z: 4.0, y: 0.05, w: 1.0, dimas: {x: ox - 4.0, z: 4.2}},
      pagar: {x: ox - 3.0, z: 4.0, y: 0.05, w: 1.0, dimas: {x: ox - 4.0, z: 4.2}},
      carport: {x: ox - 3.2, z: 1.1, y: 0.05, w: 1.0, dimas: {x: ox - 4.0, z: 1.4}},
      teras: {x: ox - 2.2, z: -1.5, y: 0.05, w: 0.9, dimas: {x: ox - 3.0, z: -1.3}},
      mobil: {x: ox - 4.0, z: 1.3, y: 0.05, w: 1.6, dimas: {x: ox - 4.4, z: 1.6}},
      jendela: {none: true},
      jalan: {x: ox - 0.5, z: 5.4, y: 0.05, w: 3.6, run: [1, 0, 0], dimas: {x: ox - 1.0, z: 5.6}},
      luas: {x: ox - 3.0, z: 4.0, y: 0.05, w: 2.8, dimas: {x: ox - 4.2, z: 4.2}}}};
}
