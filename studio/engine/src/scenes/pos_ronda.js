// Pos ronda / balai RT in the complex: wooden gardu with a bench, kentongan, bare bulb, notice board (params.board),
// a long folding table with plastic chairs for a warga meeting, gerobak, street lamp, trees.
// events: kentongan (the kentongan swings + light flash), lampu (bulb on), pengumuman (notice paper flaps)
import * as THREE from 'three';
import {toon, box, cyl, sign, paintTex, ground, rng} from '../kit.js';
import * as P from '../props.js';
import {skyLight, clouds, nightSky} from './common.js';
import {atmos, lightWeather, cat, kabel} from './atmos.js';

export function build(ctx) {
  const {ox, params, G, since} = ctx;
  const night = params.time === 'malam';
  const add = (o, x, y, z, ry = 0) => { o.position.set(ox + x, y, z); o.rotation.y = ry; G.add(o); return o; };
  const r = rng(6501);
  G.add(ground(140, 120, '#86b26c', {x: ox, z: -20, seed: 6502, repeat: 12}));
  const asph = paintTex('#64666c', {seed: 6503}); asph.repeat.set(12, 1);
  const road = new THREE.Mesh(new THREE.BoxGeometry(120, 0.1, 6), toon('#ffffff', asph)); road.position.set(ox, 0, 6.5); G.add(road);
  add(box(10, 0.06, 6, '#c9c2b4', {thick: 0.003, edges: false}), 0, 0.03, 0.5);
  // gardu: raised wooden floor, 4 posts, roof, back half-wall, bench
  const wood = '#8a5a3b';
  add(box(3.6, 0.35, 2.6, wood, {thick: 0.008}), -2.4, 0.45, -1.4);
  for (const [x, z] of [[-4.1, -2.6], [-0.7, -2.6], [-4.1, -0.2], [-0.7, -0.2]]) add(box(0.14, 2.8, 0.14, '#6b4a36', {thick: 0.004}), x, 1.4, z);
  const rf1 = box(4.2, 0.12, 1.8, '#b4553a', {thick: 0.006}); rf1.rotation.x = -0.45; add(rf1, -2.4, 3.1, -0.65); const rf2 = box(4.2, 0.12, 1.8, '#b4553a', {thick: 0.006}); rf2.rotation.x = 0.45; add(rf2, -2.4, 3.1, -2.15);
  add(box(3.4, 0.9, 0.08, '#a0704a', {thick: 0.004}), -2.4, 1.1, -2.6);
  add(sign('POS RONDA RT 05', 2.4, 0.4, {bg: '#2f5d62', fg: '#fff6dc', w: 900, h: 150, font: 'bold 84px Arial'}), -2.4, 2.75, -0.15);
  const kent = new THREE.Group(); kent.add(cyl(0.12, 0.12, 0.9, '#c4793d', {y: -0.45, seg: 10, thick: 0.004})); add(kent, -0.9, 2.5, -0.15);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 8), new THREE.MeshBasicMaterial({color: '#fff1c0', toneMapped: false})); add(bulb, -2.4, 2.6, -1.4);
  add(box(0.9, 0.06, 0.6, '#f2e6cc', {thick: 0.004}), -2.0, 0.66, -1.2); add(box(0.5, 0.02, 0.5, '#2b2b2e', {thick: 0, edges: false}), -2.0, 0.7, -1.2);   // papan catur
  for (const [x, c] of [[-3.3, '#2f86d6'], [-3.0, '#f2f0e6']]) add(cyl(0.05, 0.045, 0.1, c, {seg: 8, thick: 0.003}), x, 0.69, -1.0);
  // notice board on two posts
  for (const x of [1.0, 3.0]) add(box(0.1, 2.2, 0.1, '#6b4a36', {thick: 0.004}), x, 1.1, -1.8);
  add(box(2.2, 1.3, 0.08, '#2f5d62', {thick: 0.006}), 2.0, 1.75, -1.8);
  const paper = sign(String(params.board || 'RAPAT WARGA MALAM INI').slice(0, 24), 1.9, 1.0, {bg: '#fff6dc', w: 600, h: 320, font: 'bold 52px Arial', sub: 'WAJIB HADIR - PAK RT'}); add(paper, 2.0, 1.75, -1.74);
  // meeting table + plastic chairs
  add(box(2.6, 0.06, 0.8, '#f2f0e6', {thick: 0.006}), 2.4, 0.75, 1.2); for (const [x, z] of [[1.2, 0.9], [3.6, 0.9], [1.2, 1.5], [3.6, 1.5]]) add(cyl(0.025, 0.025, 0.74, '#9a9a9a', {seg: 6, thick: 0}), x, 0.37, z);
  for (let i = 0; i < 4; i++) add(P.chair(['#e0533d', '#2f86d6', '#2f9e4f', '#f2c12e'][i]), 1.4 + i * 0.7, 0, 0.3, 0);
  for (let i = 0; i < 2; i++) add(cyl(0.06, 0.05, 0.12, '#f2f0e6', {seg: 8, thick: 0.003}), 1.9 + i * 0.8, 0.84, 1.2);
  // gerobak, lamp post, houses behind, trees, cat
  const gr = new THREE.Group(); gr.add(box(1.6, 0.9, 0.8, '#2f8f8a', {y: 0.85, thick: 0.008}), box(1.7, 0.08, 0.9, '#f2f0e6', {y: 1.9, thick: 0.004})); for (const x of [-0.7, 0.7]) gr.add(box(0.05, 0.9, 0.05, '#9a9a9a', {x, y: 1.4, thick: 0}));
  for (const z of [-0.45, 0.45]) { const w = cyl(0.3, 0.3, 0.08, '#2b2b2e', {y: 0.3, z, seg: 12, thick: 0.004}); w.rotation.x = Math.PI / 2; gr.add(w); }
  gr.add(sign('KOPI', 0.8, 0.3, {bg: '#f2c12e', w: 300, h: 110, font: 'bold 70px Arial'}).translateY(1.35).translateZ(0.42)); add(gr, 5.6, 0, 0.6);
  add(cyl(0.08, 0.1, 5, '#7a7a7a', {y: 2.5, seg: 8, thick: 0.004}), 6.8, 0, 3.0); const sl = new THREE.Mesh(new THREE.SphereGeometry(0.2, 8, 6), new THREE.MeshBasicMaterial({color: '#fff1c0', toneMapped: false})); add(sl, 6.4, 4.9, 3.0);
  for (const hx of [-12, -4.5, 3, 10.5]) { const h = new THREE.Group(); h.add(box(7, 3.3, 5, ['#efe1d1', '#d8e4ea', '#f3e6c8', '#cfe0d6'][(hx + 12) / 7.5 | 0], {y: 1.65, thick: 0.012}), box(7.6, 0.3, 5.6, '#6b4a36', {y: 3.45, thick: 0.006})); h.add(box(1.6, 1.1, 0.06, night ? '#ffd98a' : '#2f4f6b', {x: -1.3, y: 1.7, z: 2.52, thick: 0.004})); h.position.set(ox + hx, 0, -9.5); G.add(h); }
  for (let i = 0; i < 4; i++) add(P.tree(0.8 + r() * 0.3, 6510 + i), -9 + i * 6.5, 0.05, -4.8);
  const kc = cat('#2b2b2e'); add(kc, 0.4, 0.05, 2.2);
  kabel(G, ox, -10, 12, 3.6, 7);
  clouds(G, ox, 4, 6520, {y: 40, z: -120, spread: 60, size: 7}); const ns = nightSky(G, ox, 6521); ns.set(night);
  const AT = atmos(G, ox, params.weather || 'cerah', {w: 40, d: 30, cz: 2, floodY: 0.2, floodW: 120, floodD: 14, since});
  const update = (t) => {
    AT.update(t); kc.userData.tail.rotation.z = 0.6 + Math.sin(t * 3) * 0.3;
    const k = since('kentongan', t); kent.rotation.z = k !== null && t - k < 1.5 ? Math.sin((t - k) * 18) * 0.35 * (1 - (t - k) / 1.5) : 0;
    bulb.visible = night || since('lampu', t) !== null; sl.visible = night;
    const pg = since('pengumuman', t); paper.rotation.x = pg !== null && t - pg < 1.5 ? Math.sin((t - pg) * 14) * 0.12 : 0;
  };
  const focus = {
    luas: {p: [ox + 0.6, 3.6, 12.5], l: [ox + 0.2, 1.5, -1.0]},
    pos: {p: [ox - 1.4, 1.7, 4.4], l: [ox - 2.4, 1.3, -1.0]},
    papan: {p: [ox + 2.0, 1.7, 2.4], l: [ox + 2.0, 1.6, -1.8]},
    orang: {p: [ox + 1.0, 1.65, 5.6], l: [ox + 1.0, 1.3, 2.2]},
    rapat: {p: [ox + 1.8, 2.3, 6.4], l: [ox + 1.8, 1.0, 1.2]},
  };
  return {focus, update, light: () => (night ? {preset: 'malam', pt: {c: '#ffd9a0', i: 9, pos: [ox - 2.4, 2.6, 0.5], d: 14}} : skyLight(params.time, lightWeather(params.weather || 'cerah'))),
    spots: {default: {x: ox + 1.8, z: 2.4, y: 0.05, w: 1.0, dimas: {x: ox + 0.8, z: 2.6}}, orang: {x: ox + 1.8, z: 2.4, y: 0.05, w: 1.0, dimas: {x: ox + 0.8, z: 2.6}},
      pos: {x: ox - 1.6, z: 0.4, y: 0.05, w: 1.0, dimas: {x: ox - 2.6, z: 0.7}}, papan: {x: ox + 2.6, z: -0.6, y: 0.05, w: 0.8, dimas: {x: ox + 1.4, z: -0.4}},
      rapat: {x: ox + 2.4, z: 2.2, y: 0.05, w: 2.4, dimas: {x: ox + 0.6, z: 2.4}}, luas: {x: ox + 1.8, z: 2.4, y: 0.05, w: 1.6, dimas: {x: ox + 0.8, z: 2.6}}}};
}
