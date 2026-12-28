import { Stage, load, HOME, D2R, clamp, mix } from './stage.js'

const $ = (s, o = document) => o.querySelector(s), $$ = (s, o = document) => [...o.querySelectorAll(s)]
const T = JSON.parse($('#data').textContent), root = document.documentElement
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, narrow = matchMedia('(max-width:860px)')
const css = n => getComputedStyle(root).getPropertyValue(n).trim()
const dark = () => root.dataset.theme === 'dark'
const store = (k, v) => { try { localStorage.setItem(k, v) } catch { /* private window */ } }
const stages = []

// ---- theme, language
$('#theme').onclick = () => { root.dataset.theme = dark() ? 'light' : 'dark'; store('theme', root.dataset.theme); paint() }
$('#lang').onchange = e => { location.href = e.target.value + location.hash || './' }
function paint() { for (const s of stages) s.colours(dark(), { blue: css('--add1') }); cube?.draw(true) }

// ---- which system
const os = /Win/i.test(navigator.userAgentData?.platform || navigator.platform) ? 'windows' : /Mac/i.test(navigator.platform) && !navigator.maxTouchPoints ? 'mac' : /Linux/i.test(navigator.platform) && !/Android/i.test(navigator.userAgent) ? 'linux' : ''
if (os) {
  const mine = $(`[data-os=${os}]`)
  mine.classList.add('yours'); mine.parentNode.prepend(mine)
  const get = $(`[data-get=${os}]`)
  get.classList.remove('quiet'); get.parentNode.prepend(get)
}
$$('.copy').forEach(b => b.onclick = async () => {
  const text = b.previousElementSibling.textContent, say = $('span', b)
  try { await navigator.clipboard.writeText(text) } catch { getSelection().selectAllChildren(b.previousElementSibling); return }
  say.textContent = T.copied; setTimeout(() => say.textContent = T.copy, 1600)
})

// ---- before and after
$('#slider input').oninput = e => $('#slider').style.setProperty('--x', e.target.value + '%')

// ---- tabs: arrows move, as people expect
function tabs(list, choose) {
  const all = $$('[role=tab]', list)
  const pick = (b, focus) => { all.forEach(x => { x.setAttribute('aria-selected', x === b); x.tabIndex = x === b ? 0 : -1 }); if (focus) b.focus(); choose(b) }
  all.forEach((b, i) => { b.onclick = () => pick(b); b.tabIndex = b.getAttribute('aria-selected') === 'true' ? 0 : -1; b.onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); pick(all[(i + d + all.length) % all.length], true) } } })
}
tabs($('#moretabs'), b => $$('[role=tabpanel]').forEach(p => p.hidden = p.id !== b.getAttribute('aria-controls')))

