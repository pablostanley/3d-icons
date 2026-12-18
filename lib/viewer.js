import * as THREE from 'three';
import { GLTFLoader } from './GLTFLoader.js';

// camera turn and height, in degrees. left and right mean the way the icon faces
export const VIEWS = { front: [0, 0], left: [35, 16], right: [-35, 16], 'iso-left': [45, 35.264], 'iso-right': [-45, 35.264] };
const REST = .6, FAR = 9, RAD = Math.PI / 180, FLAT = 250, GLIDE = 9.5, HAND = 26, FILL = .847; // FLAT: from this far there's no perspective, that's the isometric look. FILL: how much of a PNG the icon takes up, same as the studio renders

// ---------- the studio: the same lights as the Blender scene that made the pictures, so both look alike ----------
const ROOM = .7; // how bright the room around the icon is
const LAMPS = [ // where, watts, size, color, how many rays
  { at: [-3.4, 5, 4.4], watts: 205, size: [3.6, 3.6], color: [1, .98, .95], n: 8 },
  { at: [4.6, .6, 3.8], watts: 85, size: [4, 4], color: [1, .97, .97], n: 4 },
  { at: [0, -4.2, 4], watts: 42, size: [5, 3], color: [1, .88, .78], n: 3 },
  { at: [2.4, 4, -4], watts: 80, size: [3, 3], color: [1, 1, 1], n: 4 },
  { at: [-4, 1, -3], watts: 30, size: [2, 4], color: [1, 1, 1], n: 3 },
];
const LOTS = matchMedia('(pointer: fine)').matches, COLS = LOTS ? 16 : 8, ROWS = 6, RAYS = COLS * ROWS, TILE = 256; // 96 directions the light comes from, each one with its own shadow. Half as many on a phone
const roomColor = y => { const k = Math.max(0, Math.min(1, ((y + 1) / 2 - .1) / .65)); return new THREE.Color('#cdb8b0').lerp(new THREE.Color('#fff'), k).multiplyScalar(ROOM) };
const glow = l => l.watts / (Math.PI * l.size[0] * l.size[1]); // how bright a lamp is to look at

/** every ray of light: where it comes from and what it brings */
function rays() {
  const out = [], many = l => l.n * (LOTS ? 2 : 1), room = RAYS - LAMPS.reduce((n, l) => n + many(l), 0), v = new THREE.Vector3();
  for (let k = 0; k < room; k++) { const y = 1 - 2 * (k + .5) / room, a = k * 2.39996, r = Math.sqrt(1 - y * y), c = roomColor(y).multiplyScalar(4 * Math.PI / room * 1e4); out.push([new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r).multiplyScalar(100), c]) }
  for (const l of LAMPS) {
    const at = new THREE.Vector3(...l.at), o = new THREE.Object3D(); o.position.copy(at); o.lookAt(0, 0, 0); o.updateMatrixWorld();
    for (let k = 0, n = many(l); k < n; k++) { const x = (k + .5) / n - .5, y = (k * .618 + .31) % 1 - .5; v.set(x * l.size[0], y * l.size[1], 0).applyMatrix4(o.matrixWorld); const c = new THREE.Color(...l.color).multiplyScalar(glow(l) * l.size[0] * l.size[1] / n * v.clone().normalize().dot(at.clone().normalize())); out.push([v.clone(), c]) }
  }
  return out;
}
// which tile of the shadow picture a ray uses, and where a point lands on it
const TILES = `
  vec3 tile(int i, vec3 from, vec3 p, float R) {
    vec3 u = normalize(cross(abs(from.y) < .99 ? vec3(0., 1., 0.) : vec3(1., 0., 0.), from)), v = cross(from, u);
    return vec3((vec2(i % ${COLS}, i / ${COLS}) + vec2(dot(p, u), dot(p, v)) / R * .5 + .5) / vec2(${COLS}., ${ROWS}.), .5 - .5 * dot(p, from) / R);
  }`;
