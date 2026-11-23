// 3D Props for "Apple Juice Salary" Comedy Short (Desi Edition)
import * as THREE from 'three';
import { mat, canvasTex } from './world.js';

const box = (w, h, d, m, x = 0, y = 0, z = 0, parent) => {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  b.position.set(x, y, z);
  b.castShadow = b.receiveShadow = true;
  if (parent) parent.add(b);
  return b;
};

const cyl = (r1, r2, h, m, x, y, z, parent, seg = 16) => {
  const c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
  c.position.set(x, y, z);
  c.castShadow = c.receiveShadow = true;
  if (parent) parent.add(c);
  return c;
};

/**
 * 1. EXECUTIVE OFFICE DESK & CHAIR
 */
export function executiveDesk() {
  const g = new THREE.Group();
  const mahogany = mat({ color: '#4A2810', roughness: 0.5 });
  const trimWood = mat({ color: '#2B1408', roughness: 0.7 });

  // Main desktop
  box(3.2, 0.12, 1.6, mahogany, 0, 1.08, 0, g);
  box(3.24, 0.04, 1.64, trimWood, 0, 1.04, 0, g);

  // Modern angled solid executive legs
  box(0.18, 1.02, 1.4, mahogany, -1.35, 0.51, 0, g);
  box(0.18, 1.02, 1.4, mahogany, 1.35, 0.51, 0, g);
  box(2.5, 0.72, 0.08, mahogany, 0, 0.66, -0.3, g);

  // Leather writing pad
  const padMat = mat({ color: '#1A1816', roughness: 0.85 });
  box(1.2, 0.015, 0.7, padMat, 0.0, 1.145, 0.05, g);

  // Brass Nameplate: "SENIOR MANAGER"
  const npBase = box(0.42, 0.05, 0.09, mahogany, -0.95, 1.15, 0.45, g);
  const npMat = mat({ color: '#E2B842', roughness: 0.2, metalness: 0.9 });
  const npFace = box(0.38, 0.06, 0.015, npMat, -0.95, 1.17, 0.49, g);
  npFace.rotation.x = -0.25;

  return g;
}

export function executiveChair() {
  const g = new THREE.Group();
  const leather = mat({ color: '#1B1C22', roughness: 0.55 });
  const chrome = mat({ color: '#DCE0E6', roughness: 0.2, metalness: 0.85 });

  // Padded Seat
  box(0.72, 0.12, 0.68, leather, 0, 0.58, 0, g);
  // High Ergonomic Backrest
  const back = box(0.68, 0.95, 0.12, leather, 0, 1.12, -0.32, g);
  back.rotation.x = 0.08;
  // Headrest
  box(0.48, 0.24, 0.10, leather, 0, 1.65, -0.38, g);
  // Padded Armrests
  box(0.10, 0.05, 0.44, leather, -0.38, 0.82, -0.05, g);
  box(0.10, 0.05, 0.44, leather, 0.38, 0.82, -0.05, g);
  // Chrome arms
  cyl(0.02, 0.02, 0.24, chrome, -0.38, 0.70, -0.05, g);
  cyl(0.02, 0.02, 0.24, chrome, 0.38, 0.70, -0.05, g);
  // Heavy Chrome 5-star base & gas lift cylinder
  cyl(0.045, 0.045, 0.50, chrome, 0, 0.26, 0, g);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const leg = box(0.04, 0.04, 0.42, chrome, 0, 0.08, 0.21, g);
    leg.position.set(0, 0.08, 0);
    leg.rotation.y = a;
    leg.translateZ(0.20);
  }
  return g;
}

export function breakroomTable() {
  return executiveDesk();
}

/**
 * 2. COFFEE MUG
 */
export function coffeeMug(col = '#2563EB') {
  const g = new THREE.Group();
  const ceramic = mat({ color: col, roughness: 0.25 });
  cyl(0.065, 0.055, 0.14, ceramic, 0, 0.07, 0, g, 20);
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.042, 0.012, 8, 16, Math.PI), ceramic);
  h.position.set(0.065, 0.07, 0);
  h.rotation.z = -Math.PI / 2;
  g.add(h);
  return g;
}