// ---- the cube at the corner: 26 places to look from
const TAU = Math.PI * 2, near = (from, to) => from + Math.atan2(Math.sin(to - from), Math.cos(to - from))
class Cube {
  constructor(box, stage) {
    this.box = box; this.stage = stage; this.key = ''
    const F = .7, add = (...v) => v.reduce((a, b) => a.map((x, i) => x + b[i])), k = (v, s) => v.map(x => x * s), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0)
    const sides = [[[0, 0, 1], [0, 1, 0], 0], [[0, -1, 0], [0, 0, 1], 1], [[1, 0, 0], [0, 0, 1], 2], [[0, 1, 0], [0, 0, 1], 3], [[-1, 0, 0], [0, 0, 1], 4], [[0, 0, -1], [0, -1, 0], 5]]
    this.facets = sides.map(([n, u, i]) => { const r = cross(u, n); return { n, u, r, word: T.cube[i], tone: [0, 1, 2, 1, 2, 0][i], c: [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => add(n, k(r, a * F), k(u, b * F))) } })
    sides.forEach(([n], i) => sides.slice(i + 1).forEach(([m]) => { if (!dot(n, m)) { const t = k(cross(n, m), F); this.facets.push({ n: add(n, m), c: [add(n, k(m, F), t), add(n, k(m, F), k(t, -1)), add(m, k(n, F), k(t, -1)), add(m, k(n, F), t)] }) } }))
    for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) this.facets.push({ n: [x, y, z], c: [[x, y * F, z * F], [x * F, y, z * F], [x * F, y * F, z]] })
    let last = null, far = 0
    box.onpointerdown = e => { last = [e.clientX, e.clientY]; far = 0; this.hit = e.target.closest('[data-f]')?.dataset.f; box.setPointerCapture(e.pointerId) }
    box.onpointermove = e => { if (!last) return; const d = [e.clientX - last[0], e.clientY - last[1]]; far += Math.hypot(...d); last = [e.clientX, e.clientY]; if (far > 4) turn(stage, d[0] * 1.6, d[1] * 1.6) }
    box.onpointerup = () => { if (far <= 4 && this.hit) face(stage, this.facets[this.hit].n); last = null }
    this.draw(true)
  }
  draw(force) {
    const b = this.stage.basis(), key = [b.eye, b.up].flat().map(x => x.toFixed(3)).join()
    if (!force && key === this.key) return
    this.key = key
    const dot = (a, c) => a[0] * c[0] + a[1] * c[1] + a[2] * c[2], tones = dark() ? ['#4A535F', '#39414B', '#2D343D', '#5F6B79'] : ['#FFFFFF', '#EDF0F4', '#DDE2E9', '#C6CED8']
    let out = ''
    this.facets.forEach((f, i) => {
      const z = dot(f.n, b.eye)
      if (z < .02) return
      out += `<path data-f="${i}" fill="${tones[f.tone ?? 3]}" d="M${f.c.map(p => `${(54 + dot(p, b.right) * 27).toFixed(1)} ${(54 - dot(p, b.up) * 27).toFixed(1)}`).join('L')}Z"/>`
      if (f.word && z > .15) out += `<text transform="matrix(${dot(f.r, b.right)} ${-dot(f.r, b.up)} ${-dot(f.u, b.right)} ${dot(f.u, b.up)} ${54 + dot(f.n, b.right) * 27} ${54 - dot(f.n, b.up) * 27})" ${f.word.length > 5 ? `style="font-size:${52 / f.word.length}px"` : ''}>${f.word}</text>`
    })
    this.box.innerHTML = `<svg width="108" height="108">${out}</svg>`
  }
}
function turn(s, dx, dy) { s.sway = null; s.held = true; s.turn({ yaw: s.goal.yaw - dx * .5 * D2R, pitch: clamp(s.goal.pitch + dy * .5 * D2R, -90 * D2R, 90 * D2R) }); clearTimeout(s.rest); s.rest = setTimeout(() => s.held = false, 120) }
function face(s, n) { s.sway = null; s.held = false; const flat = Math.hypot(n[0], n[1]); s.turn({ yaw: flat ? near(s.goal.yaw, Math.atan2(n[1], n[0])) : Math.round(s.goal.yaw / (TAU / 4)) * TAU / 4, pitch: Math.atan2(n[2], flat) }) }

