// The live part of the page: the sample part as FreeCAD computed it, drawn with plain WebGL 2.
// Every step of its history is a small mesh in part.bin (made by tools/web_part.py).
const D2R = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t
export const HOME = { yaw: -45 * D2R, pitch: 35.264 * D2R }
const EASE = t => 1 - Math.pow(1 - t, 3)

const GROW = `
uniform vec3 uFrom, uAlong; uniform float uDeep, uStretch;
vec3 grown(vec3 p, float fresh) {
  if (fresh < .5 || uDeep < -.5) return p;
  float d = dot(p - uFrom, uAlong);
  return p + uAlong * (min(d * uStretch, uDeep) - d);
}`
const VIEW = `
uniform vec3 uRight, uUp, uEye, uTarget; uniform vec4 uFrame;   // scale x, y and shift x, y in clip space
vec4 seen(vec3 p, float nearer) { p -= uTarget; return vec4(dot(p, uRight) * uFrame.x + uFrame.z, dot(p, uUp) * uFrame.y + uFrame.w, -(dot(p, uEye) + nearer) / 900., 1.); }`
const HEAD = '#version 300 es\nprecision highp float;\n'

const SOLID_V = HEAD + VIEW + GROW + `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aI; layout(location=2) in vec3 aN;
out vec3 vP, vN; flat out vec2 vI;
void main() { vP = grown(aP * .01, aI.y); vN = aN; vI = aI; gl_Position = seen(vP, 0.); }`
const SOLID_F = HEAD + `
uniform vec3 uEye, uUp, uRight, uBody, uBlue; uniform float uNew, uCut, uFace, uHover, uDim; in vec3 vP, vN; flat in vec2 vI; out vec4 oC;
void main() {
  if (vP.x > uCut) discard;
  vec3 n = normalize(vN);
  if (!gl_FrontFacing && uCut < 500.) {      // the inside seen through the cut: that is the cut face itself, hatched
    vec3 q = vP + uEye * ((uCut - vP.x) / max(uEye.x, 1e-3));
    float w = fwidth(q.y + q.z) * .8, h = abs(fract((q.y + q.z) / 3.4) - .5) * 3.4;
    vec3 c = mix(uBody * .62 + vec3(.1, .02, 0.), uBody * 1.12, .25);
    oC = vec4(mix(vec3(1., .435, .38), c, smoothstep(.22 - w, .22 + w, h)) * uDim, 1.);
    return;
  }
  if (!gl_FrontFacing) n = -n;
  float key = max(dot(n, normalize(uEye * .55 + uUp * .75 - uRight * .45)), 0.), fill = max(dot(n, normalize(uEye * .6 + uRight * .8)), 0.);
  float up = n.z * .5 + .5, rim = pow(1. - max(dot(n, uEye), 0.), 3.);
  vec3 c = uBody * (.36 + .47 * key + .15 * fill + .17 * up) + rim * .05;
  c += pow(max(dot(n, normalize(uEye + uUp * .9 - uRight * .5)), 0.), 60.) * .13;
  c = mix(c, uBlue * (.62 + .5 * key), uNew * vI.y);
  if (abs(vI.x - uFace) < .5) c = mix(c, uBlue * (.75 + .4 * key), uHover);
  oC = vec4(c * uDim, 1.);
}`
const LINE_V = HEAD + VIEW + GROW + `
layout(location=0) in vec3 aA; layout(location=1) in vec3 aB; layout(location=2) in float aNew;
uniform vec2 uPx; uniform float uWide, uNear; out float vX, vSide; flat out float vFresh;
void main() {
  vec3 a = grown(aA * .01, aNew), b = grown(aB * .01, aNew);
  vec4 p = seen(a, uNear), q = seen(b, uNear);
  vec2 d = (q.xy - p.xy) / uPx; float l = length(d); d = l > 1e-4 ? d / l : vec2(1., 0.);
  float end = float(gl_VertexID & 1), side = float(gl_VertexID >> 1) * 2. - 1., w = uWide * .5 + .6;
  gl_Position = mix(p, q, end);
  gl_Position.xy += (vec2(-d.y, d.x) * side * w + d * (end * 2. - 1.) * uWide * .35) * uPx;
  vX = mix(a.x, b.x, end); vSide = side * w; vFresh = aNew;
}`
const LINE_F = HEAD + `
uniform vec4 uInk; uniform float uWide, uCut; in float vX, vSide; flat in float vFresh; out vec4 oC;
void main() { if (vX > uCut + .02) discard; float a = clamp(uWide * .5 + .5 - abs(vSide), 0., 1.) * uInk.a; oC = vec4(uInk.rgb * a, a); }`
const FLOOR_V = HEAD + VIEW + `
uniform float uHalf, uLow; out vec2 vQ; void main() { vQ = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; vQ *= uHalf; gl_Position = seen(vec3(vQ, uLow), 0.); }`
const FLOOR_F = HEAD + `
uniform sampler2D uShade; uniform vec3 uLine, uPlate; uniform float uBed, uGrid, uDark, uUnder; in vec2 vQ; out vec4 oC;
float line(vec2 q, float step, float wide) { vec2 g = abs(fract(q / step - .5) - .5) * step, w = fwidth(q); vec2 a = clamp(wide - g / w, 0., 1.); return max(a.x, a.y); }
void main() {
  float far = length(vQ), a = 0.; vec3 c = uLine;
  a = line(vQ, 20., .9) * uGrid * smoothstep(330., 60., far) * (1. - uBed);
  vec2 e = abs(vQ); float in_ = max(e.x, e.y), w = fwidth(in_);
  if (uBed > 0. && in_ < 128.) {
    float g = line(vQ, 10., .7) * .16 + line(vQ, 50., 1.) * .22, border = smoothstep(126.6 - w, 126.6, in_);
    vec3 plate = mix(uPlate, uLine, clamp(g + border * .7, 0., 1.));
    c = plate; a = uBed * .94;
  }
  float s = texture(uShade, vQ / 240. + .5).r * uDark * (1. - uUnder);
  float out_ = s + a * (1. - s);
  oC = vec4(c * a * (1. - s), out_);
}`
const TOP_V = HEAD + GROW + `
layout(location=0) in vec3 aP; layout(location=1) in vec2 aI; out float vH;
void main() { vec3 p = grown(aP * .01, aI.y); vH = p.z; gl_Position = vec4(p.xy / 120. + vec2(p.z, -p.z) * .0012, 0., 1.); }`
const TOP_F = HEAD + 'in float vH; out vec4 oC; void main() { oC = vec4(1.); }'
const BLUR_V = HEAD + 'out vec2 vT; void main() { vT = vec2(gl_VertexID & 1, gl_VertexID >> 1); gl_Position = vec4(vT * 2. - 1., 0., 1.); }'
const BLUR_F = HEAD + `
uniform sampler2D uT; uniform vec2 uD; in vec2 vT; out vec4 oC;
void main() { float s = 0., k = 0.; for (float i = -8.; i <= 8.; i++) { float w = exp(-i * i / 26.); s += texture(uT, vT + uD * i).r * w; k += w; } oC = vec4(s / k); }`

