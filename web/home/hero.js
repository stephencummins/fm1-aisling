// SPDX-License-Identifier: GPL-3.0-only
// The root's cover (web/home/hero.css): puts the emulator in its frame, raises the FM-1 as the page scrolls, and sews
// the quilt behind it. p runs from 0 (lying back, the words over it) to 1 (flat, and playable).
{
  const $ = (id) => document.getElementById(id)
  const hero = $('hero'), words = $('hero-words'), fm1 = $('hero-fm1'), play = $('hero-play'), mute = $('hero-mute'), dock = $('hero-dock'), up = $('hero-top')
  const stage = hero.querySelector('.hero-stage'), floor = hero.querySelector('.hero-floor'), quilt = hero.querySelector('.hero-quilt')
  const wide = matchMedia('(min-width: 60rem) and (min-height: 38rem)'), still = matchMedia('(prefers-reduced-motion: reduce)')
  const RATIO = 965 / 1615
  const edge = fm1.querySelector('.hero-edge')
  for (let i = 1; i <= 9; i++) {
    const e = document.createElement('i')
    e.style.transform = i < 9 ? `translateZ(${-5 * i}px)` : 'translate3d(0, 5%, -70px)'
    edge.append(e)
  }

  // ---- the emulator, once the page itself is in
  const frame = document.createElement('iframe')
  frame.title = "AISLING on an FM-1, to play"
  frame.allow = 'autoplay; midi'
  const inside = (id) => { try { return frame.contentDocument.getElementById(id) } catch { return null } }
  let wanted = false
  const on = () => { const s = inside('start'); return !!s && s.hidden }
  const switchOn = () => { const go = inside('go'); if (!go) wanted = true; else if (!on() && !go.disabled) go.click() }
  const sound = () => {
    const m = inside('mute')
    mute.hidden = !on()
    if (m) mute.textContent = m.getAttribute('aria-pressed') === 'true' ? 'Unmute AISLING' : 'Mute AISLING'
  }
  frame.addEventListener('load', () => {
    const s = inside('start'), m = inside('mute')
    if (!s || !m) return
    const watch = new MutationObserver(sound)
    watch.observe(s, { attributes: true }); watch.observe(m, { attributes: true })
    fm1.classList.add('ready')
    pose()
    build()
    if (wanted) { wanted = false; switchOn() }
  })
  mute.addEventListener('click', () => { const m = inside('mute'); if (m) m.click() })
  const load = () => { frame.src = 'emu/?stage'; fm1.append(frame) }
  if (document.readyState === 'complete') load(); else addEventListener('load', load)

  // ---- the model, where there is WebGL: the cover waits for it (but not for long), then shows it in place of the tilted page
  let model = null, asked = false
  const gives = (() => { try { return !!document.createElement('canvas').getContext('webgl2') } catch { return false } })()
  const wait = (on) => hero.classList.toggle('waits', on)
  const build = async () => {
    if (asked || !live || !gives || !fm1.classList.contains('ready')) return
    asked = true
    try {
      const { mount } = await import('./home/fm1-3d.js')
      model = await mount(hero.querySelector('.hero-scene'), frame.contentDocument)
      hero.classList.add('model')
      model.lost(() => { model = null; hero.classList.remove('model'); fm1.style.opacity = ''; pose() })
    } catch (e) { console.warn('the cover without its 3D model:', e) }
    wait(false)
    pose()
    turning()
  }

  // ---- the pose
  let live = false, w = 800, p = -1
  const mix = (a, b, t) => a + (b - a) * t, clamp = (x) => Math.max(0, Math.min(1, x))
  const pose = () => {
    const flat = !live || p >= .98
    frame.inert = !flat
    frame.style.pointerEvents = flat ? '' : 'none'
    const s = inside('start')
    if (s) s.style.visibility = flat ? '' : 'hidden'
    play.classList.toggle('up', flat)
    fm1.classList.toggle('flat', flat)
    if (!live) { fm1.style.opacity = fm1.style.transform = words.style.opacity = words.style.transform = ''; words.classList.remove('gone'); return }
    const t = p * p * (3 - 2 * p), out = clamp(1 - p * 2.4)
    if (model) {
      const u = clamp(p / .9), f = u * u * (3 - 2 * u)         // flat by .9; by .98 the emulator has taken its place
      fm1.style.transform = 'translate(-50%, -50%) translateY(-2%)'
      fm1.style.opacity = clamp((p - .9) / .07)
      hint.style.opacity = clamp(1 - p * 5)
      model.pose({ t: f, width: w * mix(.8, 1, f), x: w * mix(.32, 0, f), y: w * RATIO * mix(.02, -.02, f) })
    } else fm1.style.transform = `translate(-50%, -50%) translate(${mix(34, 0, t)}%, ${mix(6, -2, t)}%) scale(${mix(.88, 1, t)}) ` +
      (p >= 1 ? '' : `rotateX(${mix(48, 0, t)}deg) rotateZ(${mix(-19, 0, t)}deg)`)
    words.style.opacity = out
    words.style.transform = `translateY(${(1 - out) * -40}px)`
    words.classList.toggle('gone', out === 0)
  }
  const strip = hero.querySelector('.hero-news'), hint = $('hero-hint')
  let shown = null
  const turning = () => {                            // only while it can be seen; and as it comes back, as the emulator now looks
    if (!model) return
    const on = live && p < .98 && hero.getBoundingClientRect().bottom > 0
    if (on && shown === false) model.look().catch(() => {})
    shown = on
    model.run(on)
  }
  const scrolled = () => {
    up.hidden = hero.getBoundingClientRect().bottom > 60
    dock.classList.toggle('over', live && strip.getBoundingClientRect().bottom > innerHeight - 70)   // clear of the strip
    if (!live) { turning(); return }
    const run = hero.offsetHeight - stage.offsetHeight
    // flat a little before the cover lets go, so there is room to play it without the page moving on
    const next = clamp((stage.getBoundingClientRect().top - hero.getBoundingClientRect().top) / (run * .8))
    if (next !== p) { p = next; pose() }
    turning()
  }
  const fit = () => {
    live = wide.matches && !still.matches
    hero.classList.toggle('live', live)
    if (live) {
      w = Math.min(1040, floor.clientWidth - 64, (floor.clientHeight - 84) / RATIO)
      hero.style.setProperty('--fm1-w', `${Math.floor(w)}px`)
    }
    hero.style.setProperty('--strip', `${strip.offsetHeight}px`)
    p = -1
    scrolled()
    if (!live) pose()
    sew()
    if (live && gives && !asked) { wait(true); setTimeout(wait, 6000, false); build() }
  }
  let due = 0
  addEventListener('scroll', () => { if (!due) due = requestAnimationFrame(() => { due = 0; scrolled() }) }, { passive: true })

  // "Play it here": brings the FM-1 up and switches it on, inside the click, so the browser allows the sound
  $('hero-go').addEventListener('click', (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return
    e.preventDefault()
    if (live) scrollTo({ top: hero.offsetTop + (hero.offsetHeight - stage.offsetHeight) * .9 - barHeight(), behavior: 'smooth' })
    else fm1.scrollIntoView({ block: 'center', behavior: still.matches ? 'auto' : 'smooth' })
    switchOn()
  })
  const barHeight = () => parseFloat(getComputedStyle(stage).top) || 0

  // ---- the quilt: patches of green, gold and rust on the dark, thickest behind the FM-1, one pieced again now and then
  const N = 28, INKS = ['#14361f', '#14361f', '#17472b', '#17472b', '#1b5a36', '#3a2a17', '#4a2413']
  let cols = 0, rows = 0
  const g = quilt.getContext('2d')
  const patch = (cx, cy) => {
    const d = Math.hypot((cx + .5) / cols - .74, ((cy + .5) / rows - .45) * .7)
    g.fillStyle = '#1c1610'
    g.fillRect(cx * 4, cy * 4, 4, 4)
    if (Math.random() > .95 - d * 1.6) return
    g.fillStyle = INKS[Math.random() * INKS.length | 0]
    const kind = Math.random() * 5 | 0
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      const ring = x % 3 === 0 || y % 3 === 0
      if ([x + y < 4, ring, (x + y) % 2 === 0, x >= y, !ring || (x + y) % 3 === 0][kind]) g.fillRect(cx * 4 + x, cy * 4 + y, 1, 1)
    }
  }
  const sew = () => {
    const c = Math.ceil(stage.clientWidth / N), r = Math.ceil(stage.clientHeight / N)
    if (c === cols && r === rows) return
    cols = c; rows = r
    quilt.width = cols * 4; quilt.height = rows * 4
    quilt.style.width = `${cols * N}px`; quilt.style.height = `${rows * N}px`
    for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) patch(x, y)
  }
  setInterval(() => {
    if (!still.matches && !document.hidden && hero.getBoundingClientRect().bottom > 0) patch(Math.random() * cols | 0, Math.random() * rows | 0)
  }, 450)

  wide.addEventListener('change', fit)
  still.addEventListener('change', fit)
  new ResizeObserver(fit).observe(stage)
  fit()
}