// ---- the hands: what a button does in the chosen program
let lay = 'fusion'
const word = e => [e.ctrlKey || e.metaKey ? 'Ctrl' : '', e.altKey ? 'Alt' : '', e.shiftKey ? 'Shift' : ''].filter(Boolean)
function meaning(e) {
  const L = T.lay[lay].mouse, held = word(e), b = e.buttons, names = [b & 4 ? 'M' : '', b & 1 ? 'L' : '', b & 2 ? 'R' : ''].filter(Boolean)
  const way = [...held, ...names].join('+')
  return [way, L[way] ?? L[names.join('+')]]
}
function hands(canvas, stage, { live, ring, lit }) {
  let from = null, what = null, moved = 0, wait = 0
  const at = e => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] }
  canvas.oncontextmenu = e => e.preventDefault()
  canvas.onpointerdown = e => {
    if (e.pointerType === 'mouse' && e.button === 1) e.preventDefault()
    from = [e.clientX, e.clientY]; moved = 0
    const touch = e.pointerType !== 'mouse'
    let way
    if (touch) { what = 'orbit'; way = 'L'; wait = setTimeout(() => { if (moved < 8) { what = 'ring'; ring?.open(at(e), true); canvas.style.touchAction = 'none' } }, 380) } else {
      [way, what] = meaning(e)
      if (what === 'box' || what === 'step') what = 'orbit'        // here everything that is dragged moves the part
      if (what === 'ring') { ring ? ring.open(at(e), true) : null }
      else if (way === 'R' && ring) wait = setTimeout(() => { if (moved < 5) { what = 'ring'; ring.open(at(e), true) } }, 220)
      canvas.setPointerCapture(e.pointerId)
    }
    if (what !== 'ring') canvas.classList.add('held')
    lit?.(way)
  }
  canvas.onpointermove = e => {
    const p = at(e)
    if (!from) { if (live && e.pointerType === 'mouse') stage.point(stage.pick(...p)); return }
    const d = [e.clientX - from[0], e.clientY - from[1]]
    moved += Math.hypot(...d); from = [e.clientX, e.clientY]
    if (what === 'ring') return ring?.track(p)
    if (moved < 4) return
    if (what === 'orbit') turn(stage, d[0], e.pointerType === 'touch' ? 0 : d[1])
    else if (what === 'pan') { stage.held = true; stage.turn({ px: stage.goal.px + d[0], py: stage.goal.py + d[1] }) }
    else if (what === 'zoom') stage.turn({ zoom: clamp(stage.goal.zoom * Math.exp(-d[1] * .008), .4, 4) })
  }
  const up = e => {
    clearTimeout(wait); canvas.classList.remove('held'); stage.held = false; canvas.style.touchAction = ''
    if (what === 'ring' && e.type === 'pointerup') ring?.release()
    else if (e.type === 'pointerup' && from && moved < 5 && e.button === 2) ring?.open(at(e))
    if (e.type === 'pointercancel' && what === 'ring') ring?.close()
    from = what = null
  }
  canvas.onpointerup = canvas.onpointercancel = up
  canvas.onpointerleave = () => { if (!from) stage.point(null) }
  canvas.ondblclick = () => stage.turn({ ...HOME, yaw: near(stage.goal.yaw, HOME.yaw), zoom: 1, px: 0, py: 0 })
}

// ---- the page without WebGL still says everything
let main = null, cube = null
try { start(await load(T.up)) } catch (err) { console.info('no live part:', err.message); $('#stage').classList.add('flat'); $('.pad').remove() }

