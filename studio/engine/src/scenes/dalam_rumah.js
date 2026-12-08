// Inside Budi's house: living room with sofa, coffee table, TV cabinet, wedding photo, cicilan calendar (params.board),
// wall clock, key rack with the car key, dining table to the right, a side window that looks straight at Pak Agus's
// house wall (his window glows at night), front door. events: lampu_mati, ketuk_pintu (door rattles), mata_merah
// (red eyes in Pak Agus's window), tv (TV switches on, flickers), kunci (car key swings on the rack)
import * as THREE from 'three';
import {toon, box, cyl, sign, paintTex} from '../kit.js';
import * as P from '../props.js';

export function build(ctx) {
  const {ox, params, G, since} = ctx;
  const night = params.time === 'malam';
  const add = (o, x, y, z, ry = 0) => { o.position.set(ox + x, y, z); o.rotation.y = ry; G.add(o); return o; };
  const wt = paintTex('#d8ead9', {seed: 6301, stains: 10}); wt.repeat.set(2, 1);
  const room = new THREE.Mesh(new THREE.BoxGeometry(11, 3.4, 9), toon('#ffffff', wt, {side: THREE.BackSide})); room.position.set(ox, 1.7, 0); room.receiveShadow = true; G.add(room);
  const ft = paintTex('#e8dcc4', {seed: 6302, stains: 4}); ft.repeat.set(4, 4);
  const fl = new THREE.Mesh(new THREE.BoxGeometry(10.98, 0.08, 8.98), toon('#ffffff', ft)); fl.position.set(ox, 0, 0); fl.receiveShadow = true; G.add(fl);
  add(P.rug(3.6, 2.4, '#c4793d', '#f2d36b'), -0.8, 0, -0.6);
  // sofa (back wall), coffee table with tea, TV cabinet facing the sofa (camera side is open)
  const sofa = new THREE.Group(); sofa.add(box(3.0, 0.45, 1.0, '#3d7fd9', {y: 0.45}), box(3.0, 0.8, 0.25, '#2f6db3', {y: 0.95, z: -0.4}), box(0.25, 0.6, 1.0, '#2f6db3', {x: -1.5, y: 0.7}), box(0.25, 0.6, 1.0, '#2f6db3', {x: 1.5, y: 0.7}));
  for (const x of [-0.7, 0.7]) sofa.add(box(0.55, 0.4, 0.15, '#f2d36b', {x, y: 0.85, z: -0.2, thick: 0.008}));
  add(sofa, -0.8, 0, -3.3);
  add(box(1.6, 0.08, 0.8, '#8a5a3b', {thick: 0.01}), -0.8, 0.5, -1.6); for (const [x, z] of [[-1.5, -1.9], [-0.1, -1.9], [-1.5, -1.3], [-0.1, -1.3]]) add(box(0.06, 0.46, 0.06, '#6b4a36', {thick: 0.004}), x, 0.23, z);
  for (const x of [-1.1, -0.6]) add(cyl(0.07, 0.06, 0.13, '#f2f0e6', {seg: 10, thick: 0.004}), x, 0.6, -1.6);
  add(P.papers(3, 6310), -0.2, 0.55, -1.6);
  // TV on the right wall
  add(box(0.5, 0.6, 2.2, '#6b4a36'), 5.2, 0.3, -1.2);
  const tv = new THREE.Group(); tv.add(box(0.08, 0.95, 1.6, '#1f1f24', {thick: 0.006}));
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.45, 0.82), new THREE.MeshBasicMaterial({color: '#1a1a20', toneMapped: false})); scr.position.x = -0.05; scr.rotation.y = -Math.PI / 2; tv.add(scr);
  add(tv, 5.25, 1.15, -1.2);
  // back wall: wedding photo, calendar, clock, key rack with the car key
  add(box(1.2, 0.9, 0.06, '#c9a24a', {thick: 0.006}), -0.8, 2.3, -4.46); add(box(1.0, 0.7, 0.02, '#f2e6cc', {thick: 0, edges: false}), -0.8, 2.3, -4.42);
  for (const [x, c] of [[-1.0, '#2f6db3'], [-0.6, '#2f8f8a']]) { add(new THREE.Mesh(new THREE.CircleGeometry(0.11, 14), new THREE.MeshBasicMaterial({color: '#e8c39e'})), x, 2.42, -4.4); add(box(0.24, 0.28, 0.01, c, {thick: 0, edges: false}), x, 2.16, -4.4); }
  add(sign(String(params.board || 'CICILAN MOBIL').slice(0, 20), 1.0, 1.2, {bg: '#ffffff', w: 320, h: 380, font: 'bold 46px Arial', sub: 'TGL 5 JANGAN LUPA'}), 1.8, 2.0, -4.44);
  add(P.wallClock(), 3.4, 2.6, -4.42);
  add(box(0.6, 0.12, 0.08, '#6b4a36', {thick: 0.004}), 3.4, 1.7, -4.42);
  const key = new THREE.Group(); key.add(cyl(0.008, 0.008, 0.18, '#9a9a9a', {y: -0.09, seg: 4, thick: 0}), box(0.08, 0.14, 0.03, '#2b2b2e', {y: -0.24, thick: 0.003})); add(key, 3.4, 1.64, -4.36);
  // left wall: side window looking at Pak Agus's wall (his window, the red eyes)
  const outside = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.4), new THREE.MeshBasicMaterial({color: night ? '#2b3550' : '#cfe0d6', toneMapped: false})); add(outside, -5.46, 1.8, -1.0, Math.PI / 2);
  const agusWin = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.7), new THREE.MeshBasicMaterial({color: night ? '#ffd98a' : '#2f4f6b', toneMapped: false})); add(agusWin, -5.44, 1.8, -1.0, Math.PI / 2);
  const eyes = new THREE.Group(); for (const ez of [-0.12, 0.12]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial({color: '#ff2a2a', toneMapped: false})); e.scale.set(0.5, 0.7, 1.4); e.position.z = ez; eyes.add(e); }
  add(eyes, -5.42, 1.85, -1.0); eyes.visible = false;
  add(box(0.1, 0.1, 2.2, '#ffffff', {thick: 0.004}), -5.42, 2.55, -1.0); add(box(0.1, 0.1, 2.2, '#ffffff', {thick: 0.004}), -5.42, 1.05, -1.0); add(box(0.1, 1.5, 0.1, '#ffffff', {thick: 0.004}), -5.42, 1.8, -1.0);
  add(box(0.06, 1.7, 0.7, '#c96f8f', {thick: 0.003}), -5.4, 1.9, 0.35);
  // dining table + chairs (right back corner), plant, door to the front (right wall, near the camera)
  add(box(1.8, 0.08, 1.0, '#a0582a', {thick: 0.01}), 3.1, 0.8, -2.6); for (const [x, z] of [[2.3, -3.0], [3.9, -3.0], [2.3, -2.2], [3.9, -2.2]]) add(box(0.07, 0.78, 0.07, '#6b4a36', {thick: 0.004}), x, 0.4, z);
  add(P.chair('#6b4a36'), 2.5, 0, -3.4); add(P.chair('#6b4a36'), 3.7, 0, -3.4);
  add(cyl(0.22, 0.17, 0.4, '#b4553a', {y: 0.2, seg: 10, thick: 0.004}), -4.8, 0, -3.9); add(P.tree(0.22, 6320), -4.8, 0.35, -3.9);
  const door = box(1.0, 2.2, 0.08, '#8a5a3b'); add(door, 5.46, 1.1, 2.4, -Math.PI / 2);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), new THREE.MeshBasicMaterial({color: '#fff1c0', toneMapped: false})); add(bulb, -0.6, 3.25, -0.8);
  const update = (t) => {
    const kt = since('ketuk_pintu', t); door.rotation.y = -Math.PI / 2 + (kt !== null && t - kt < 1.4 ? Math.sin((t - kt) * 35) * 0.03 : 0);
    bulb.visible = since('lampu_mati', t) === null;
    const me = since('mata_merah', t); eyes.visible = me !== null;
    const tvo = since('tv', t); scr.material.color.set(tvo === null ? '#1a1a20' : (Math.floor(t * 7) % 3 ? '#6fb3e8' : '#9fd8ff'));
    const kn = since('kunci', t); key.rotation.z = kn !== null && t - kn < 2 ? Math.sin((t - kn) * 9) * 0.5 * (1 - (t - kn) / 2) : 0;
  };
  const focus = {
    luas: {p: [ox + 0.4, 2.1, 4.6], l: [ox - 0.2, 1.2, -2.0]},
    orang: {p: [ox - 0.4, 1.65, 2.4], l: [ox - 0.6, 1.35, -1.0]},
    sofa: {p: [ox - 0.4, 1.5, 1.4], l: [ox - 0.8, 1.0, -3.0]},
    tv: {p: [ox + 2.2, 1.55, 1.2], l: [ox + 5.0, 1.15, -1.2]},
    jendela: {p: [ox - 2.2, 1.8, 1.5], l: [ox - 5.4, 1.75, -1.0]},
    meja_makan: {p: [ox + 2.0, 1.7, 0.6], l: [ox + 3.1, 1.0, -2.6]},
    pintu: {p: [ox + 2.6, 1.7, 3.2], l: [ox + 5.4, 1.3, 2.4]},
    kunci: {p: [ox + 1.4, 1.7, -0.4], l: [ox + 3.4, 1.45, -4.2]},
  };
  return {focus, update, light: () => (night ? 'ruang_malam' : 'ruang'),
    spots: {default: {x: ox - 0.2, z: -0.6, y: 0.05, w: 1.0, dimas: {x: ox - 1.0, z: -0.3}}, orang: {x: ox - 0.2, z: -0.6, y: 0.05, w: 1.0, dimas: {x: ox - 1.0, z: -0.3}}, luas: {x: ox - 0.2, z: -0.6, y: 0.05, w: 1.2, dimas: {x: ox - 1.0, z: -0.3}},
      sofa: {x: ox - 0.3, z: -2.6, y: 0.05, w: 0.9, dimas: {x: ox - 1.2, z: -2.5}}, tv: {x: ox + 3.6, z: -0.4, y: 0.05, w: 0.9, dimas: {x: ox + 3.0, z: -0.2}},
      jendela: {x: ox - 2.6, z: -1.8, y: 0.05, w: 0.9, dimas: {x: ox - 3.0, z: -1.7}}, meja_makan: {x: ox + 3.4, z: -1.7, y: 0.05, w: 0.9, dimas: {x: ox + 2.6, z: -1.6}},
      pintu: {x: ox + 4.6, z: 2.2, y: 0.05, w: 0.9, dimas: {x: ox + 3.8, z: 2.0}}, kunci: {x: ox + 3.9, z: -3.6, y: 0.05, w: 0.8, dimas: {x: ox + 3.1, z: -3.5}}}};
}
