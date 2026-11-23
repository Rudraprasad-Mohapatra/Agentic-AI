// "With Your Current Salary What Apple Product Can You Buy?" - 3D Comedy Short (Desi Edition)
import * as THREE from 'three';
import { clamp, lerp, seg, eo, eio, eob } from './core/lib.js';
import { L, Le } from './core/timing.js';
import { camera } from './core/engine.js';
import * as WD from './core/world.js';
import * as PR from './core/props.js';
import { Toon } from './core/toon.js';

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const mix = (a, b, k) => a.clone().lerp(b, k);
const talk = (t, on = 1) => (on ? 0.25 + 0.75 * Math.abs(Math.sin(t * 14)) * (0.6 + 0.4 * Math.sin(t * 5.5)) : 0);
const blink = (t, off = 0) => (((t + off) % 3.4) < 0.12 ? 1 : 0);

const LOOK = {
  arthur: {
    body: '#1E293B',
    pattern: 'suit',
    patCol: '#0F172A',
    shirtCol: '#F8FAFC',
    neckCol: '#991B1B', // Dark red executive tie
    hair: 'executive',
    hairCol: '#332E38',
    silver: true,
    extra: [],
    head: '#F7EDE2'
  },
  leo: {
    body: '#2563EB',
    pattern: 'suit',
    patCol: '#1D4ED8',
    shirtCol: '#FFFFFF',
    neckCol: '#06B6D4', // Cyan rookie tie
    hair: 'quiff',
    hairCol: '#1E1B18',
    extra: [],
    head: '#F5E6D8'
  }
};

const person = (k, opts) => new Toon({ ...LOOK[k], extra: [...(LOOK[k].extra || [])] }, opts);

