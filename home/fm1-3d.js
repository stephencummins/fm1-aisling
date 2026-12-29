// SPDX-License-Identifier: GPL-3.0-only
// The FM-1 in 3D for the root's cover: after the model on the store's skins page (store.stephen8n.com), which is also
// CÚ_STE's, and to the same measurements as the emulator's panel (161.5 x 96.5 mm; the panel's drawing is ten units to
// the mm). Its top is that drawing itself, read out of the emulator's page with the skin, the names and the lights it
// has at the time, and its keys and buttons stand where the drawing has them: so when it lies flat, the emulator can take its place.
// Measured: the outline, the trays, the knobs' places. By eye: the heights, the edge's rounding; sides and back are plain.
import * as THREE from './three.js'

const W = 161.5, H = 96.5, HIGH = 14.3, EDGE = 2.2, DEEP = .8, RISE = 1.6, KNOB = 7.7
const TRAYS = { screen: [41.45, 6.9, 80, 45.45, 5.6], buttons: [85.75, 26.4, 150.65, 49.35, 3.3], oct: [8.85, 41.1, 34.35, 49.3, 1.8], keys: [5.1, 54.9, 155.55, 90.9, 6.6] }
const TEX = 2048

function rrect([x0, y0, x1, y1, r], P = new THREE.Shape()) {   // mm, y towards the player: the shape's y is -y
  P.moveTo(x0 + r, -y0); P.lineTo(x1 - r, -y0); P.absarc(x1 - r, -y0 - r, r, Math.PI / 2, 0, true)
  P.lineTo(x1, -y1 + r); P.absarc(x1 - r, -y1 + r, r, 0, -Math.PI / 2, true)
  P.lineTo(x0 + r, -y1); P.absarc(x0 + r, -y1 + r, r, -Math.PI / 2, -Math.PI, true)
  P.lineTo(x0, -y0 - r); P.absarc(x0 + r, -y0 - r, r, Math.PI, Math.PI / 2, true)
  return P
}
const grow = ([x0, y0, x1, y1, r], g) => [x0 - g, y0 - g, x1 + g, y1 + g, r + g]

const inline = async (url) => {
  const b = await (await fetch(url)).blob()
  return new Promise((ok, no) => { const f = new FileReader(); f.onload = () => ok(f.result); f.onerror = no; f.readAsDataURL(b) })
}
const kept = {}
const once = (url) => kept[url] ??= inline(url)

// the panel as a picture, without its knobs (the model has its own): the drawing with its styles, its font and its
// skin put inside it, because a picture made from an SVG fetches nothing
async function picture(doc, into) {
  const svg = doc.getElementById('panel'), css = doc.defaultView.getComputedStyle.bind(doc.defaultView), copy = svg.cloneNode(true)
  const was = svg.querySelectorAll('*'), now = copy.querySelectorAll('*')
  was.forEach((e, i) => {
    if (e.matches('.btnface, .keyface, text')) { const s = css(e); now[i].setAttribute('fill', s.fill); now[i].setAttribute('opacity', s.opacity); if (s.stroke !== 'none') now[i].setAttribute('stroke', s.stroke) }
  })
  copy.querySelectorAll('.knob circle, .knob line').forEach((e) => e.remove())
  const art = copy.querySelector('image'), href = art && art.getAttribute('href')
  if (href) art.setAttribute('href', await once(new URL(href, doc.baseURI).href))
  const font = document.createElementNS('http://www.w3.org/2000/svg', 'style')
  font.textContent = `@font-face { font-family: "Barlow Semi Condensed"; font-weight: 600; src: url(${await once('fonts/BarlowSemiCondensed-SemiBold.woff2')}) }`
  copy.prepend(font)
  copy.setAttribute('width', into.width); copy.setAttribute('height', into.height)
  const im = new Image()
  im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(copy))
  await im.decode()
  into.getContext('2d').drawImage(im, 0, 0, into.width, into.height)
  return im
}

