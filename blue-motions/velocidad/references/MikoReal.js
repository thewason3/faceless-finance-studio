import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

/** Crisp 2-step Miko comic cel-shading ramp */
function makeMikoToonRamp() {
  const data = new Uint8Array([
    135, 130, 161, 255,
    135, 130, 161, 255,
    255, 255, 255, 255,
    255, 255, 255, 255,
    255, 255, 255, 255,
  ]);
  const tex = new THREE.DataTexture(data, 5, 1, THREE.RGBAFormat);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.needsUpdate = true;
  return tex;
}

/** Inverted-hull skinned ink outline material (uniform bold black comic outline!) */
function makeInkOutlineMat(thickness = 0.0055) {
  const mat = new THREE.MeshBasicMaterial({
    color: 0x161220,
    side: THREE.BackSide,
  });
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uThickness = { value: thickness };
    shader.vertexShader = 'uniform float uThickness;\n' + shader.vertexShader;
    shader.vertexShader = shader.vertexShader.replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
       transformed += normalize(objectNormal) * uThickness;`
    );
  };
  return mat;
}

/**
 * Live 512x512 Miko 2D Comic Face Canvas
 * Features: pupil darting/dilation, eye squash-stretch on shock, brow asymmetry,
 * vowel-shaped audio lip-sync, and comic reaction accents (sweatDrop, blush).
 */
class MikoFaceCanvas {
  constructor() {
    this.canvas = document.createElement('canvas');
    this.canvas.width = 512;
    this.canvas.height = 512;
    this.ctx = this.canvas.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.canvas);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.tex.flipY = false;
    this.draw({ mood: 'smirk', blink: 0, mouthOpen: 0 });
  }

  draw({
    mood = 'smirk',
    blink = 0,
    mouthOpen = 0,
    lookX = 0,
    lookY = 0,
    sweatDrop = 0,
    blush = 0, spark = false,
  }) {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, 512, 512);
    const INK = '#161220';

    // Subtle cartoon cheek blush if active
    if (blush > 0.05) {
      ctx.save();
      ctx.fillStyle = `rgba(244, 114, 140, ${(0.35 * blush).toFixed(2)})`;
      ctx.beginPath(); ctx.ellipse(122, 290, 32, 16, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.ellipse(390, 290, 32, 16, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    // Expressive dark oval eyes with white glint + shock dilation!
    const drawEye = (ex, ey, isRight) => {
      ctx.save();
      ctx.translate(ex + lookX * 18, ey + lookY * 14);
      if (blink > 0.72) {
        ctx.strokeStyle = INK; ctx.lineWidth = 15; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(-26, 0); ctx.quadraticCurveTo(0, -14, 26, 0); ctx.stroke();
      } else {
        const shockScale = mood === 'surprised' ? 1.24 : 1.0;
        const scaleY = Math.max(0.18, (1.0 - blink * 0.85) * shockScale);
        ctx.scale(mood === 'surprised' ? 1.15 : 1.0, scaleY);

        if (mood === 'surprised') {
          // Wide comic sclera ring + tiny shocked pupil!
          ctx.fillStyle = '#FFFFFF';
          ctx.strokeStyle = INK; ctx.lineWidth = 11;
          ctx.beginPath(); ctx.ellipse(0, 0, 32, 40, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.fillStyle = INK;
          ctx.beginPath(); ctx.ellipse(lookX * 4, lookY * 4, 12, 15, 0, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = '#FFFFFF';
          ctx.beginPath(); ctx.arc(lookX * 4 - 4, lookY * 4 - 5, 4.5, 0, Math.PI * 2); ctx.fill();
        } else {
          ctx.fillStyle = INK;
          ctx.beginPath();
          ctx.ellipse(0, 0, 26, 37, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#FFFFFF';
          ctx.beginPath();
          ctx.arc(-8, -12, 9.5, 0, Math.PI * 2);
          ctx.fill();
          ctx.beginPath();
          ctx.arc(8, 12, 4.0, 0, Math.PI * 2);
          ctx.fill();

          if(spark){
            ctx.shadowBlur=21;ctx.shadowColor='#19dfff';ctx.fillStyle='#0daeff'
            ctx.beginPath();ctx.ellipse(0,1,17,28,0,0,Math.PI*2);ctx.fill()
            ctx.fillStyle='#d6ffff';ctx.beginPath();ctx.ellipse(0,0,8,21,0,0,Math.PI*2);ctx.fill()
            ctx.shadowBlur=0
          }
          if (mood === 'cocky') {
            ctx.fillStyle = '#EAE5F4';
            ctx.fillRect(-34, -46, 68, 25);
            ctx.strokeStyle = INK; ctx.lineWidth = 11;
            ctx.beginPath();
            ctx.moveTo(-30, -20 + (isRight ? -4 : 4));
            ctx.lineTo(30, -20 + (isRight ? 4 : -4));
            ctx.stroke();
          }
        }
      }
      ctx.restore();
    };

    drawEye(172, 224, false);
    drawEye(340, 224, true);

    // Expressive asymmetric eyebrows
    ctx.strokeStyle = INK; ctx.lineWidth = 17; ctx.lineCap = 'round';
    const bLift = mood === 'surprised' ? 36 : (mood === 'grit' ? -12 : 0);
    const bTilt = mood === 'grit' ? 20 : (mood === 'surprised' ? -16 : (mood === 'cocky' ? 8 : 0));

    ctx.save();
    ctx.translate(172, 144 - bLift);
    ctx.rotate((bTilt * Math.PI) / 180);
    ctx.beginPath(); ctx.moveTo(-36, 4); ctx.quadraticCurveTo(0, -16, 36, 4); ctx.stroke();
    ctx.restore();

    ctx.save();
    ctx.translate(340, 144 - bLift - (mood === 'cocky' || mood === 'smirk' ? 12 : 0));
    ctx.rotate((-bTilt * Math.PI) / 180);
    ctx.beginPath(); ctx.moveTo(-36, 4); ctx.quadraticCurveTo(0, -16, 36, 4); ctx.stroke();
    ctx.restore();

    // Expressive vowel-shaped lip-sync & mood mouths
    ctx.save();
    ctx.translate(256, 352);
    ctx.strokeStyle = INK; ctx.lineWidth = 15; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    if (mouthOpen > 0.08) {
      const h = 16 + mouthOpen * 54;
      const w = 30 + mouthOpen * 32;
      ctx.fillStyle = '#541A28';
      ctx.beginPath();
      ctx.ellipse(0, 6, w, h, 0, 0, Math.PI * 2);
      ctx.fill();
      // Upper cartoon teeth bar when talking loudly
      if (mouthOpen > 0.35) {
        ctx.save();
        ctx.clip();
        ctx.fillStyle = '#FFFFFF';
        ctx.fillRect(-w, 6 - h, w * 2, h * 0.42);
        ctx.restore();
      }
      // Tongue
      ctx.fillStyle = '#DF5B72';
      ctx.beginPath();
      ctx.ellipse(0, 6 + h * 0.48, w * 0.58, h * 0.34, 0, 0, Math.PI * 2);
      ctx.fill();
      // Crisp outer mouth stroke
      ctx.beginPath();
      ctx.ellipse(0, 6, w, h, 0, 0, Math.PI * 2);
      ctx.stroke();
    } else if (mood === 'surprised') {
      ctx.fillStyle = '#541A28';
      ctx.beginPath(); ctx.ellipse(0, 8, 30, 44, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (mood === 'grit') {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.roundRect(-60, -18, 120, 44, 14); ctx.fill(); ctx.stroke();
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(-56, 4); ctx.lineTo(56, 4);
      ctx.moveTo(-20, -17); ctx.lineTo(-20, 25);
      ctx.moveTo(20, -17); ctx.lineTo(20, 25);
      ctx.stroke();
    } else {
      // Confident Miko asymmetric smirk
      ctx.beginPath();
      ctx.moveTo(-42, 4);
      ctx.quadraticCurveTo(4, 28, 54, -12);
      ctx.stroke();
    }
    ctx.restore();

    // Classic anime/comic sweat-drop on temple when shocked or awkward!
    if (sweatDrop > 0.05) {
      ctx.save();
      ctx.translate(422, 130 + (1 - sweatDrop) * 28);
      ctx.globalAlpha = Math.min(1, sweatDrop * 1.4);
      ctx.fillStyle = '#60A5FA';
      ctx.strokeStyle = INK; ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.moveTo(0, -28);
      ctx.bezierCurveTo(22, 6, 22, 28, 0, 28);
      ctx.bezierCurveTo(-22, 28, -22, 6, 0, -28);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath(); ctx.arc(-5, 8, 5, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    this.tex.needsUpdate = true;
  }
}

export async function loadMikoReal(url, shadowTex, scale = 1.15) {
  const loader = new GLTFLoader();
  const gltf = await loader.loadAsync(url);
  const model = gltf.scene;
  model.scale.setScalar(scale);

  const toonRamp = makeMikoToonRamp();
  const faceCanvas = new MikoFaceCanvas();
  const outlineMatBody = makeInkOutlineMat(0.0027);
  const outlineMatHead = makeInkOutlineMat(0.0055);

  const PALETTE = {
    MikoSkin:  0xEAE5F4,
    MikoTank:  0xE5AB34,
    MikoJeans: 0x263A60,
    MikoWrap:  0xEFE8D8,
    MikoShoe:  0xF4F6FA,
  };

  const toOutline = [];
  model.traverse((obj) => {
    if (!obj.isMesh) return;
    if (obj.name.includes('MikoFace')) {
      obj.material = new THREE.MeshBasicMaterial({
        map: faceCanvas.tex,
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -4,
      });
      return;
    }
    const convertMat = (m) => {
      if (m.map) {
        m.map.colorSpace = THREE.SRGBColorSpace;
        return new THREE.MeshToonMaterial({ color: 0xffffff, map: m.map, gradientMap: toonRamp });
      }
      const col = PALETTE[m.name] ?? (m.color ? m.color.getHex() : 0xEAE5F4);
      return new THREE.MeshToonMaterial({ color: col, vertexColors: !!obj.geometry.attributes.color, gradientMap: toonRamp });
    };
    if (Array.isArray(obj.material)) obj.material = obj.material.map(convertMat);
    else if (obj.material) obj.material = convertMat(obj.material);

    if (obj.isSkinnedMesh) toOutline.push(obj);
  });

  for (const sm of toOutline) {
    const isHead = sm.name.includes('Head') || sm.name.includes('Swirl');
    const outline = new THREE.SkinnedMesh(sm.geometry, isHead ? outlineMatHead : outlineMatBody);
    outline.bind(sm.skeleton, sm.bindMatrix);
    outline.frustumCulled = false;
    sm.parent.add(outline);
  }

  const group = new THREE.Group();
  group.add(model);

  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(1.45 * scale, 1.45 * scale),
    new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.025;
  group.add(shadow);

  const mixer = new THREE.AnimationMixer(model);
  const actions = {};
  for (const clip of gltf.animations) {
    actions[clip.name] = mixer.clipAction(clip);
  }

  const setTimeWrapped = (act, tSec, clampEnd = false) => {
    const d = act.getClip().duration || 1.0;
    act.time = clampEnd ? Math.max(0, Math.min(d - 0.001, tSec)) : (((tSec % d) + d) % d);
  };

  return {
    group, model, mixer, actions, faceCanvas, baseScale: scale,
    /** Play a single named clip deterministically at tSec */
    setClipTime(name, tSec, clampEnd = false) {
      for (const [k, act] of Object.entries(actions)) {
        if (k === name) {
          act.enabled = true;
          act.setEffectiveWeight(1.0);
          act.play();
          setTimeWrapped(act, tSec, clampEnd);
        } else {
          act.setEffectiveWeight(0.0);
          act.stop();
        }
      }
      mixer.update(0);
    },
    /** Smoothly cross-fade between two clips (alpha 0..1) — zero robotic snapping! */
    blendClips(fromName, tFrom, toName, tTo, alpha, clampTo = false) {
      const w = Math.max(0, Math.min(1, alpha));
      for (const [k, act] of Object.entries(actions)) {
        if (k === fromName && w < 0.999) {
          act.enabled = true;
          act.setEffectiveWeight(1.0 - w);
          act.play();
          setTimeWrapped(act, tFrom, false);
        } else if (k === toName && w > 0.001) {
          act.enabled = true;
          act.setEffectiveWeight(w);
          act.play();
          setTimeWrapped(act, tTo, clampTo);
        } else {
          act.setEffectiveWeight(0.0);
          act.stop();
        }
      }
      mixer.update(0);
    },
    /** Volume-preserving cartoon squash & stretch (positive = stretch tall, negative = squash wide) */
    setSquash(amount) {
      const sy = 1.0 + amount;
      const sxz = 1.0 / Math.sqrt(Math.max(0.5, sy));
      model.scale.set(scale * sxz, scale * sy, scale * sxz);
    },
    setExpression(opts) {
      faceCanvas.draw(opts);
    }
  };
}