function start(part) {
  const s = main = new Stage($('#view'), part, { calm }), box = $('#stage')
  stages.push(s)
  cube = new Cube($('#cube'), s)
  const value = $('#value'), mm = $('#mm'), grip = $('#grip'), knife = $('#knife'), check = $('#check'), steps = $$('#timeline [data-step]')
  let scene = -1, hint
  const say = text => { hint?.remove(); hint = Object.assign(document.createElement('div'), { className: 'toast', textContent: text }); box.append(hint); const h = hint; setTimeout(() => { h.style.opacity = 0; setTimeout(() => h.remove(), 300) }, 1900) }

  const room = () => {
    const { w, h } = s.size
    s.room(narrow.matches ? { x: 10, y: 60, w: w - 20, h: h - 124 } : { x: w * .4, y: 64, w: w * .58, h: h - 150 })
  }
  const show = (el, on) => el.classList.toggle('on', on)
  const pose = (yaw = 0, pitch = 0, more = {}) => ({ yaw: near(s.goal.yaw, HOME.yaw + yaw * D2R), pitch: HOME.pitch + pitch * D2R, zoom: 1, px: 0, py: 0, z: 26, ...more })
  const scenes = [
    () => { s.to(12, { animate: false }); s.turn(pose(0, 0, { zoom: .96 })); if (!calm) s.sway = { at: s.goal.yaw, since: performance.now() } },
    () => { s.to(0, { ms: 900 }); s.turn(pose(0, 26, { zoom: 1.02, z: 4 })) },
    () => { s.to(12, { ms: 900 }); s.turn(pose(0, -4)) },
    () => { s.to(12, { animate: false }); s.turn(pose(22, 4)); if (!narrow.matches) setTimeout(() => scene === 3 && ring.show(), 450) },
    () => { s.turn(pose()); s.play(0, 12, 420) },
    () => { s.to(12, { animate: false }); s.turn(pose(8, -10)); knife.firstElementChild.nextElementSibling.value = 0; s.cut = 62; s.cutGoal = 0 },
    () => { s.to(12, { animate: false }); s.turn(pose(0, 2, { zoom: narrow.matches ? .5 : .35, z: 14, px: narrow.matches ? 20 : -27 })) }]
  function go(i) {
    if (i === scene) return
    scene = i; s.sway = null; ring.close()
    if (s.height !== 24) { s.height = 24; mm.value = 24 }
    if (i !== 5) s.cutGoal = 66
    s.bedGoal = i === 6 ? 1 : 0
    show(value, i === 2); show(grip, i === 2); show(knife, i === 5); show(check, i === 6)
    scenes[i]()
  }
  new IntersectionObserver(es => es.forEach(e => e.isIntersecting && go(+e.target.dataset.scene)), { rootMargin: narrow.matches ? '-70% 0px -29% 0px' : '-50% 0px -49% 0px' }).observe($('.hero'))
  const watch = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && go(+e.target.dataset.scene)), { rootMargin: narrow.matches ? '-70% 0px -29% 0px' : '-50% 0px -49% 0px' })
  $$('.scene').forEach(x => watch.observe(x))

  // the number and the arrow
  const setHeight = v => { s.height = clamp(v, 2, 60); s.wake() }
  mm.oninput = () => { const v = sum(mm.value); if (v !== null) setHeight(v) }
  mm.onkeydown = e => { if (e.key === 'Enter') { mm.value = +s.height.toFixed(2); say(`${T.height}  ${mm.value} ${T.mm}`) } else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); setHeight(Math.round(s.height) + (e.key === 'ArrowUp' ? 1 : -1)); mm.value = s.height } }
  $('#ok').onclick = () => say(`${T.height}  ${mm.value} ${T.mm}`)
  let pull = null
  grip.onpointerdown = e => { pull = [e.clientY, s.height]; grip.setPointerCapture(e.pointerId); grip.classList.add('held') }
  grip.onpointermove = e => { if (!pull) return; setHeight(Math.round(pull[1] + (pull[0] - e.clientY) / (s.scale * Math.cos(s.cam.pitch)))); mm.value = s.height }
  grip.onpointerup = grip.onpointercancel = () => { pull = null; grip.classList.remove('held') }
  $('input', knife).oninput = e => { s.cutGoal = s.cut = +e.target.value; s.wake() }

  // the history
  steps.forEach((b, i) => b.onclick = () => { s.sway = null; s.to(i); say(T.steps[i]) })
  $('#first').onclick = () => s.to(0); $('#last').onclick = () => s.to(12)
  $('#play').onclick = () => { s.sway = null; s.play(0, 12) }

  // the ring
  const RING = [['extrude', 'uzat', () => { s.to(11, { animate: false }); s.to(12); show(value, true); show(grip, true); mm.focus({ preventScroll: true }) }], ['fillet', 'yuvarla', () => { s.to(9, { animate: false }); s.to(10, { ms: 900 }) }],
    ['measure', 'olc', () => say('116 × 72 × 70 mm')], ['section', 'kesit', () => { const on = s.cutGoal < 60; s.cut = Math.min(s.cut, 64); s.cutGoal = on ? 66 : 0; show(knife, !on) }],
    ['mirror', 'ayna', () => { s.to(6, { animate: false }); s.to(7, { ms: 900 }) }], ['undo', 'l-geri', () => s.to(s.step - 1)], ['sketch', 'eskiz', () => s.to(0, { ms: 900 })], ['home', 'l-ev', () => s.turn(pose())]]
  const el = $('#ring'), P = (r, a) => `${(156 + r * Math.cos(a)).toFixed(1)} ${(156 - r * Math.sin(a)).toFixed(1)}`
  el.innerHTML = `<svg width="312" height="312">${RING.map(([id, icon], i) => {
    const a = TAU / 4 - i * TAU / 8, h = TAU / 16, line = icon.startsWith('l-'), x = 156 + 110 * Math.cos(a), y = 156 - 110 * Math.sin(a)
    return `<g data-i="${i}"><path class="w" d="M${P(155, a - h)}A155 155 0 0 0 ${P(155, a + h)}L${P(62, a + h)}A62 62 0 0 1 ${P(62, a - h)}Z"/><use href="#${line ? icon : 't-' + icon}" x="${x - 14}" y="${y - 24}" width="28" height="28"/><text x="${x}" y="${y + 21}"${T.ring[id].length > 11 ? ` textLength="82" lengthAdjust="spacingAndGlyphs"` : ''}>${T.ring[id]}</text></g>`
  }).join('')}</svg>`
  const parts = $$('g', el)
  const ring = {
    at: null, hot: -1, left: false,
    open(p, pulling) { this.at = p; this.left = false; this.pulling = pulling; this.mark(-1); const z = narrow.matches ? .82 : 1; el.style.left = clamp(p[0], 156 * z, s.size.w - 156 * z) / z + 'px'; el.style.top = clamp(p[1], 156 * z, s.size.h - 156 * z) / z + 'px'; el.hidden = false },
    show() { this.open(s.project([0, 0, 36])); this.mark(1) },
    mark(i) { this.hot = i; parts.forEach((g, k) => g.classList.toggle('hot', k === i)) },
    track(p) { const d = [p[0] - this.at[0], this.at[1] - p[1]]; if (Math.hypot(...d) < 26) return this.mark(-1); this.left = true; this.mark((Math.round((TAU / 4 - Math.atan2(d[1], d[0])) / (TAU / 8)) + 8) % 8) },
    release() { this.pulling = false; if (this.hot >= 0) this.run(this.hot) },
    run(i) { this.close(); s.sway = null; const [id, , fn] = RING[i]; fn(); if (id !== 'measure') say(T.ring_help[id]) },
    close() { el.hidden = true }
  }
  parts.forEach((g, i) => { g.onpointerenter = () => ring.mark(i); g.onclick = () => ring.run(i) })
  el.oncontextmenu = e => e.preventDefault()
  addEventListener('pointerdown', e => { if (!el.hidden && !e.target.closest('#ring,#view')) ring.close() })
  $('#view').addEventListener('pointerdown', () => { s.sway = null; if (!el.hidden) ring.close() }, true)
  T.run = id => ring.run(RING.findIndex(r => r[0] === id))

  hands($('#view'), s, { live: true, ring })
  s.onframe(() => {
    cube.draw()
    steps.forEach((b, i) => { b.classList.toggle('now', i === s.step); b.classList.toggle('later', i > s.step) })
    if (grip.classList.contains('on')) {
      const p = s.project([0, 0, 12 + s.height * (s.step === 12 ? 1 : 0)]), { w, h } = s.size, wide = value.offsetWidth
      grip.style.transform = `translate(${p[0] - 17}px,${p[1] - 62}px)`
      const side = s.project([-58, 0, 0])
      value.style.transform = narrow.matches ? `translate(${clamp(p[0] - wide - 26, 8, w - wide - 8)}px,${clamp(p[1] - 66, 56, h - 120)}px)` : `translate(${clamp(Math.min(p[0] - wide - 40, side[0] + 10), w * .4, w - wide - 8)}px,${clamp(p[1] - 96, 60, h - 140)}px)`
    }
  })
  addEventListener('resize', room); room()
  Object.assign(s.cam, HOME)
  paint(); go(0)

  // ---- the second one, to try the mouse of a program
  const canvas = $('#try'), ways = $('#ways')
  let second = null
  new IntersectionObserver((e, me) => {
    if (!e[0].isIntersecting) return
    me.disconnect()
    second = new Stage(canvas, part, { calm }); stages.push(second); paint(); second.turn({ zoom: .95 }, true)
    hands(canvas, second, { lit: way => $$('li', ways).forEach(li => li.classList.toggle('lit', li.dataset.way === way)) })
    canvas.addEventListener('wheel', w => { if (document.activeElement !== canvas && !w.ctrlKey && !canvas.used) return; w.preventDefault(); const up = w.deltaY < 0; second.turn({ zoom: clamp(second.goal.zoom * (up === T.lay[lay].near ? 1.13 : 1 / 1.13), .4, 4) }); $$('li', ways).forEach(li => li.classList.toggle('lit', li.dataset.way === 'W')) }, { passive: false })
    canvas.addEventListener('pointerdown', () => canvas.used = true)       // the wheel scrolls the page until someone takes hold of the part
    canvas.addEventListener('pointerleave', () => canvas.used = false)
  }, { rootMargin: '200px' }).observe(canvas)
}
function sum(text) {
  text = text.replace(/,/g, '.').replace(/\s/g, '')
  if (!/^[\d.+\-*/()]+$/.test(text)) return null
  try { const v = Function(`return(${text})`)(); return isFinite(v) ? v : null } catch { return null }
}