/**
 * 3. 3D FLOATING APPLE GADGET THOUGHT BUBBLE & UPI REALITY CHECK
 */
export function appleThoughtBubble() {
  const g = new THREE.Group();
  const cv = document.createElement('canvas');
  cv.width = 780;
  cv.height = 470;
  const ctx = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv);
  const matPlane = new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.98, 0.59), matPlane);
  g.add(mesh);

  g.animate = (t) => {
    ctx.clearRect(0, 0, 780, 470);

    // Thought Cloud / High-tech HUD Container
    const grad = ctx.createLinearGradient(0, 0, 780, 470);
    grad.addColorStop(0, '#0F172A');
    grad.addColorStop(1, '#1E1B4B');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(14, 14, 752, 442, 36);
    ctx.fill();

    const isAlert = t >= 7.2;
    ctx.strokeStyle = isAlert ? '#EF4444' : '#38BDF8';
    ctx.lineWidth = 6;
    ctx.stroke();

    // Header
    ctx.fillStyle = isAlert ? '#F87171' : '#38BDF8';
    ctx.font = '900 32px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText(isAlert ? '🚨 UPI PAYMENT FAILED: INSUFFICIENT BALANCE' : '💭 DREAM GADGETS vs REALITY', 390, 68);

    // Top Gadgets Row: iPhone 16 Pro Max & MacBook Pro
    // iPhone 16 Box
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.roundRect(50, 105, 320, 215, 20);
    ctx.fill();
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.fillStyle = '#F8FAFC';
    ctx.font = '900 24px Inter, sans-serif';
    ctx.fillText('📱 iPhone 16 Pro Max', 210, 148);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 20px Inter, sans-serif';
    ctx.fillText('Titanium • 1TB • 24M EMI', 210, 182);
    ctx.fillStyle = '#F59E0B';
    ctx.font = '900 32px Inter, sans-serif';
    ctx.fillText('₹1,59,900', 210, 235);
    ctx.fillStyle = '#EF4444';
    ctx.font = '800 18px Inter, sans-serif';
    ctx.fillText('COST: 1 KIDNEY 🫘', 210, 280);

    // MacBook Pro Box
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.roundRect(410, 105, 320, 215, 20);
    ctx.fill();
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.fillStyle = '#F8FAFC';
    ctx.font = '900 24px Inter, sans-serif';
    ctx.fillText('💻 MacBook Pro M3', 570, 148);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 20px Inter, sans-serif';
    ctx.fillText('Max Chip • Liquid Retina', 570, 182);
    ctx.fillStyle = '#F59E0B';
    ctx.font = '900 32px Inter, sans-serif';
    ctx.fillText('₹2,49,900', 570, 235);
    ctx.fillStyle = '#EF4444';
    ctx.font = '800 18px Inter, sans-serif';
    ctx.fillText('COST: BOTH KIDNEYS 🫘🫘', 570, 280);

    if (isAlert) {
      // Big Red Crosses over luxury tech
      ctx.strokeStyle = '#EF4444';
      ctx.lineWidth = 11;
      // Cross 1
      ctx.beginPath();
      ctx.moveTo(80, 125); ctx.lineTo(340, 295);
      ctx.moveTo(340, 125); ctx.lineTo(80, 295);
      ctx.stroke();
      // Cross 2
      ctx.beginPath();
      ctx.moveTo(440, 125); ctx.lineTo(700, 295);
      ctx.moveTo(700, 125); ctx.lineTo(440, 295);
      ctx.stroke();

      // Bottom Alert Banner
      ctx.fillStyle = '#EF4444';
      ctx.beginPath();
      ctx.roundRect(50, 345, 680, 85, 16);
      ctx.fill();

      ctx.fillStyle = '#FFFFFF';
      ctx.font = '900 28px Inter, sans-serif';
      ctx.fillText('GOOGLE PAY BALANCE: ₹14.20 💸 (KIDNEYS SAFE)', 390, 398);
    } else {
      // Searching animation
      ctx.fillStyle = '#38BDF8';
      ctx.font = '800 24px Inter, sans-serif';
      ctx.fillText('CHECKING UPI / GOOGLE PAY BALANCE... ⏳', 390, 395);
    }

    tex.needsUpdate = true;
  };

  return g;
}