/** can this device compare depths by itself? Some say they can, and then everything comes out in the shade */
function compares() {
  const gl = document.createElement('canvas').getContext('webgl2'); if (!gl) return true;
  const p = gl.createProgram(), add = (type, code) => { const s = gl.createShader(type); gl.shaderSource(s, '#version 300 es\nprecision highp float; ' + code); gl.compileShader(s); gl.attachShader(p, s) }, set = (k, v) => gl.texParameteri(gl.TEXTURE_2D, k, v);
  add(gl.VERTEX_SHADER, 'void main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0., 1.); }');
  add(gl.FRAGMENT_SHADER, 'uniform highp sampler2DShadow t; out vec4 c; void main() { c = vec4(texture(t, vec3(.5))); }'); gl.linkProgram(p); gl.useProgram(p);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, 4, 4); set(gl.TEXTURE_MIN_FILTER, gl.LINEAR); set(gl.TEXTURE_MAG_FILTER, gl.LINEAR); set(gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); set(gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
  gl.bindFramebuffer(gl.FRAMEBUFFER, gl.createFramebuffer()); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, gl.getParameter(gl.TEXTURE_BINDING_2D), 0); gl.clearDepth(1); gl.clear(gl.DEPTH_BUFFER_BIT); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.drawArrays(gl.TRIANGLES, 0, 3); const out = new Uint8Array(4); gl.readPixels(1, 1, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, out); gl.getExtension('WEBGL_lose_context')?.loseContext(); return out[0] > 200; // nothing is in the way, so it should be lit
}
const SEEN = { // how much of a lamp a point can see: the quick way, and by hand for the devices that can't
  quick: `uniform highp sampler2DShadow shade;
  float seen(vec3 at) { const vec2 d = vec2(1. / ${COLS * TILE}., 1. / ${ROWS * TILE}.); return .25 * (texture(shade, at + vec3(d.x, d.y, 0.)) + texture(shade, at + vec3(-d.x, d.y, 0.)) + texture(shade, at + vec3(d.x, -d.y, 0.)) + texture(shade, at - vec3(d.x, d.y, 0.))); }`,
  byHand: `uniform highp sampler2D shade;
  float lit1(ivec2 p, float z) { return step(z, texelFetch(shade, p, 0).r); }
  float seen(vec3 at) { vec2 q = at.xy * vec2(${COLS * TILE}., ${ROWS * TILE}.) - .5, f = fract(q); ivec2 p = ivec2(floor(q)); return mix(mix(lit1(p, at.z), lit1(p + ivec2(1, 0), at.z), f.x), mix(lit1(p + ivec2(0, 1), at.z), lit1(p + ivec2(1, 1), at.z), f.x), f.y); }` };
const LIGHT = `
  uniform vec3 rayFrom[${RAYS}]; uniform vec3 rayBrings[${RAYS}]; uniform float reach; uniform int many; varying vec3 spot; ${TILES}
  vec3 studio(vec3 normal, vec3 eye, PhysicalMaterial m, out vec3 shine, out float openness) {
    vec3 n = inverseTransformDirection(normal, viewMatrix), p = spot + n * reach * .011, lit = vec3(0.), lost = vec3(0.); shine = vec3(0.);
    for (int i = 0; i < many; i++) { // a number the compiler doesn't know, so it won't unroll this and take forever
      vec3 l = rayFrom[i] - spot; float d = dot(l, l); l *= inversesqrt(d); float c = dot(n, l); if (c <= 0.) continue;
      vec3 e = rayBrings[i] * c / d; float s = seen(tile(i, normalize(rayFrom[i]), p, reach) - vec3(0., 0., .002)); lit += e * s; lost += e * (1. - s);
      if (d < 999. && m.roughness > .2) shine += e * s * BRDF_GGX((viewMatrix * vec4(l, 0.)).xyz, eye, normal, m); // a lamp, not the room
    }
    openness = dot(lit, vec3(1.)) / max(1e-4, dot(lit + lost, vec3(1.)));
    return lit + lost * m.diffuseColor * .58 * smoothstep(-.05, .3, openness); // what's in the shade still gets some light back from its neighbors, in their color. Deep holes get less
  }`;