// ---- where people come from
const mouse = on => {      // a small mouse with the buttons that are held
  const f = b => on.includes(b) ? 'var(--focus)' : 'transparent'
  return `<svg width="26" height="36" viewBox="0 0 26 36" fill="none" stroke="var(--mu)" stroke-width="1.5"><path d="M13 1.500a11 11 0 0 0-11 11v2.500h11z" fill="${f('L')}"/><path d="M13 1.500a11 11 0 0 1 11 11v2.500H13z" fill="${f('R')}"/><path d="M2 15v8a11 11 0 0 0 22 0v-8"/><rect x="10.500" y="5.500" width="5" height="8" rx="2.500" fill="${on.includes('M') || on.includes('W') ? 'var(--focus)' : 'var(--bar)'}"/></svg>`
}
function program(id) {
  lay = id
  const { mouse: m, keys } = T.lay[id], rows = [['L', '', T.does.select, T.ways.click], ['L', '', T.does[m.L], T.ways.empty]]
  for (const [way, what] of Object.entries(m)) {
    if (way === 'L' || way === 'R' || what === 'step') continue
    const p = way.split('+'), b = p.filter(x => 'MLR'.includes(x)).join(''), held = p.filter(x => !'MLR'.includes(x))
    rows.push([b, held.join(' + '), T.does[what], T.ways.drag, way])
  }
  if (m.R !== 'ring') rows.push(['R', '', T.does[m.R], T.ways.drag, 'R'])
  rows.push(['R', '', T.does.ring, m.R === 'ring' ? T.ways.hold : T.ways.press, m.R === 'ring' ? 'R' : ''], ['W', '', T.does.zoom, T.ways.scroll, 'W'])
  $('#ways').innerHTML = rows.map(([b, held, what, how, way]) => `<li data-way="${way ?? (how === T.ways.empty ? 'L' : '')}">${mouse(b)}<div><b>${what}</b><span>${held ? `<kbd>${held}</kbd> ` : ''}${how}, ${T.buttons[b] ?? ''}</span></div></li>`).join('')
  $('#keys').innerHTML = keys.map(([c, k]) => `<li>${T.commands[c]}<kbd>${k.replaceAll('+', ' + ')}</kbd></li>`).join('')
}
tabs($('#programs'), b => program(b.dataset.lay))
program('fusion')