/**
 * 4. 3D APPLE JUICE TETRA PACK (₹10 CANTEEN MINI PACK WITH BENDY STRAW)
 */
export function appleJuiceBox() {
  const g = new THREE.Group();

  const cv = document.createElement('canvas');
  cv.width = 512;
  cv.height = 720;
  const ctx = cv.getContext('2d');

  // Background: Rich Apple Red
  const grad = ctx.createLinearGradient(0, 0, 512, 720);
  grad.addColorStop(0, '#EF4444');
  grad.addColorStop(0.65, '#DC2626');
  grad.addColorStop(1, '#991B1B');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 720);

  // Border & Gold Trim
  ctx.strokeStyle = '#FDE047';
  ctx.lineWidth = 16;
  ctx.strokeRect(10, 10, 492, 700);

  // Header banner: "100% CANTEEN APPROVED"
  ctx.fillStyle = '#FDE047';
  ctx.beginPath();
  ctx.roundRect(40, 36, 432, 60, 12);
  ctx.fill();
  ctx.fillStyle = '#991B1B';
  ctx.font = '900 28px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('100% CANTEEN APPROVED', 256, 78);

  // Big Cartoon Apple with bite & leaf
  ctx.save();
  ctx.translate(256, 250);
  // Apple body
  ctx.fillStyle = '#B91C1C';
  ctx.beginPath();
  ctx.arc(-42, 10, 82, 0, Math.PI * 2);
  ctx.arc(42, 10, 82, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#7F1D1D';
  ctx.lineWidth = 8;
  ctx.stroke();

  // Highlight on apple
  ctx.fillStyle = 'rgba(255,255,255,0.25)';
  ctx.beginPath();
  ctx.ellipse(-50, -20, 24, 45, 0.4, 0, Math.PI * 2);
  ctx.fill();

  // Green Leaf
  ctx.fillStyle = '#22C55E';
  ctx.beginPath();
  ctx.ellipse(30, -95, 36, 18, Math.PI / 4, 0, Math.PI * 2);
  ctx.fill();

  // Brown Stem
  ctx.fillStyle = '#78350F';
  ctx.fillRect(-8, -100, 16, 32);

  // Bite mark! (Classic parody of the Apple logo!)
  ctx.fillStyle = '#EF4444';
  ctx.beginPath();
  ctx.arc(95, 10, 44, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Bold Text: "APPLE JUICE"
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 52px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText('APPLE JUICE', 256, 410);

  // Subtitle
  ctx.fillStyle = '#FDE047';
  ctx.font = '800 28px Inter, sans-serif';
  ctx.fillText('100% SALARY EDITION', 256, 460);

  ctx.fillStyle = '#F8FAFC';
  ctx.font = '700 22px Inter, sans-serif';
  ctx.fillText('150ml • Mini Pack • No EMI', 256, 505);

  // Clearance Price Tag
  ctx.save();
  ctx.translate(256, 605);
  ctx.rotate(-0.06);
  ctx.fillStyle = '#FBBF24';
  ctx.beginPath();
  ctx.roundRect(-160, -42, 320, 78, 16);
  ctx.fill();
  ctx.strokeStyle = '#B45309';
  ctx.lineWidth = 6;
  ctx.stroke();

  ctx.fillStyle = '#991B1B';
  ctx.font = '900 38px Inter, sans-serif';
  ctx.fillText('ONLY ₹10 !', 0, 12);
  ctx.restore();

  const tex = new THREE.CanvasTexture(cv);
  const cartonMat = new THREE.MeshBasicMaterial({ map: tex, toneMapped: false });
  const foilMat = mat({ color: '#E2E8F0', roughness: 0.2, metalness: 0.8 });

  // Mini carton box geometry (realistic 150ml Indian juice pack)
  const cartonW = 0.20, cartonH = 0.30, cartonD = 0.14;
  const boxMesh = new THREE.Mesh(new THREE.BoxGeometry(cartonW, cartonH, cartonD), cartonMat);
  boxMesh.position.set(0, cartonH / 2, 0);
  g.add(boxMesh);

  // Foil top seal
  const foilHole = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.006, 16), foilMat);
  foilHole.position.set(0.05, cartonH + 0.003, 0);
  g.add(foilHole);

  // 3D Bendy Straw sticking out!
  const strawMat = mat({ color: '#FFFFFF', roughness: 0.3 });
  const strawLow = cyl(0.007, 0.007, 0.16, strawMat, 0.05, cartonH + 0.07, 0, g);
  strawLow.rotation.z = -0.20;

  const strawBent = cyl(0.007, 0.007, 0.09, strawMat, 0.08, cartonH + 0.16, 0, g);
  strawBent.rotation.z = -0.85;

  return g;
}

