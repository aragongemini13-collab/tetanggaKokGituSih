// Budi's car with a visible driver: see-through windows + a seated character in the driver seat.
// sopir: pak_agus | budi | rani | kosong. Returns {car, driver, update(t)}; driver turns toward the camera.
import * as THREE from 'three';
import * as P from '../props.js';
import {box} from '../kit.js';

export const CAR_COLORS = {putih: '#f2f0e6', merah: '#c8463a', biru: '#2f6db3', silver: '#b9bec4', hitam: '#2b2b2e'};
export const SOPIR = {
  pak_agus: {palette: 'agus', mustache: true, skin: '#c99a6e', seed: 6201},
  budi: {palette: 'budi', seed: 6202},
  rani: {palette: 'rani', hijab: '#2f5d62', skin: '#e8c39e', seed: 6203},
};
export function carWithDriver(ctx, color, sopir = 'kosong', {lights = false, seed = 6200} = {}) {
  const car = P.car(CAR_COLORS[color] || color || CAR_COLORS.putih, {seed, lights});
  car.children.forEach((m) => {   // windows (light blue panes) become see-through so the driver shows
    if (m.isMesh && m.material && m.material.color && m.material.color.getHexString() === '8fc3dd') {
      m.material = m.material.clone(); m.material.transparent = true; m.material.opacity = 0.28; m.material.depthWrite = false;
      m.children.forEach((h) => { if (h.isMesh) h.visible = false; });   // the opaque ink hull would block the view
    }
  });
  // the solid cab hides whoever sits inside: swap it for a roof on four thin pillars (the panes stay as glass)
  const cabs = car.children.filter((m) => { const g = m.isMesh && m.geometry && m.geometry.parameters; return g && Math.abs(g.width - 2.3) < 1e-3 && Math.abs(g.height - 0.75) < 1e-3; });
  for (const m of cabs) {
    m.visible = false;
    const c = '#' + m.material.color.getHexString(), x0 = m.position.x;
    car.add(box(2.3, 0.1, 1.68, c, {x: x0, y: 1.9, thick: 0.01}));
    for (const [dx, dz] of [[1.1, 0.8], [-1.1, 0.8], [1.1, -0.8], [-1.1, -0.8]]) car.add(box(0.09, 0.72, 0.09, c, {x: x0 + dx, y: 1.55, z: dz, thick: 0.004}));
  }
  let driver = null;
  if (SOPIR[sopir]) {
    driver = ctx.addChar({...SOPIR[sopir], scale: 0.72}, 0, 0, 0);
    driver.parent.remove(driver); car.add(driver);
    driver.position.set(-0.05, 0.42, 0.42); driver.userData.base = driver.position.clone();
  }
  const update = (t) => { if (driver) { const q = new THREE.Quaternion(); car.getWorldQuaternion(q); driver.userData.baseYaw = new THREE.Euler().setFromQuaternion(q, 'YXZ').y; } };
  return {car, driver, update};
}