// mount(stage, doc): a canvas in `stage`, from the emulator's document. Resolves to
//   pose({ t, width, x, y }): t from 0 (lying back) to 1 (flat, square on, as wide as `width` px); x, y its middle, px from the stage's
//   run(on) · look(): reads the panel again · lost(f): f is called if the browser takes the 3D away
export async function mount(stage, doc) {
  const dev = doc.getElementById('device'), lcd = doc.getElementById('screen'), panel = doc.getElementById('panel')
  const body = panel.querySelector('rect').getAttribute('fill')
  const sheet = Object.assign(document.createElement('canvas'), { width: TEX, height: Math.round(TEX * H / W) })
  await picture(doc, sheet)

  const gl = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  gl.setPixelRatio(Math.min(devicePixelRatio, 2))
  gl.shadowMap.enabled = true
  gl.shadowMap.type = THREE.PCFSoftShadowMap
  const canvas = gl.domElement
  canvas.className = 'hero-3d'
  canvas.setAttribute('aria-hidden', 'true')

  const scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(gl)
  scene.environment = pmrem.fromScene(new RoomEnv(), .04).texture
  const sun = new THREE.DirectionalLight(0xfff6ea, 1.75)
  sun.position.set(-130, 190, 260)
  sun.castShadow = true
  sun.shadow.mapSize.set(2048, 2048)
  Object.assign(sun.shadow.camera, { left: -130, right: 130, top: 130, bottom: -130, near: 50, far: 650 })
  sun.shadow.bias = -.001; sun.shadow.normalBias = .5
  scene.add(sun)

  // turn (the pose, in the window's axes) > spin (about the panel's own middle) > fm1 (mm; its top at z 0, facing us)
  const turn = new THREE.Group(), spin = new THREE.Group(), fm1 = new THREE.Group()
  scene.add(turn); turn.add(spin); spin.add(fm1)
  fm1.position.set(-W / 2, H / 2, 0)

  const top = new THREE.CanvasTexture(sheet)
  top.colorSpace = THREE.SRGBColorSpace
  top.anisotropy = gl.capabilities.getMaxAnisotropy()
  const printed = new THREE.MeshStandardMaterial({ map: top, roughness: .62 })
  const plain = {}
  const plastic = (c) => plain[c] ??= new THREE.MeshStandardMaterial({ color: c, roughness: .64 })
  const add = (geo, mat, z = 0, shadow = true) => {
    const m = new THREE.Mesh(geo, mat)
    m.position.z = z; m.castShadow = shadow; m.receiveShadow = true
    fm1.add(m)
    return m
  }
  const onPanel = (geo) => {   // a point of the panel wears that point of the picture
    const p = geo.attributes.position, uv = geo.attributes.uv
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / W, 1 + p.getY(i) / H)
    return geo
  }
  const trays = Object.values(TRAYS)

  // the case: one block with the trays cut through it, the picture laid on its top and in the trays
  const block = rrect([0, 0, W, H, 9.5])
  for (const t of trays) block.holes.push(rrect(grow(t, EDGE), new THREE.Path()))     // (the bevel closes a hole by as much at the top)
  add(new THREE.ExtrudeGeometry(block, { depth: HIGH - 2 * EDGE, bevelEnabled: true, bevelThickness: EDGE, bevelSize: EDGE, bevelOffset: -EDGE, bevelSegments: 14, curveSegments: 24 }), plastic(body), -HIGH + EDGE)
  const skin = rrect([1.5, 1.5, W - 1.5, H - 1.5, 8])
  for (const t of trays) skin.holes.push(rrect(grow(t, .3), new THREE.Path()))
  add(onPanel(new THREE.ShapeGeometry(skin, 24)), printed, .06, false)
  for (const k of ['buttons', 'oct', 'keys']) add(onPanel(new THREE.ShapeGeometry(rrect(grow(TRAYS[k], EDGE)), 12)), printed, -DEEP, false)

  // the screen: black glass, and in it what the emulator's screen shows
  const glass = new THREE.MeshStandardMaterial({ color: '#0c0c0d', roughness: .5 })
  add(new THREE.ShapeGeometry(rrect(grow(TRAYS.screen, EDGE)), 16), glass, -.35, false)
  const shown = new THREE.CanvasTexture(lcd)
  shown.colorSpace = THREE.SRGBColorSpace
  const k = W / dev.clientWidth, sw = lcd.offsetWidth * k, sh = lcd.offsetHeight * k
  const lit = add(new THREE.PlaneGeometry(sw, sh), new THREE.MeshBasicMaterial({ map: shown, toneMapped: false }), -.3, false)
  lit.position.x = lcd.offsetLeft * k + sw / 2; lit.position.y = -(lcd.offsetTop * k + sh / 2)

  // the keys and the buttons, from the drawing
  for (const r of panel.querySelectorAll('.btnface, .keyface')) {
    const [x, y, w, h, rx] = ['x', 'y', 'width', 'height', 'rx'].map((a) => r.getAttribute(a) / 10), round = .7
    const cap = onPanel(new THREE.ExtrudeGeometry(rrect([x, y, x + w, y + h, Math.min(rx, w / 2 - .01)]), { depth: RISE + DEEP - round, bevelEnabled: true, bevelThickness: round, bevelSize: round, bevelOffset: -round, bevelSegments: 4, curveSegments: 12 }))
    add(cap, printed, -DEEP)
  }

  // the knobs, and where each one points
  const black = plastic('#171312'), rim = new THREE.MeshStandardMaterial({ color: '#171312', roughness: .6, flatShading: true }), mark = new THREE.MeshBasicMaterial({ color: '#fbf0e4' })
  const knobs = [...panel.querySelectorAll('.knob')].map((g) => {
    const [foot, face] = g.querySelectorAll('circle'), line = g.querySelector('line'), at = (a) => face.getAttribute(a) / 10, r = at('r')
    const one = new THREE.Group()
    one.position.set(at('cx'), -at('cy'), 0)
    fm1.add(one)
    const ring = (a, b, high, z, mat, n) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(a, b, high, n), mat)
      m.rotation.x = Math.PI / 2; m.position.z = z; m.castShadow = m.receiveShadow = true
      one.add(m)
    }
    ring(foot.getAttribute('r') / 10, foot.getAttribute('r') / 10, .12, .12, plastic(foot.getAttribute('fill')), 40)
    ring(r - .35, r, KNOB * .55, KNOB * .275, rim, 30)
    ring(r - .5, r - .4, KNOB * .42, KNOB * .76, black, 40)
    ring(r - .9, r - .5, .4, KNOB * .97 + .2, black, 40)
    const m = new THREE.Mesh(new THREE.BoxGeometry(.5, 1.5, .1), mark)
    m.position.set(0, r - 1.75, KNOB * .97 + .42)
    one.add(m)
    return { one, line }
  })
  const point = () => { for (const { one, line } of knobs) one.rotation.z = -(parseFloat((line.getAttribute('transform') || 'rotate(0').slice(7)) || 0) * Math.PI / 180 }
  point()

  fm1.traverse((m) => { if (m.material) m.material.envMapIntensity = .42 })
  glass.envMapIntensity = .25

  const shade = new THREE.ShadowMaterial({ opacity: .5 })
  const ground = add(new THREE.PlaneGeometry(700, 700), shade, -HIGH - .2, false)
  ground.position.x = W / 2; ground.position.y = -H / 2

  // ---- the pose, and a hand on it
  const camera = new THREE.PerspectiveCamera(26, 1, 10, 3000)
  const rad = Math.PI / 180, mix = (a, b, t) => a + (b - a) * t
  let want = { t: 0, width: 800, x: 0, y: 0 }, yaw = -26 * rad, tip = 0, vYaw = 0, held = null, clock = 0, last = 0, drawn = 0, easing = 1
  const place = () => {
    const { t, width, x, y } = want, w = canvas.clientWidth, h = canvas.clientHeight
    if (!w || !h) return
    const free = 1 - t
    turn.rotation.x = -(52 + tip / rad) * free * rad
    spin.rotation.z = (19 * rad + yaw + Math.sin(clock * .42) * 11 * rad * easing) * free
    camera.fov = mix(26, 3, t)                      // at the end almost no perspective, like the drawing it gives way to
    const tall = h * W / width                      // mm the window is high, at the panel's own plane
    camera.position.z = tall / 2 / Math.tan(camera.fov / 2 * rad)
    camera.near = Math.max(1, camera.position.z - 250); camera.far = camera.position.z + 600
    camera.aspect = w / h
    camera.setViewOffset(w, h, -x, -y, w, h)
    shade.opacity = .5 * free
  }
  const frame = (now) => {
    const dt = Math.min(.05, (now - last) / 1000 || 0)
    last = now
    if (!held) {
      clock += dt
      yaw += vYaw * dt; vYaw *= Math.exp(-dt * 2.2)
      const home = Math.round(yaw / (2 * Math.PI)) * 2 * Math.PI, back = 1 - Math.exp(-dt * .9)   // let go, it comes back round, the short way
      if (Math.abs(vYaw) < .25) { yaw += (home - yaw) * back; tip -= tip * back; easing += (1 - easing) * back }
    }
    if (now - drawn > 90) { drawn = now; shown.needsUpdate = true }
    place()
    gl.render(scene, camera)
  }
  let going = false
  const run = (on) => { if (on !== going) { going = on; last = 0; gl.setAnimationLoop(on ? frame : null) } }

  const ray = new THREE.Raycaster(), spot = new THREE.Vector2()
  const over = (e) => {
    const b = canvas.getBoundingClientRect()
    spot.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2)
    ray.setFromCamera(spot, camera)
    return want.t < .5 && ray.intersectObject(fm1).some((hit) => hit.object !== ground)
  }
  canvas.addEventListener('pointerdown', (e) => {
    if (e.button || !over(e)) return
    held = { id: e.pointerId, x: e.clientX, y: e.clientY, at: e.timeStamp }; vYaw = 0
    yaw += Math.sin(clock * .42) * 11 * rad * easing; easing = 0      // from where it is, not where the sway would have it
    canvas.setPointerCapture(e.pointerId); canvas.style.cursor = 'grabbing'
  })
  canvas.addEventListener('pointermove', (e) => {
    if (!held) { if (e.pointerType === 'mouse') canvas.style.cursor = over(e) ? 'grab' : ''; return }
    if (e.pointerId !== held.id) return
    const dx = e.clientX - held.x, dy = e.clientY - held.y, dt = Math.max(1, e.timeStamp - held.at) / 1000
    yaw += dx * .0075; vYaw = mix(vYaw, dx * .0075 / dt, .4)
    tip = Math.max(-44 * rad, Math.min(30 * rad, tip - dy * .006))
    Object.assign(held, { x: e.clientX, y: e.clientY, at: e.timeStamp })
  })
  const drop = (e) => { if (held && e.pointerId === held.id) { if (e.timeStamp - held.at > 80) vYaw = 0; vYaw = Math.max(-7, Math.min(7, vYaw)); held = null; canvas.style.cursor = '' } }
  canvas.addEventListener('pointerup', drop); canvas.addEventListener('pointercancel', drop)

  stage.prepend(canvas)
  const size = () => { const w = stage.clientWidth, h = stage.clientHeight; if (w && h) { gl.setSize(w, h, false); place(); gl.render(scene, camera) } }
  new ResizeObserver(size).observe(stage)
  size()
  const look = async () => { point(); shown.needsUpdate = true; await picture(doc, sheet); top.needsUpdate = true }
  setTimeout(() => look().catch(() => {}), 600)      // Safari can draw an SVG's font and picture a moment late
  return { run, look, pose: (p) => { want = p; if (!going) { place(); gl.render(scene, camera) } },
           lost: (f) => canvas.addEventListener('webglcontextlost', () => { run(false); canvas.remove(); f() }, { once: true }) }
}
const RoomEnv = THREE.RoomEnvironment