/**
 * 5. 3D GLOWING NEXORA OUTRO BOARD (with ringing gold bell & pulse button)
 */
export function nexoraOutroBoard() {
  const g = new THREE.Group();
  const cv = document.createElement('canvas');
  cv.width = 720;
  cv.height = 420;
  const ctx = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv);
  const matPlane = new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.96, 0.56), matPlane);
  g.add(mesh);

  g.animate = (t, startT = 18.0) => {
    if (t < startT) {
      g.visible = false;
      return;
    }
    g.visible = true;
    const progress = Math.min(1, (t - startT) / 0.35);
    const bounce = 1 + Math.sin(progress * Math.PI) * 0.12;
    const s = progress * bounce;
    g.scale.set(s, s, s);

    ctx.clearRect(0, 0, 720, 420);

    const grad = ctx.createLinearGradient(0, 0, 720, 420);
    grad.addColorStop(0, '#1E1B4B');
    grad.addColorStop(1, '#0F172A');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(15, 15, 690, 390, 36);
    ctx.fill();

    ctx.strokeStyle = '#6366F1';
    ctx.lineWidth = 8;
    ctx.stroke();

    const bellAngle = Math.sin((t - startT) * 12) * 0.22;
    ctx.save();
    ctx.translate(140, 150);
    ctx.rotate(bellAngle);
    ctx.fillStyle = '#FBBF24';
    ctx.beginPath();
    ctx.arc(0, -10, 45, Math.PI, 0, false);
    ctx.lineTo(55, 30);
    ctx.quadraticCurveTo(0, 40, -55, 30);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = '#D97706';
    ctx.lineWidth = 6;
    ctx.stroke();
    ctx.fillStyle = '#D97706';
    ctx.beginPath();
    ctx.arc(0, 36, 14, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(68, 5, 20, -0.4, 0.4);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(82, 5, 32, -0.4, 0.4);
    ctx.stroke();
    ctx.restore();

    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 48px Inter, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText('NEXORA', 225, 140);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 24px Inter, sans-serif';
    ctx.fillText('Daily 3D Animated Comedy', 225, 180);

    const pulse = 1 + Math.sin((t - startT) * 7) * 0.04;
    ctx.save();
    ctx.translate(360, 275);
    ctx.scale(pulse, pulse);
    ctx.fillStyle = '#FF5C5C';
    ctx.beginPath();
    ctx.roundRect(-200, -32, 400, 64, 32);
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 26px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('FOLLOW FOR MORE', 0, 10);
    ctx.restore();

    ctx.fillStyle = '#64748B';
    ctx.font = '700 20px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('LIKE - SHARE - SUBSCRIBE DAILY', 360, 360);

    tex.needsUpdate = true;
  };

  return g;
}