// ---- the search
const palette = $('#palette'), query = $('#query'), hits = $('#hits'), fold = s => s.toLocaleLowerCase().replace(/ı/g, 'i').normalize('NFKD').replace(/\p{M}/gu, '')
const ICON = { extrude: 'uzat', fillet: 'yuvarla', section: 'kesit', measure: 'olc', mirror: 'ayna', sketch: 'eskiz' }
let hot = 0, found = []
function look() {
  const q = fold(query.value.trim())
  found = [...(main ? Object.keys(T.ring).filter(k => ICON[k]).map(k => ({ name: T.ring[k], help: T.ring_help[k], icon: ICON[k], run: () => { scrollTo({ top: 0 }); setTimeout(() => T.run(k), calm ? 50 : 450) } })) : []), ...T.sections.map(([id, name]) => ({ name, help: '', run: () => location.hash = id }))]
    .filter(x => fold(x.name + ' ' + x.help).split(/\s+/).some(w => w.startsWith(q)) || fold(x.name).includes(q))
  hot = 0
  hits.innerHTML = found.length ? found.map((x, i) => `<li data-i="${i}" class="${i ? '' : 'hot'}">${x.icon ? `<svg class="i" width="22" height="22"><use href="#t-${x.icon}"/></svg>` : '<svg class="i" width="22" height="22"><use href="#l-sag"/></svg>'}${x.name}<span>${x.help}</span></li>`).join('') : `<li class="none">${T.search_none}</li>`
}
const pick = i => { palette.close(); found[i]?.run() }
const seek = () => { query.value = ''; look(); palette.showModal() }
$('#find').onclick = seek
query.oninput = look
query.onkeydown = e => {
  if (e.key === 'Enter') { e.preventDefault(); pick(hot) }
  const d = { ArrowDown: 1, ArrowUp: -1 }[e.key]
  if (d && found.length) { e.preventDefault(); hot = (hot + d + found.length) % found.length; $$('li', hits).forEach((li, i) => li.classList.toggle('hot', i === hot)) }
}
hits.onclick = e => { const li = e.target.closest('[data-i]'); if (li) pick(+li.dataset.i) }
palette.onclick = e => { if (e.target === palette) palette.close() }
addEventListener('keydown', e => { if (e.key.toLowerCase() === 's' && !e.ctrlKey && !e.metaKey && !e.altKey && !palette.open && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); seek() } })