async function fetchModel(url, early) {
  const r = await (early || fetch(url));
  if (!r.ok) throw new Error(url + ' ' + r.status);
  return new GLTFLoader().parseAsync(await r.arrayBuffer(), '');
}

/** the box around everything that isn't see-through, in 0..1 of the picture */
function inkBox(source, w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(source, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data; let l = w, t = h, r = -1, b = -1;
  for (let j = 0, k = 3; j < h; j++) for (let i = 0; i < w; i++, k += 4) if (d[k] > 24) { if (i < l) l = i; if (i > r) r = i; if (j < t) t = j; if (j > b) b = j }
  return r < 0 ? null : { x: l / w, y: t / h, w: (r - l + 1) / w, h: (b - t + 1) / h };
}

/** where the picture's weight is, in 0..1, and how much of the frame it fills. Two pictures of the same thing can be lined up with it, to a fraction of a pixel */
export function weigh(source, w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(source, 0, 0, w, h);
  const d = g.getImageData(0, 0, w, h).data; let n = 0, x = 0, y = 0;
  for (let j = 0, k = 3; j < h; j++) for (let i = 0; i < w; i++, k += 4) if (d[k]) { n += d[k]; x += d[k] * (i + .5); y += d[k] * (j + .5) }
  return n ? { x: x / n / w, y: y / n / h, fill: n / 255 / w / h } : null;
}

export class Viewer {
  /** surface: the element people drag on. onturn(view or null): the angle changed, null when it was by hand */
  constructor(canvas, { surface = canvas, onturn } = {}) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
    r.setClearColor(0, 0);
    this.canvas = canvas; this.onturn = onturn; this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(16.6, 1, 1, 30);
    this.az = this.el = this.ta = this.te = this.va = this.ve = this.vn = 0; this.near = this.tn = 1 / FAR; this.pull = GLIDE; this.pan = { ...STILL }; this.w = this.h = this.half = 1; this.cy = 0; this.sharp = 2; this.pace = 0;
    this.t = 0; this.playing = !matchMedia('(prefers-reduced-motion: reduce)').matches; this.cache = new Map();
    this.lights(); this.hands(surface);
  }

  hands(surface) {
    let p = null, flick = 0, when = 0;
    surface.addEventListener('pointerdown', e => {
      if (e.button || e.target.closest('button, label, a, input')) return;
      p = [e.clientX, e.clientY]; flick = 0; surface.setPointerCapture(e.pointerId); surface.classList.add('held');
    });
    surface.addEventListener('pointermove', e => {
      if (!p) return;
      const dx = e.clientX - p[0], dy = e.clientY - p[1]; if (!dx && !dy) return;
      this.pull = HAND; this.ta -= dx * .5; this.te = Math.max(-80, Math.min(80, this.te + dy * .4));
      flick = flick * .6 + dx * .4; when = e.timeStamp; p = [e.clientX, e.clientY]; this.dirty = true; this.onturn?.(null);
    });
    for (const n of ['pointerup', 'pointercancel']) surface.addEventListener(n, e => {
      if (p && e.timeStamp - when < 60 && Math.abs(flick) > 2) { this.pull = GLIDE * .7; this.ta -= Math.max(-45, Math.min(45, flick * 3)) } // keeps going a little when you let go
      p = null; surface.classList.remove('held');
    });
  }

  lights() {
    // what the icon reflects: the room, and the lamps in it
    const env = new THREE.Scene(), g = new THREE.SphereGeometry(20, 48, 32), c = [];
    for (let i = 0; i < g.attributes.position.count; i++) { const k = roomColor(g.attributes.position.getY(i) / 20); c.push(k.r, k.g, k.b) }
    g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); env.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    const lamps = LAMPS.map(l => { const m = new THREE.Mesh(new THREE.PlaneGeometry(...l.size), new THREE.MeshBasicMaterial({ color: new THREE.Color(...l.color).multiplyScalar(glow(l)) })); m.position.set(...l.at); m.lookAt(0, 0, 0); return m });
    const pm = new THREE.PMREMGenerator(this.r), take = () => pm.fromScene(env, 0, .1, 60).texture; this.scene.environment = take(); env.add(...lamps); this.shiny = take(); pm.dispose(); // soft things get the lamps ray by ray, glass reflects their picture
    // the light that falls on it, with its shadows
    const t = this.shadeMap = new THREE.WebGLRenderTarget(COLS * TILE, ROWS * TILE, { depthTexture: new THREE.DepthTexture(COLS * TILE, ROWS * TILE, THREE.UnsignedIntType), format: THREE.RedFormat });
    this.quick = compares(); if (this.quick) { t.depthTexture.compareFunction = THREE.LessEqualCompare; t.depthTexture.minFilter = t.depthTexture.magFilter = THREE.LinearFilter }
    this.u = { rayFrom: { value: Array.from({ length: RAYS }, () => new THREE.Vector3()) }, rayBrings: { value: Array.from({ length: RAYS }, () => new THREE.Vector3()) }, reach: { value: 1.8 }, many: { value: RAYS }, shade: { value: t.depthTexture } };
    this.rays = rays(); this.dark = new THREE.Scene(); this.dark.matrixWorldAutoUpdate = false; this.eye = new THREE.Camera();
    this.ink = new THREE.ShaderMaterial({ colorWrite: false, side: THREE.DoubleSide, uniforms: { rayFrom: this.u.rayFrom, reach: this.u.reach }, fragmentShader: 'void main() {}',
      vertexShader: `uniform vec3 rayFrom[${RAYS}]; uniform float reach; ${TILES} void main() { int i = gl_InstanceID; gl_Position = vec4(tile(i, normalize(rayFrom[i]), (modelMatrix * vec4(position, 1.)).xyz, reach) * 2. - 1., 1.); }` });
  }
  /** our own light in place of the plain one */
  dress(m) {
    if (m.dressed) return; m.dressed = true;
    if (m.sheenColor && Math.max(m.sheenColor.r, m.sheenColor.g, m.sheenColor.b) > .5) m.sheen = .1; // Blender writes the color of the sheen, and leaves out how little of it there is
    if (m.specularIntensity < 1) { m.specularColor.multiplyScalar(m.specularIntensity); m.specularIntensity = 1 } // same shine face on, and full at the edges, the way Blender does it
    if (m.roughness < .2) { m.envMap = this.shiny; m.envMapRotation = this.scene.environmentRotation }
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 spot;').replace('#include <project_vertex>', '#include <project_vertex>\nspot = (modelMatrix * vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + SEEN[this.quick ? 'quick' : 'byHand'] + LIGHT).replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'vec3 shine; float openness; iblIrradiance += studio(geometryNormal, geometryViewDir, material, shine, openness); reflectedLight.directSpecular += shine;') + '\nradiance *= mix(.3, 1., openness);');
    };
    m.customProgramCacheKey = () => 'studio';
  }
  /** redraws the shadows, all of them in one go, when something moved */
  shade() {
    const a = this.az * RAD, rig = a - Math.sin(a); // the lights stay put for the five views, and come along when you go round the back
    if (!this.moved && Math.abs(rig - this.rig) < .002) return;
    this.moved = false; this.rig = this.scene.environmentRotation.y = rig; this.model.updateMatrixWorld();
    this.rays.forEach(([from, brings], k) => { this.u.rayFrom.value[k].copy(from).applyAxisAngle(UP, rig); this.u.rayBrings.value[k].set(brings.r, brings.g, brings.b) });
    this.r.setRenderTarget(this.shadeMap); this.r.render(this.dark, this.eye); this.r.setRenderTarget(null);
  }

  has(url) { return this.cache.has(url) }
  /** starts getting a model, so it's here when it's needed. early: a download that's already on its way */
  get(url, early) { if (!this.cache.has(url)) { const job = fetchModel(url, early); this.cache.set(url, job); job.catch(() => this.cache.delete(url)) } return this.cache.get(url) }

  /** resolves true when the model is ready to show, false when another one was asked for meanwhile */
  async load(url) {
    this.want = url; const g = await this.get(url);
    if (this.want !== url) return false;
    if (this.model) this.scene.remove(this.model);
    this.model = g.scene; this.scene.add(g.scene); this.dark.clear();
    g.scene.traverse(o => {
      if (!o.isMesh) return; o.frustumCulled = false; this.dress(o.material);
      const k = new THREE.InstancedBufferGeometry(); k.index = o.geometry.index; k.setAttribute('position', o.geometry.attributes.position); k.instanceCount = RAYS;
      const m = new THREE.Mesh(k, this.ink); m.frustumCulled = false; m.matrixAutoUpdate = false; m.matrixWorldAutoUpdate = false; m.matrixWorld = o.matrixWorld; this.dark.add(m);
    });
    this.mix = new THREE.AnimationMixer(g.scene); this.len = 0; this.at = NaN; this.moved = true;
    for (const c of g.animations) { const a = this.mix.clipAction(c); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.play(); this.len = Math.max(this.len, c.duration) }
    this.t = -.35; this.fit(); this.size(); await this.r.compileAsync(this.scene, this.cam); if (this.want !== url) return false;
    this.draw();
    return true;
  }

  /** glide to one of the views, or go there at once */
  view(n, now) {
    const [a, e] = VIEWS[n] || VIEWS.front, d = ((a - this.ta) % 360 + 540) % 360 - 180;
    this.pull = GLIDE; this.ta += d; this.te = e; this.tn = 1 / (n.startsWith('iso') ? FLAT : FAR); this.dirty = true;
    if (now) { this.az = this.ta; this.el = this.te; this.near = this.tn; this.va = this.ve = this.vn = 0 }
    this.onturn?.(n);
  }

  /** points the camera. The icon's middle is lined up by shifting the picture, like the studio camera does, so the perspective is the same */
  aim(aspect = this.w / this.h || 1, room = 1, pan = this.pan) {
    const c = this.cam, a = this.az * RAD, e = this.el * RAD, far = 1 / this.near, half = this.half * room * Math.max(1, 1 / aspect);
    c.position.set(far * Math.sin(a) * Math.cos(e), far * Math.sin(e), far * Math.cos(a) * Math.cos(e)); c.lookAt(0, 0, 0);
    c.near = far - 4; c.far = far + 4; c.aspect = aspect; c.fov = 2 * Math.atan(half / far) / RAD; c.updateProjectionMatrix();
    const m = c.projectionMatrix.elements; m[0] *= pan.z; m[5] *= pan.z; m[8] = -pan.x; m[9] = pan.z * this.cy * Math.cos(e) / half - pan.y; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
  }
  draw() { this.dirty = false; this.aim(); this.shade(); this.r.render(this.scene, this.cam) }

  size(force) {
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (!w || !h || (!force && this.w === w && this.h === h)) return;
    this.w = w; this.h = h; this.r.setPixelRatio(Math.min(this.sharp, devicePixelRatio)); this.r.setSize(w, h, false); this.dirty = true;
  }

  start() {
    let last = performance.now();
    const tick = now => {
      this.raf = requestAnimationFrame(tick); const gap = (now - last) / 1000, dt = Math.min(.05, gap); last = now;
      const spring = (x, v, to) => { const w = this.pull, k = Math.exp(-w * dt), d = x - to, c = v + w * d; return [to + (d + c * dt) * k, (v - w * c * dt) * k] }; // starts soft, ends soft
      const moving = Math.abs(this.ta - this.az) + Math.abs(this.te - this.el) + Math.abs(this.va) + Math.abs(this.ve) + Math.abs(this.tn - this.near) * 100 > .02;
      if (moving) { [this.az, this.va] = spring(this.az, this.va, this.ta); [this.el, this.ve] = spring(this.el, this.ve, this.te); [this.near, this.vn] = spring(this.near, this.vn, this.tn) }
      if (this.move) { const k = Math.min(1, (now - (this.move.at ??= now)) / 900), e = k < .5 ? 4 * k ** 3 : 1 - (2 - 2 * k) ** 3 / 2; for (const x in STILL) this.pan[x] = this.move.from[x] + (STILL[x] - this.move.from[x]) * e; this.dirty = true; if (k === 1) this.move = null }
      if (this.playing && this.len) { this.t = this.t + dt; if (this.t > this.len + REST) this.t -= this.len + REST; this.seek(Math.max(0, Math.min(this.t, this.len))) }
      this.size();
      if (this.model && (moving || this.dirty || this.moved)) { this.draw(); this.pace += (Math.min(.1, gap) - this.pace) * .03; if (this.pace > .032 && this.sharp > 1) { this.sharp -= .5; this.pace = 0; this.size(true) } } // too slow? a little less sharp
    };
    cancelAnimationFrame(this.raf); this.raf = requestAnimationFrame(tick);
  }
  stop() { cancelAnimationFrame(this.raf) }

  fit() { // leave room for the biggest moment of the move, so nothing gets cut off
    const b = new THREE.Box3(), m = new THREE.Box3(), s = new THREE.Sphere(); let far = 0;
    for (let k = 0; k <= 14; k++) { this.seek(this.len * k / 14); this.model.updateMatrixWorld(true); m.setFromObject(this.model); b.union(m); this.model.traverse(o => { if (!o.isMesh) return; if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); s.copy(o.geometry.boundingSphere).applyMatrix4(o.matrixWorld); far = Math.max(far, s.center.length() + s.radius) }) }
    this.seek(0); this.cy = (b.min.y + b.max.y) / 2 * .4; this.u.reach.value = far * 1.02;
    this.half = Math.max(1.3, Math.max(b.max.y - this.cy, this.cy - b.min.y) * 1.06, Math.max(-b.min.x, b.max.x) * 1.06); this.w = 0;
  }
  seek(t) { // every part follows one clock, so nothing drifts or snaps at the end
    if (!this.mix || t === this.at) return; this.at = t; this.moved = true;
    for (const a of this.mix._actions) { a.paused = false; a.enabled = true; a.time = Math.min(t, a.getClip().duration) }
    this.mix.update(0);
  }
  play(on) { this.playing = on; this.dirty = true }

  /** puts the icon exactly on top of the still picture of it (weighed, in 0..1 of the canvas). settle() then takes it to its own place, softly */
  cover(still) {
    this.over = STILL; this.move = null; this.pan = { ...STILL }; this.draw(); if (!still) return;
    const c = this.canvas, k = Math.min(1, 900 / Math.max(c.width, c.height)), b = weigh(c, Math.round(c.width * k), Math.round(c.height * k)); if (!b) return;
    const z = Math.sqrt(still.fill / b.fill), x = q => q.x * 2 - 1, y = q => 1 - q.y * 2;
    this.pan = { z, x: x(still) - z * x(b), y: y(still) - z * y(b) }; this.over = { ...this.pan }; this.draw();
  }
  settle() { this.move = { from: { ...this.pan } } }

  /** a square PNG of what is on screen, clear background, the icon centered and as big as in the studio renders */
  shot(size) {
    const r = this.r, cam = this.cam, most = Math.min(4096, r.capabilities.maxTextureSize), px = Math.min(size <= 1024 ? size * 2 : size, most), pose = this.playing ? 0 : Math.max(0, Math.min(this.t, this.len));
    this.seek(pose); this.shade(); r.setPixelRatio(1); const take = (px, pan) => { r.setSize(px, px, false); this.aim(1, 1.5, pan); r.render(this.scene, cam) };
    take(800, STILL); const b = inkBox(this.canvas, 800, 800) || { x: 0, y: 0, w: 1, h: 1 }, z = FILL / Math.max(b.w, b.h);
    take(px, { z, x: -((b.x + b.w / 2) * 2 - 1) * z, y: -(1 - (b.y + b.h / 2) * 2) * z });
    const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(this.canvas, 0, 0, size, size);
    this.size(true); this.draw(); // back to normal before anyone can see it
    return new Promise((yes, no) => c.toBlob(f => f ? yes(f) : no(new Error('no picture')), 'image/png'));
  }
}
const UP = new THREE.Vector3(0, 1, 0), STILL = { z: 1, x: 0, y: 0 };