const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255)

export async function load(base) {
  const [about, bin] = await Promise.all([fetch(base + 'part.json').then(r => r.json()), fetch(base + 'part.bin').then(r => r.arrayBuffer())])
  return { about, bin }
}

export class Stage {
  constructor(canvas, { about, bin }, { calm = false } = {}) {
    const gl = this.gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: 'low-power' })
    if (!gl) throw new Error('no WebGL 2')
    Object.assign(this, { canvas, calm, step: 12, from: 12, t: 1, height: 24, cut: 600, cutGoal: 600, bed: 0, bedGoal: 0, glow: 0, hover: 0, face: -1, faceGoal: -1, frame: null, listeners: [], dirty: true })
    this.cam = { ...HOME, zoom: 1, x: 0, y: 0, z: 26, px: 0, py: 0 }
    this.goal = { ...this.cam }
    this.spin = 0
    this.steps = about.map(s => ({ ...s, ...this.upload(s, bin) }))
    this.bin = bin
    this.programs = { solid: this.link(SOLID_V, SOLID_F), line: this.link(LINE_V, LINE_F), floor: this.link(FLOOR_V, FLOOR_F), top: this.link(TOP_V, TOP_F), blur: this.link(BLUR_V, BLUR_F) }
    this.none = gl.createVertexArray()
    this.shade = [this.target(256), this.target(256)]
    this.look = { body: rgb('#A9B4C2'), edge: [...rgb('#1B2027'), 1], sketch: [...rgb('#6CAEFF'), 1], blue: rgb('#4C97FF'), line: [1, 1, 1], grid: .05, plate: rgb('#25292D'), dark: .5 }
    this.area = { x: 0, y: 0, w: 1, h: 1 }
    new ResizeObserver(() => this.resize()).observe(canvas)
    this.visible = true
    new IntersectionObserver(e => { this.visible = e[0].isIntersecting; this.wake() }).observe(canvas)
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.dead = true })
    this.resize()
  }

  link(v, f) {
    const gl = this.gl, p = gl.createProgram()
    for (const [kind, text] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) {
      const s = gl.createShader(kind)
      gl.shaderSource(s, text); gl.compileShader(s); gl.attachShader(p, s)
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s))
    }
    gl.linkProgram(p)
    const at = {}
    for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; at[n] = gl.getUniformLocation(p, n) }
    return { p, at }
  }

  upload(s, bin) {
    const gl = this.gl, out = {}
    const buffer = (kind, [from, size]) => { const b = gl.createBuffer(); gl.bindBuffer(kind, b); gl.bufferData(kind, new Uint8Array(bin, from, size), gl.STATIC_DRAW) }
    if (s.verts) {
      gl.bindVertexArray(out.solid = gl.createVertexArray())
      buffer(gl.ARRAY_BUFFER, s.verts); buffer(gl.ELEMENT_ARRAY_BUFFER, s.tris)
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.SHORT, false, 12, 0)
      gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_BYTE, false, 12, 6)
      gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 3, gl.BYTE, true, 12, 8)
      out.count = s.tris[1] / 2
    }
    gl.bindVertexArray(out.wire = gl.createVertexArray())
    buffer(gl.ARRAY_BUFFER, s.edges)
    for (const [i, n, type, at] of [[0, 3, gl.SHORT, 0], [1, 3, gl.SHORT, 6], [2, 1, gl.UNSIGNED_BYTE, 12]]) {
      gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, type, false, 14, at); gl.vertexAttribDivisor(i, 1)
    }
    out.lines = s.edges[1] / 14
    gl.bindVertexArray(null)
    if (s.along) {      // how far it reaches from its sketch
      const v = new DataView(bin, s.verts[0], s.verts[1]); let far = 0
      for (let i = 0; i < s.verts[1]; i += 12) if (v.getUint8(i + 7)) far = Math.max(far, [0, 1, 2].reduce((a, k) => a + (v.getInt16(i + k * 2, true) / 100 - s.from[k]) * s.along[k], 0))
      out.far = far
    }
    return out
  }

  target(n) {
    const gl = this.gl, tex = gl.createTexture(), fb = gl.createFramebuffer()
    gl.bindTexture(gl.TEXTURE_2D, tex)
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, n, n, 0, gl.RGBA, gl.UNSIGNED_BYTE, null)
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v)
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb)
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0)
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    return { tex, fb, n }
  }

  // ---- what others may ask for
  colours(dark, c) {
    Object.assign(this.look, { sketch: [...rgb(dark ? '#6CAEFF' : '#1F66DB'), 1], blue: rgb(c.blue), line: dark ? [1, 1, 1] : [.08, .1, .12], grid: dark ? .055 : .075, plate: rgb(dark ? '#23282C' : '#FFFFFF'), dark: dark ? .55 : .2 })
    this.wake()
  }
  onframe(fn) { this.listeners.push(fn) }
  to(step, { animate = true, ms = 620 } = {}) {
    step = clamp(step, 0, this.steps.length - 1)
    this.playing = false
    this._to(step, animate, ms)
  }
  _to(step, animate, ms) {
    this.step = step; this.ms = ms
    this.t = animate && !this.calm ? 0 : 1
    this.glow = animate ? 1 : 0
    this.began = performance.now()
    this.shaded = false
    this.wake()
  }
  play(from = 0, to = this.steps.length - 1, ms = 520) {
    if (this.calm) return this.to(to, { animate: false })
    this.playing = { to, ms }
    this._to(from, true, ms)
  }
  turn(goal, now = false) { Object.assign(this.goal, goal); this.spin = 0; if (now) Object.assign(this.cam, this.goal); this.wake() }
  room(area) { this.area = area; this.wake() }
  wake() { this.dirty = true; if (!this.frame && this.visible && !this.dead) this.frame = requestAnimationFrame(t => this.tick(t)) }
  get size() { return { w: this.canvas.clientWidth, h: this.canvas.clientHeight } }

  resize() {
    const r = Math.min(devicePixelRatio || 1, 2), w = Math.round(this.canvas.clientWidth * r), h = Math.round(this.canvas.clientHeight * r)
    if (w && h && (this.canvas.width !== w || this.canvas.height !== h)) { this.canvas.width = w; this.canvas.height = h }
    this.wake()
    if (w && h) { cancelAnimationFrame(this.frame); this.frame = null; this.tick(performance.now()) }    // at once: a changed canvas is empty
  }

  basis() {
    const { yaw: y, pitch: p } = this.cam, cy = Math.cos(y), sy = Math.sin(y), cp = Math.cos(p), sp = Math.sin(p)
    return { right: [-sy, cy, 0], up: [-sp * cy, -sp * sy, cp], eye: [cp * cy, cp * sy, sp] }
  }
  lens() {
    const { w, h } = this.size, a = this.area
    const ax = a.w > 1 ? a.x + a.w / 2 : w / 2, ay = a.h > 1 ? a.y + a.h / 2 : h / 2, room = a.w > 1 ? Math.min(a.w / 150, a.h / 128) : Math.min(w / 150, h / 128)
    return { s: room * this.cam.zoom, x: ax + this.cam.px, y: ay + this.cam.py, w, h }
  }
  /** A point of the part (mm) as a point of the canvas (CSS pixels). */
  project(p) {
    const b = this.basis(), l = this.lens(), q = [p[0] - this.cam.x, p[1] - this.cam.y, p[2] - this.cam.z], dot = v => q[0] * v[0] + q[1] * v[1] + q[2] * v[2]
    return [l.x + dot(b.right) * l.s, l.y - dot(b.up) * l.s]
  }
  get scale() { return this.lens().s }

  /** The face under a point of the canvas: { face, normal, point } or null. */
  pick(px, py) {
    const s = this.solidStep(), b = this.basis(), l = this.lens(), u = (px - l.x) / l.s, v = -(py - l.y) / l.s
    if (!s) return null
    if (!s.cpu) s.cpu = { v: new DataView(this.bin, ...s.verts), t: new Uint16Array(this.bin, s.tris[0], s.tris[1] / 2) }
    const c = this.cam, { v: D, t: T } = s.cpu, grow = s.along && s === this.steps[this.step], k = this.height / 24
    const X = [], Y = [], Z = []
    for (let i = 0; i < s.verts[1]; i += 12) {
      let x = D.getInt16(i, true) / 100, y = D.getInt16(i + 2, true) / 100, z = D.getInt16(i + 4, true) / 100
      if (grow && this.step === 12 && D.getUint8(i + 7)) z = 12 + (z - 12) * k
      x -= c.x; y -= c.y; z -= c.z
      X.push(x * b.right[0] + y * b.right[1]); Y.push(x * b.up[0] + y * b.up[1] + z * b.up[2]); Z.push(x * b.eye[0] + y * b.eye[1] + z * b.eye[2])
    }
    let best = -1e9, hit = -1
    for (let i = 0; i < T.length; i += 3) {
      const a = T[i], e = T[i + 1], f = T[i + 2], x1 = X[e] - X[a], y1 = Y[e] - Y[a], x2 = X[f] - X[a], y2 = Y[f] - Y[a], det = x1 * y2 - x2 * y1
      if (det <= 1e-9) continue
      const x = u - X[a], y = v - Y[a], m = (x * y2 - x2 * y) / det, n = (x1 * y - x * y1) / det
      if (m < 0 || n < 0 || m + n > 1) continue
      const z = Z[a] + m * (Z[e] - Z[a]) + n * (Z[f] - Z[a])
      if (z > best) { best = z; hit = a }
    }
    if (hit < 0) return null
    const at = hit * 12
    return { face: D.getUint8(at + 6), normal: [0, 1, 2].map(i => D.getInt8(at + 8 + i) / 127) }
  }
  point(at) {
    const face = at ? at.face : -1
    if (face === this.faceGoal) return
    this.faceGoal = face
    if (face >= 0) { this.face = face; this.hover = Math.max(this.hover, .3) }
    this.wake()
  }
  solidStep() { for (let i = this.step; i >= 0; i--) if (this.steps[i].solid) return this.steps[i]; return null }

  // ---- drawing
  tick(now) {
    this.frame = null
    const dt = clamp((now - (this.last || now)) / 1000, 0, .05), c = this.cam, g = this.goal
    this.last = now
    let busy = false
    const near = (o, k, to, speed, small) => { const d = to - o[k]; if (Math.abs(d) < small) o[k] = to; else { o[k] += d * (this.calm ? 1 : 1 - Math.exp(-dt * speed)); busy = true } }
    if (this.spin) { g.yaw += this.spin * dt; this.spin *= Math.exp(-dt * 3.2); if (Math.abs(this.spin) < .02) this.spin = 0; busy = true }
    if (this.sway) { g.yaw = this.sway.at + Math.sin((now - this.sway.since) / 5200) * .3; busy = true }
    for (const k of ['yaw', 'pitch']) near(c, k, g[k], this.held ? 40 : 7, 1e-4)
    for (const k of ['zoom']) near(c, k, g[k], 6, 1e-4)
    for (const k of ['x', 'y', 'z', 'px', 'py']) near(c, k, g[k], this.held ? 40 : 6, 1e-2)
    near(this, 'cut', this.cutGoal, 9, .05); near(this, 'bed', this.bedGoal, 6, .004); near(this, 'hover', this.faceGoal >= 0 ? .55 : 0, 16, .01)
    if (this.t < 1) {
      this.t = clamp((now - this.began) / this.ms, 0, 1); busy = true; this.shaded = false
      if (this.t === 1 && this.playing) { if (this.step < this.playing.to) this._to(this.step + 1, true, this.steps[this.step + 1].kind === 'sketch' ? this.playing.ms * .7 : this.playing.ms); else this.playing = false }
    } else if (this.glow > 0) { this.glow = Math.max(0, this.glow - dt * 1.7); busy = true }
    this.draw()
    for (const fn of this.listeners) fn(this)
    if (this.last && !busy) this.last = 0
    if (busy && this.visible && !this.dead) this.frame ||= requestAnimationFrame(t => this.tick(t))
    this.dirty = false
  }

  set(program, values) {
    const gl = this.gl, { p, at } = program
    gl.useProgram(p)
    for (const k in values) {
      const v = values[k], u = at[k]
      if (u === undefined) continue
      if (typeof v === 'number') gl.uniform1f(u, v); else if (v.length === 2) gl.uniform2fv(u, v); else if (v.length === 3) gl.uniform3fv(u, v); else gl.uniform4fv(u, v)
    }
  }

  growth(i) {
    const s = this.steps[i]
    if (!s.along) return { uDeep: -1, uStretch: 1, uFrom: [0, 0, 0], uAlong: [0, 0, 1] }
    const stretch = i === 12 ? this.height / 24 : 1
    return { uFrom: s.from, uAlong: s.along, uStretch: stretch, uDeep: i === this.step ? s.far * stretch * EASE(this.t) + (this.t === 1 ? 1 : 0) : s.far * stretch + 1 }
  }

  shadow(solid, grow) {
    const gl = this.gl, [a, b] = this.shade, { top, blur } = this.programs
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE)
    gl.viewport(0, 0, a.n, a.n)
    gl.bindFramebuffer(gl.FRAMEBUFFER, a.fb); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT)
    if (solid) { this.set(top, grow); gl.bindVertexArray(solid.solid); gl.drawElements(gl.TRIANGLES, solid.count, gl.UNSIGNED_SHORT, 0) }
    gl.bindVertexArray(this.none)
    for (let i = 0; i < 2; i++) for (const [from, to, d] of [[a, b, [1 / 256, 0]], [b, a, [0, 1 / 256]]]) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, to.fb); gl.bindTexture(gl.TEXTURE_2D, from.tex); this.set(blur, { uD: d.map(x => x * (1 + i)) }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null)
    this.shaded = true
  }

  draw() {
    const gl = this.gl, { width: W, height: H } = this.canvas, L = this.look, l = this.lens(), b = this.basis(), P = this.programs
    if (!W || !H) return
    const now = this.steps[this.step], base = this.solidStep(), at = this.steps.indexOf(base), grow = this.growth(Math.max(at, 0)), sketch = now.kind === 'sketch'
    if (!this.shaded || this.heightDrawn !== this.height) { this.shadow(base, grow); this.heightDrawn = this.height }
    const r = W / l.w, view = { uRight: b.right, uUp: b.up, uEye: b.eye, uTarget: [this.cam.x, this.cam.y, this.cam.z], uFrame: [2 * l.s / l.w, 2 * l.s / l.h, 2 * l.x / l.w - 1, 1 - 2 * l.y / l.h] }
    gl.viewport(0, 0, W, H)
    gl.clearColor(0, 0, 0, 0); gl.clearDepth(1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT)
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    // the floor first, without depth: everything stands on it
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE)
    gl.bindVertexArray(this.none); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.shade[0].tex)
    this.set(P.floor, { ...view, uHalf: 340, uLow: 0, uLine: L.line, uPlate: L.plate, uBed: this.bed, uGrid: L.grid, uDark: L.dark, uUnder: b.eye[2] < 0 ? 1 : 0 })
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4)
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL)
    const cut = this.cut > 500 ? 600 : this.cut
    if (base) {
      gl.disable(gl.BLEND)
      this.set(P.solid, { ...view, ...grow, uBody: L.body, uBlue: L.blue, uNew: at === this.step ? this.glow * .75 : 0, uCut: cut, uFace: this.face, uHover: this.hover, uDim: sketch ? mix(1, .86, EASE(this.t)) : 1 })
      gl.bindVertexArray(base.solid); gl.drawElements(gl.TRIANGLES, base.count, gl.UNSIGNED_SHORT, 0)
      gl.enable(gl.BLEND)
      this.set(P.line, { ...view, ...grow, uPx: [2 / W, 2 / H], uWide: 1.25 * r, uNear: .35, uInk: L.edge, uCut: cut })
      gl.bindVertexArray(base.wire); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, base.lines)
    }
    if (sketch) {
      gl.disable(gl.DEPTH_TEST)
      this.set(P.line, { ...view, uDeep: -1, uPx: [2 / W, 2 / H], uWide: 2.4 * r, uNear: 1, uInk: L.sketch, uCut: cut })
      gl.bindVertexArray(now.wire); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, Math.max(1, Math.round(now.lines * EASE(this.t))))
    }
    gl.bindVertexArray(null)
  }
}
export { D2R, clamp, mix }
