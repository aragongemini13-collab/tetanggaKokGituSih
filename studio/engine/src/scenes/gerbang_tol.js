// Toll gate plaza: wide asphalt, booths under a long canopy ("GERBANG TOL" + params.nama), boom barriers, a queue of
// cars behind. Budi's car (params.mobil) waits at the barrier with params.sopir at the wheel.
// events: mogok (car dies: smoke puffs, shake), palang_buka (barrier lifts), klakson (queue flashes headlights),
//         jalan (Budi's car drives through), derek (tow truck rolls in from the right)
import * as THREE from 'three';
import {toon, box, cyl, sign, paintTex, ground, rng} from '../kit.js';
import * as P from '../props.js';
import {skyLight, clouds, nightSky} from './common.js';
import {atmos, lightWeather} from './atmos.js';
import {carWithDriver} from './mobil.js';

export function build(ctx) {
  const {ox, params, G, since} = ctx;
  const night = params.time === 'malam';
  const add = (o, x, y, z, ry = 0) => { o.position.set(ox + x, y, z); o.rotation.y = ry; G.add(o); return o; };
  const r = rng(6401);
  G.add(ground(160, 140, '#7fae6a', {x: ox, z: -30, seed: 6402, repeat: 12}));
  const asph = paintTex('#5a5c62', {seed: 6403}); asph.repeat.set(4, 6);
  const road = new THREE.Mesh(new THREE.BoxGeometry(26, 0.1, 80), toon('#ffffff', asph)); road.position.set(ox, 0, -10); road.receiveShadow = true; G.add(road);
  // lanes run along z (cars drive toward -z). booths + islands at z = 0
  const lanes = [-6, -2, 2, 6];
  for (const lx of [-8, -4, 0, 4, 8]) { add(box(1.2, 0.3, 6, '#f2c12e', {thick: 0.006}), lx, 0.15, 0.5); add(box(1.0, 2.3, 1.4, '#e8e2d2', {thick: 0.01}), lx, 1.45, 0.5); add(box(0.9, 0.7, 0.05, '#9fd0e8', {thick: 0.003}), lx + 0.51, 1.8, 0.5, Math.PI / 2); }
  add(box(20, 0.6, 7, '#2f6db3', {thick: 0.01}), 0, 4.6, 0.5); for (const lx of [-8, -4, 0, 4, 8]) add(cyl(0.12, 0.12, 4.3, '#d9d4c6', {y: 2.15, seg: 8, thick: 0.004}), lx, 0, 3.6);
  add(sign('GERBANG TOL ' + String(params.nama || 'KOMPLEK RAYA').slice(0, 14).toUpperCase(), 12, 0.6, {bg: '#2f6db3', fg: '#fff6dc', w: 1600, h: 90, font: 'bold 64px Arial', border: false}), 0, 4.6, 4.02);
  const lamps = []; lanes.forEach((lx, i) => { const l = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 6), new THREE.MeshBasicMaterial({color: i === 1 ? '#ff3b30' : '#4cd964', toneMapped: false})); add(l, lx, 4.15, 4.05); lamps.push(l); });
  // barriers
  const booms = lanes.map((lx) => { const b = new THREE.Group(); b.add(box(3.2, 0.1, 0.1, '#e0533d', {x: 1.6, thick: 0.004})); for (let i = 0; i < 3; i++) b.add(box(0.4, 0.11, 0.11, '#f2f0e6', {x: 0.5 + i * 1.0, thick: 0.002, edges: false})); add(b, lx - 1.7, 1.0, -0.8); return b; });
  // Budi's car at the barrier of lane -2, queue behind it (toward the camera = +z)
  const M = carWithDriver(ctx, params.mobil || 'putih', params.sopir || 'pak_agus', {lights: night});
  const car = M.car; car.rotation.y = Math.PI / 2; const C0 = new THREE.Vector3(ox - 2, 0.05, 2.4); car.position.copy(C0); G.add(car);
  const smoke = []; for (let i = 0; i < 6; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.3, 8, 6), new THREE.MeshBasicMaterial({color: '#d8dcdf', transparent: true, opacity: 0.6, depthWrite: false})); s.visible = false; G.add(s); smoke.push(s); }
  const queue = [], qcol = ['#c8463a', '#2b2b2e', '#f2c12e', '#2f8f8a', '#b9bec4', '#7a4f73'];
  for (let i = 0; i < 6; i++) { const c = P.car(qcol[i], {seed: 6410 + i, lights: true}); c.rotation.y = Math.PI / 2; add(c, (i % 2 ? -6 : -2) + (i % 2 ? 0 : 0), 0.05, 8.2 + Math.floor(i / 2) * 5.6 + (i % 2) * 1.5, Math.PI / 2); queue.push(c); }
  add(P.car('#2f6db3', {seed: 6420}), 2, 0.05, -6, Math.PI / 2); add(P.bus(), 6, 0.05, 7, Math.PI / 2);
  const tow = new THREE.Group(); tow.add(box(4.2, 1.2, 1.9, '#f2c12e', {y: 1.0, thick: 0.01}), box(1.6, 1.0, 1.9, '#f2c12e', {x: 1.4, y: 2.0, thick: 0.01}), box(0.5, 0.15, 0.15, '#e0533d', {x: 1.4, y: 2.6, thick: 0.004}));
  for (const [x, z] of [[1.4, 0.95], [-1.4, 0.95], [1.4, -0.95], [-1.4, -0.95]]) { const w = cyl(0.42, 0.42, 0.3, '#2b2b2e', {x, y: 0.42, z, seg: 12, thick: 0.01}); w.rotation.x = Math.PI / 2; tow.add(w); }
  tow.add(sign('DEREK', 1.6, 0.4, {bg: '#e0533d', fg: '#fff6dc', w: 400, h: 100, font: 'bold 70px Arial'}).translateY(1.2).translateZ(0.96)); tow.visible = false; tow.rotation.y = Math.PI; G.add(tow);
  for (let i = 0; i < 6; i++) add(P.tree(0.9 + r() * 0.3, 6430 + i), -16 - r() * 4, 0.05, -10 + i * 6);
  clouds(G, ox, 4, 6440, {y: 40, z: -120, spread: 60, size: 7}); const ns = nightSky(G, ox, 6441); ns.set(night);
  const AT = atmos(G, ox, params.weather || 'cerah', {w: 40, d: 30, cz: 2, floodY: 0.2, floodW: 60, floodD: 30, since});
  const update = (t) => {
    AT.update(t); M.update(t);
    const pb = since('palang_buka', t); booms[1].rotation.z = pb !== null ? Math.min(1, (t - pb) / 0.8) * 1.35 : 0;
    const mg = since('mogok', t), jl = since('jalan', t);
    const dead = mg !== null && (jl === null || jl < mg);
    car.position.copy(C0);
    if (jl !== null && (mg === null || jl > mg)) car.position.z -= Math.pow(Math.max(0, t - jl), 2) * 2.5;
    if (dead && t - mg < 1.2) { car.position.x += Math.sin((t - mg) * 50) * 0.04 * (1 - (t - mg) / 1.2); }
    smoke.forEach((s, i) => { const k = dead ? (t - mg - i * 0.35) % 2.1 : -1; s.visible = dead && k >= 0; if (!s.visible) return; s.position.set(car.position.x + Math.sin(i) * 0.3, 1.2 + k * 1.1, car.position.z - 2.1); s.scale.setScalar(0.6 + k * 0.8); s.material.opacity = Math.max(0, 0.6 - k * 0.28); });
    const kl = since('klakson', t); queue.forEach((c, i) => { c.traverse((m) => { if (m.isMesh && m.geometry.type === 'SphereGeometry' && m.material.color) m.material.color.set(kl !== null && t - kl < 2 && Math.floor((t - kl) * 6 + i) % 2 ? '#ffffff' : '#fff3b0'); }); });
    const dr = since('derek', t); tow.visible = dr !== null; if (dr !== null) tow.position.set(ox + 2 + Math.max(0, 1 - (t - dr) / 2.5) * 14, 0.05, C0.z + 0.2);
    lamps[1].material.color.set(pb !== null ? '#4cd964' : '#ff3b30');
  };
  const focus = {
    luas: {p: [ox + 2.0, 5.0, 18.0], l: [ox - 1.0, 2.0, 0.0]},
    mobil: {p: [ox - 0.9, 1.6, -1.8], l: [ox - 2.0, 1.35, 2.4]},
    palang: {p: [ox - 0.2, 1.6, -4.8], l: [ox - 2.2, 1.2, -0.6]},
    antrean: {p: [ox - 2.0, 2.4, 3.4], l: [ox - 3.0, 1.0, 14.0]},
    loket: {p: [ox + 1.8, 1.7, -2.2], l: [ox + 0.0, 1.6, 0.6]},
  };
  return {focus, update, light: () => (night ? {preset: 'malam', pt: {c: '#fff1c0', i: 10, pos: [ox, 4.0, 3.0], d: 18}} : skyLight(params.time, lightWeather(params.weather || 'cerah'))),
    spots: {default: {x: ox - 1.6, z: -2.4, y: 0.05, w: 1.0, dimas: {x: ox - 2.6, z: -2.2}}, mobil: {x: ox - 1.6, z: -2.4, y: 0.05, w: 1.0, dimas: {x: ox - 2.6, z: -2.2}},
      palang: {x: ox - 1.4, z: -2.6, y: 0.05, w: 1.0, dimas: {x: ox - 2.4, z: -2.4}}, loket: {x: ox + 1.2, z: -0.8, y: 0.05, w: 0.8, dimas: {x: ox + 0.8, z: -1.6}},
      antrean: {x: ox - 4.2, z: 6.6, y: 0.05, w: 1.0, back: true, dimas: {x: ox - 4.6, z: 6.0}}, luas: {x: ox - 1.6, z: -2.4, y: 0.05, w: 1.0, dimas: {x: ox - 2.6, z: -2.2}}}};
}