export function buildShots(E, { is16x9 = false, W: vw = 1080, H: vh = 1920 } = {}) {
  const S = [], cues = [], add = (o) => (S.push(o), o), cue = (t, type, o = {}) => cues.push({ t: +t.toFixed(3), type, ...o });
  const cut = (i) => (i === 0 ? 0 : L(i) - 0.05);
  const cam = camera(is16x9 ? 34 : 38);
  cam.aspect = vw / vh;
  cam.updateProjectionMatrix();

  const LOOKS = {
    standard: { fov: is16x9 ? 36 : 40, bloom: 0.03, aperture: 0, maxblur: 0, vignette: 0.20, sat: 1.12, warm: 0.02 },
    closeUp: { fov: is16x9 ? 34 : 38, bloom: 0.03, aperture: 0.008, maxblur: 0.004, vignette: 0.22, sat: 1.14, warm: 0.02 },
    gagShot: { fov: is16x9 ? 44 : 46, bloom: 0.03, aperture: 0, maxblur: 0, vignette: 0.20, sat: 1.12, warm: 0.02 }
  };

  const shoot = (scene, people, from, to, at, at2, k, look, autoFace = true) => {
    const fov = (look.fov || (is16x9 ? 34 : 38));
    if (cam.fov !== fov || cam.aspect !== vw / vh) {
      cam.fov = fov; cam.aspect = vw / vh; cam.updateProjectionMatrix();
    }
    cam.position.copy(mix(from, to, k));
    cam.lookAt(at2 ? mix(at, at2, k) : at);
    if (autoFace) people.forEach((p) => p.face(cam));
    E.render(scene, cam, { ...look, focus: 2.2 });
  };

  // 1. Scene & Environment
  const office = WD.corporateSuite(E, { w: 9.5, depth: 8.0, h: 4.2 });
  const desk = PR.executiveDesk();
  desk.position.set(0, 0, 0.15);
  office.scene.add(desk);

  const chairArthur = PR.executiveChair();
  chairArthur.position.set(0, 0, -0.85);
  office.scene.add(chairArthur);

  const chairGuest = PR.executiveChair();
  chairGuest.position.set(0, 0, 1.15);
  chairGuest.rotation.y = Math.PI;
  office.scene.add(chairGuest);

  const mugArthur = PR.coffeeMug('#1E293B');
  mugArthur.position.set(0.40, 1.14, -0.15);
  office.scene.add(mugArthur);

  const mugLeo = PR.coffeeMug('#2563EB');
  mugLeo.position.set(0.40, 1.14, 0.65);
  office.scene.add(mugLeo);

  // 2. Characters
  const arthur = person('arthur', { height: 1.95 });
  arthur.at(0, 0, -0.75);
  office.scene.add(arthur.group);

  const leo = person('leo', { height: 1.95 });
  leo.at(0, 0, 0.95);
  office.scene.add(leo.group);

  // 3. 3D Gadget Thought Bubble
  const thoughtBubble = PR.appleThoughtBubble();
  thoughtBubble.position.set(0, 2.05, 0.90);
  thoughtBubble.rotation.set(0, Math.PI, 0);
  office.scene.add(thoughtBubble);

  // 4. 3D Apple Juice Carton Prop
  const juiceBox = PR.appleJuiceBox();
  juiceBox.position.set(-0.25, 1.14, 0.82);
  juiceBox.rotation.y = Math.PI - 0.20;
  office.scene.add(juiceBox);

  // 5. Nexora Outro Board
  const outroBoard = PR.nexoraOutroBoard();
  outroBoard.position.set(0, 1.52, 0.0);
  office.scene.add(outroBoard);

  const lineActive = (i, t) => t >= L(i) && t <= Le(i);

  // Audio Cues
  cue(0.30, 'whoosh');
  cue(4.70, 'whoosh');
  cue(5.00, 'ding'); // Thought bubble pops up
  cue(7.20, 'alarm'); // Red UPI alert buzzer
  cue(10.60, 'sparkle'); // Apple Juice eureka reveal!
  cue(12.20, 'tock'); // Stunned pause
  cue(14.30, 'whoosh');
  cue(16.30, 'gulp'); // Straw slurp sound
  cue(17.50, 'thud'); // Deadpan comedic hit
  cue(18.00, 'sparkle'); // Nexora outro bloom

  // ---------------------------------------------------------------------------------
  // SHOT 0: Line 0 (0.00s - 4.40s)
  // Arthur: "Bro, with your current salary, which Apple product can you buy?"
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_0_arthur_question',
    at: 0.0,
    draw(lt, d, t, blit) {
      const k = clamp(lt / d);
      arthur.group.visible = true;
      leo.group.visible = false;
      chairArthur.visible = true;
      chairGuest.visible = false;
      desk.visible = true;
      mugArthur.visible = true;
      mugLeo.visible = false;
      thoughtBubble.visible = false;
      juiceBox.visible = false;
      outroBoard.visible = false;

      arthur.at(0, 0, -0.75);
      arthur.set({
        mood: 'sly',
        talk: talk(t, lineActive(0, t)),
        blink: blink(t),
        armR: [45, 30], // Holding coffee mug
        armL: [25, 20]
      });

      shoot(office.scene, [arthur],
        V3(0.08, 1.54, 1.55), V3(0.04, 1.50, 1.35),
        V3(0.0, 1.48, -0.75), null,
        k, LOOKS.closeUp
      );
      blit();
    }
  });

  // ---------------------------------------------------------------------------------
  // SHOT 1: Line 1 + UPI Calculation Beat (4.40s - 10.30s)
  // Leo: "Hmm... iPhone 16 is one point five lakhs. Let me check my UPI balance."
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_1_leo_calculate',
    at: cut(1),
    draw(lt, d, t, blit) {
      const k = clamp(lt / d);
      arthur.group.visible = false;
      leo.group.visible = true;
      chairArthur.visible = false;
      chairGuest.visible = true;
      desk.visible = true;
      mugArthur.visible = false;
      mugLeo.visible = true;
      thoughtBubble.visible = true;
      juiceBox.visible = false;
      outroBoard.visible = false;

      // Animate thought bubble & HUD
      thoughtBubble.position.set(0, 2.05, 0.90);
      thoughtBubble.rotation.set(0, Math.PI, 0);
      thoughtBubble.animate(t);

      const isShocked = t >= 7.20;
      leo.at(0, 0, 0.95);
      leo.set({
        mood: isShocked ? 'shock' : 'squint',
        talk: talk(t, lineActive(1, t)),
        sweat: isShocked,
        look: isShocked ? [0, 0] : [0.2, 0.6], // looking up at luxurious iPhone dream
        armR: isShocked ? [75, 45] : [115, 90], // Hand to chin thinking pose
        armL: [25, 20]
      });

      shoot(office.scene, [leo],
        V3(0.0, 1.62, -1.25), V3(0.0, 1.56, -1.05),
        V3(0.0, 1.52, 0.95), null,
        k, LOOKS.gagShot
      );
      blit();
    }
  });

  // ---------------------------------------------------------------------------------
  // SHOT 2: Line 2 (10.30s - 12.00s)
  // Leo: "Apple juice!" (Triumphant Desi smile, reveals 3D Apple Juice box)
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_2_apple_juice_reveal',
    at: cut(2),
    draw(lt, d, t, blit) {
      const k = eo(clamp(lt / d));
      arthur.group.visible = false;
      leo.group.visible = true;
      chairArthur.visible = false;
      chairGuest.visible = true;
      desk.visible = true;
      mugArthur.visible = false;
      mugLeo.visible = false;
      thoughtBubble.visible = false;
      juiceBox.visible = true;
      outroBoard.visible = false;

      // Juice box pops up cleanly on desk beside Leo with celebratory bounce
      const boxBounce = 1.14 + Math.sin(clamp(lt * 4, 0, Math.PI)) * 0.10;
      juiceBox.position.set(-0.25, boxBounce, 0.82);
      juiceBox.rotation.y = Math.PI - 0.20 + Math.sin(t * 3) * 0.04;

      leo.at(0, 0, 0.95);
      leo.set({
        mood: 'happy',
        talk: talk(t, lineActive(2, t)),
        armR: [80, 55], // Proudly gesturing toward juice box
        armL: [25, 20]
      });

      shoot(office.scene, [leo],
        V3(0.0, 1.62, -1.25), V3(0.0, 1.56, -1.05),
        V3(0.0, 1.52, 0.95), null,
        k, { ...LOOKS.gagShot, fov: is16x9 ? 42 : 46 }
      );
      blit();
    }
  });

  // ---------------------------------------------------------------------------------
  // SHOT 3: Line 3 (12.00s - 14.00s)
  // Arthur: "...the one litre carton?" (Stunned disbelief, slow deadpan blink)
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_3_arthur_disbelief',
    at: cut(3),
    draw(lt, d, t, blit) {
      const k = clamp(lt / d);
      arthur.group.visible = true;
      leo.group.visible = false;
      chairArthur.visible = true;
      chairGuest.visible = false;
      desk.visible = true;
      mugArthur.visible = true;
      mugLeo.visible = false;
      thoughtBubble.visible = false;
      juiceBox.visible = false;
      outroBoard.visible = false;

      arthur.at(0, 0, -0.75);
      arthur.set({
        mood: 'sly', // Deadpan, unimpressed stare
        talk: talk(t, lineActive(3, t)),
        blink: blink(t),
        armR: [50, 35], // Holding coffee mug frozen
        armL: [25, 20]
      });

      shoot(office.scene, [arthur],
        V3(0.08, 1.54, 1.45), V3(0.04, 1.50, 1.25),
        V3(0.0, 1.48, -0.75), null,
        k, LOOKS.closeUp
      );
      blit();
    }
  });

  // ---------------------------------------------------------------------------------
  // SHOT 4: Line 4 (14.00s - 18.00s)
  // Leo: "Ten rupee mini pack. If the canteen bhaiya gives discount." + Straw slurp!
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_4_leo_slurp_punchline',
    at: cut(4),
    draw(lt, d, t, blit) {
      const k = clamp(lt / d);
      arthur.group.visible = false;
      leo.group.visible = true;
      chairArthur.visible = false;
      chairGuest.visible = true;
      desk.visible = true;
      mugArthur.visible = false;
      mugLeo.visible = false;
      thoughtBubble.visible = false;
      juiceBox.visible = true;
      outroBoard.visible = false;

      const isSlurping = t >= 16.20 && t <= 17.40;

      // Bring juice box to chest level with straw reaching mouth
      if (isSlurping) {
        juiceBox.position.set(-0.05, 1.15, 0.86);
        juiceBox.rotation.y = Math.PI - 0.25;
      } else {
        juiceBox.position.set(-0.25, 1.14, 0.82);
        juiceBox.rotation.y = Math.PI - 0.20;
      }

      leo.at(0, 0, 0.95);
      leo.set({
        mood: isSlurping ? 'proud' : 'happy',
        talk: isSlurping ? 0 : talk(t, lineActive(4, t)),
        lean: isSlurping ? -0.06 : 0,
        armR: isSlurping ? [100, 75] : [75, 50],
        armL: [25, 20]
      });

      shoot(office.scene, [leo],
        V3(0.0, 1.60, -1.15), V3(0.0, 1.54, -0.95),
        V3(0.0, 1.50, 0.95), null,
        k, { ...LOOKS.closeUp, fov: is16x9 ? 40 : 44 }
      );
      blit();
    }
  });

  // ---------------------------------------------------------------------------------
  // SHOT 5: Nexora Visual Outro (18.00s - 21.74s)
  // ---------------------------------------------------------------------------------
  add({
    id: 'shot_5_nexora_outro',
    at: 18.00,
    draw(lt, d, t, blit) {
      const k = eo(clamp(lt / d));
      arthur.group.visible = false;
      leo.group.visible = false;
      chairArthur.visible = false;
      chairGuest.visible = false;
      desk.visible = false;
      mugArthur.visible = false;
      mugLeo.visible = false;
      thoughtBubble.visible = false;
      juiceBox.visible = false;
      outroBoard.visible = true;

      outroBoard.position.set(0.0, 1.52, 0.0);
      outroBoard.animate(t, 18.00);

      shoot(office.scene, [],
        V3(0.0, 1.56, 1.85), V3(0.0, 1.54, 1.65),
        V3(0.0, 1.50, 0.0), null,
        k, { ...LOOKS.standard, fov: is16x9 ? 34 : 48 },
        false
      );
      blit();
    }
  });

  return { shots: S, cues, duration: 21.74 };
}
