# SPDX-License-Identifier: GPL-3.0-only
"""FX-1's pedals: a page each at fx1/pedals/NAME/, and fx1/pedals/, which has all eight, what to plug into what, and how
to chain them. tools/make_pages.py writes them (pages()); tools/site_brand.py lists them in FX-1's menu. A page is the
site's own (its bar, its wall, its mg-* parts) with the pedal's colours on <main>, so the bar keeps the site's.
The pictures are the simulator's screens: web/pedals/img (N.webp, Nk0-Nk3.webp for its knobs as they turn, chain.webp)."""
import html
import pedal_pics as pics
import json
from pathlib import Path

E = html.escape
# name, slug, the cover (ground, ink, its small words), the page's accent (on the site's paper) and its tint, the line,
# the knobs (name, where it starts, what it does), settings to try (name, knobs, how), a note
PEDALS = (
    ("Undertoad", ("#bfe6cf", "#16281f", "#2f5743"), "#1d6646", "#dcefe0", "A deep, sinking reverb with a wah in front of it.",
     (("Sink", "75", "How far the tail sinks. At 100 it falls a whole octave."), ("Decay", "80", "How long the tail rings."),
      ("Wah", "38", "0 is off. To the left it rocks slowly by itself; to the right each pluck opens it."),
      ("Dry", "100", "How much of your plain sound you hear. At 0 you hear only the effect.")),
     (("Under the water", "Sink 100, Decay 90, Wah 0, Dry 60", "Pluck one low string and leave space."),
      ("Talking strings", "Sink 30, Decay 50, Wah 45, Dry 100", "Pluck hard, then soft: the wah follows you."),
      ("Slow tide", "Sink 75, Decay 85, Wah -40, Dry 70", "Let a chord ring while the wah rocks.")), None),
    ("Snailmale", ("#f6cfc6", "#33180f", "#72392c"), "#97402f", "#f8e0d8", "Catches a chord and holds it as a drone, so you can play over it.",
     (("Hold", "70", "How loud the held chord is."), ("Fade", "100", "How long it lasts. At 100 it stays for ever."),
      ("Tone", "0", "Left is darker, right is brighter."), ("Dry", "100", "Your plain sound. At 0 you hear the drone alone.")),
     (("Drone and tune", "Hold 70, Fade 100, Tone -20, Dry 100", "Pluck C and G, catch them, then play a tune on top."),
      ("Slow clouds", "Hold 80, Fade 60, Tone 10, Dry 40", "Change chord as the last one fades.")),
     "The top white key catches what is sounding now. The white key next to it lets it go."),
    ("Man-Moth", ("#17171c", "#ececf2", "#a9a9b6"), "#2c2c35", "#e2dfdc", "Seven kinds of movement in one pedal.",
     (("Type", "Chorus", "Chorus, Flange, Phase, Trem, Vibrato, Warble or Lo-fi."), ("Speed", "40", "How fast it sways."),
      ("Depth", "60", "How far it sways. At 0 there is no movement."), ("Dry", "100", "Your plain sound. At 0 you hear only the effect.")),
     (("Wide and soft", "Chorus, Speed 25, Depth 55, Dry 100", "Good on slow chords."),
      ("Old amplifier", "Trem, Speed 55, Depth 70, Dry 0", "Let the notes ring so you hear the pulse."),
      ("Worn record", "Lo-fi, Speed 35, Depth 60, Dry 0", "Try a simple tune, high up.")), None),
    ("Pygmalion", ("#a9dfe2", "#10292d", "#2a585e"), "#1b6069", "#d8ecea", "Drive and fuzz: from warm to buzzing.",
     (("Drive", "60", "How hard the sound is pushed."), ("Fuzz", "45", "Left is warm and round, right is buzzing."),
      ("Tone", "0", "Left is darker, right is brighter."), ("Dry", "30", "Your clean sound underneath.")),
     (("Warm push", "Drive 35, Fuzz 10, Tone -15, Dry 60", "Chords stay clear."),
      ("Full buzz", "Drive 85, Fuzz 80, Tone 10, Dry 20", "One string at a time: chords turn to mush.")), None),
    ("Newtral", ("#f3d9a0", "#33230b", "#6d4d18"), "#7b4c0e", "#f6e4bd", "A tape echo that wears out.",
     (("Time", "60", "How far apart the repeats are, from 70 ms to just over a second."),
      ("Repeats", "50", "How many. At 100 they go on for ever."),
      ("Wear", "45", "Worn tape: each repeat is duller and more wobbly."), ("Dry", "100", "Your plain sound. At 0 you hear only the echo.")),
     (("Quick slap", "Time 10, Repeats 15, Wear 20, Dry 100", "Makes one instrument sound bigger."),
      ("Desert", "Time 75, Repeats 65, Wear 70, Dry 90", "Play short phrases and wait for the answer.")),
     "With Repeats at 100 the echo does not stop. Turn it down to let it die away."),
    ("L-ion", ("#0b1622", "#c4e8fb", "#7fb4d2"), "#17547f", "#d9e6ea", "Four synths that follow the strings you play.",
     (("Voice", "Neon", "Organ, Neon, Robot or Choir."), ("Glow", "55", "Left is dim, right is bright."),
      ("Tail", "45", "How long a note rings on."), ("Dry", "60", "Your plain sound. At 0 you hear only the synth.")),
     (("Chapel", "Organ, Glow 40, Tail 70, Dry 30", "Slow chords."), ("Night drive", "Neon, Glow 75, Tail 40, Dry 40", "Repeat a short pattern."),
      ("Behind you", "Choir, Glow 45, Tail 85, Dry 60", "Single notes, well apart.")),
     "It listens for notes from C4 (middle C) to C6, up to six at once: it was made for a small harp. On a guitar, play high up the neck. Clean plucks work best."),
    ("Mogpie", ("#d3d6df", "#1a1d27", "#474d60"), "#3d4862", "#e6e4e2", "Steals bits of your playing and throws them back.",
     (("Trick", "All", "Back (backwards), Stutter, Chirp or All."), ("Size", "50", "How big a bit it takes."),
      ("Chance", "65", "How often it takes one."), ("Dry", "80", "Your plain sound. At 0 you hear only the stolen bits.")),
     (("Now and then", "Back, Size 60, Chance 30, Dry 100", "A surprise under a normal tune."),
      ("Full thief", "All, Size 35, Chance 95, Dry 50", "Keep plucking: it needs something to steal.")), None),
    ("Pan", ("#f7cf6a", "#33220a", "#6b4a10"), "#81500a", "#f8e3a8", "Panpipes that play along with your strings and circle your head.",
     (("Breath", "25", "Left is a clear whistle, right is all air."), ("Swell", "35", "Left is a short puff, right is a long pad."),
      ("Circle", "35", "The pipes go round your head. Further right is faster; 0 keeps them still."), ("Dry", "50", "Your plain sound. At 0 you hear only the pipes.")),
     (("Hillside", "Breath 25, Swell 20, Circle 0, Dry 50", "A simple tune, one note at a time."),
      ("Round and round", "Breath 35, Swell 80, Circle 75, Dry 30", "Slow chords, on headphones.")),
     "It listens for notes from C4 (middle C) to C6, up to six at once. On a guitar, play high up the neck. Use headphones to hear the pipes circle."))


def slug(p):
    return p[0].lower()


NAV = [("pedals", "all eight", "fx1/pedals/", "The pedals together, what to plug into what, and how to chain them")] + \
      [("shelf", "add & remove", "fx1/pedals/shelf/", "Pedals and presets as records: hear them, then put them on an FX-1 or take them off")] + \
      [(slug(p), p[0], f"fx1/pedals/{slug(p)}/", p[4]) for p in PEDALS]

CSS = """
.pane p, .mg-in p { margin: 0 0 10px; }
.pd { --brand-green: var(--a); --brand-rust: var(--a); --brand-strip: var(--t); }
.pd .mg-cover { background: var(--g); color: var(--i); }
.pd .mg-cover h1 { font-size: clamp(50px, 8.6vw, 112px); overflow-wrap: anywhere; }
.pd .mg-gloss { color: var(--s); }
.pd .mg-pic { align-items: center; justify-content: center; padding: 22px; }
.pd .mg-pic img { width: 100%; max-width: 400px; max-height: none; height: auto; aspect-ratio: 1; }
.pd a.btn.go:hover { background: var(--brand-ink); border-color: var(--brand-ink); }
.notice { background: var(--brand-strip); }
.notice p { margin: 0; }
.knobs { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 18px; }
.knobs img { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.knobs h3, .tries h3 { margin: 10px 0 0; font: 600 24px/1.1 var(--brand-display); letter-spacing: .02em; }
.knobs small { display: block; margin: 2px 0 6px; font-size: 12px; color: var(--brand-green); }
.knobs p, .tries p { margin: 0; font-size: 13px; }
.tries { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1px; margin: 0 0 14px; background: var(--brand-rule); border: 1px solid var(--brand-rule); }
.tries div { padding: 12px 14px 14px; background: var(--brand-ground); }
.tries h3 { margin: 0 0 4px; }
.tries p + p { color: var(--brand-muted); }
.tries p:first-of-type { color: var(--brand-green); }
.tiles { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.tiles a { display: block; padding: 12px; background: var(--g); color: var(--i); text-decoration: none; }
.tiles a:hover { color: var(--i); outline: 2px solid var(--brand-ink); }
.tiles img { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.tiles b { display: block; margin: 10px 0 2px; font: 600 24px/1.05 var(--brand-display); letter-spacing: .01em; }
.tiles span { font-size: 12px; line-height: 1.4; display: block; }
.tiles.small { grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 6px; }
.tiles.small a { padding: 6px; } .tiles.small b { margin: 6px 0 0; font-size: 15px; }
.order { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; margin: 0 0 18px; padding: 0; list-style: none; background: var(--brand-rule); border: 1px solid var(--brand-rule); }
.order.six { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.order li { padding: 12px 14px; background: var(--brand-ground); font: 600 19px/1.3 var(--brand-display); }
.order small { display: block; font: 400 12px/1.5 var(--brand-mono); color: var(--brand-muted); }
.pd-two { display: grid; grid-template-columns: minmax(0, 1fr) 260px; gap: 26px; align-items: start; }
.pd-two img { display: block; width: 100%; height: auto; image-rendering: pixelated; }
.lanes { border: 1px solid var(--brand-rule); padding: 14px 16px 2px; margin: 0 0 22px; }
.lanes h3 { margin: 0 0 12px; font: 600 24px/1.15 var(--brand-display); letter-spacing: .01em; }
.lane { display: grid; grid-template-columns: 132px minmax(0, 1fr); gap: 14px; align-items: center; }
.lane + .lane { border-top: 1px dashed var(--brand-rule); padding-top: 14px; }
.soon { display: grid; grid-template-columns: 132px minmax(0, 1fr); gap: 14px; align-items: center; border-top: 1px dashed var(--brand-rule); padding: 14px 0; }
.soon p { margin: 0; font: 600 19px/1.2 var(--brand-display); }
.soon ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 8px; }
.soon li { margin: 0; padding: 5px 11px; border: 1px dashed var(--brand-muted); border-radius: 99px; font: 400 13px/1.3 var(--brand-mono); }
.lane > p { margin: 0 0 14px; font: 600 19px/1.2 var(--brand-display); }
.lane > p small { display: block; margin-top: 4px; font: 400 12px/1.4 var(--brand-mono); color: var(--brand-muted); }
.pnl { display: block; width: 100%; height: auto; margin: 0 0 18px; }
.pnl image { image-rendering: pixelated; }
.pnl .ring, .pnl .brk { fill: none; stroke: #ffe08a; stroke-width: 6; } .pnl .dot { fill: #ffe08a; stroke: #24110a; stroke-width: 3; }
.pnl .dotn { font: 700 44px var(--brand-display); fill: #24110a; } .pnl .kn { font: 700 38px var(--brand-display); }
.does { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px 24px; list-style: none; margin: 0 0 20px; padding: 0; }
.does li { display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 10px; font-size: 13px; line-height: 1.4; }
.does i { width: 32px; height: 32px; border-radius: 50%; background: #ffe08a; color: #24110a; border: 1.5px solid #24110a; font: 700 19px/29px var(--brand-display); text-align: center; }
.does b { display: block; font: 600 19px/1.2 var(--brand-display); }
.hold { margin: 0 0 18px; } .hold > b { font: 600 19px/1.2 var(--brand-display); }
.hold ol { display: flex; list-style: none; margin: 8px 0 0; padding: 0; }
.hold li { flex: 1; font-size: 12.5px; line-height: 1.4; padding-right: 12px; }
.hold li + li { flex: 1.6; }
.hold i { display: block; margin: 0 -12px 6px 0; padding: 5px 10px; font: 600 16px/1.2 var(--brand-display); background: var(--brand-strip); color: var(--brand-ink); }
.hold li:nth-child(2) i { background: #a9cdb3; } .hold li:nth-child(3) i { background: var(--brand-green); color: var(--brand-ground); }
.plate { display: block; aspect-ratio: 240 / 54; background-size: 107% auto; background-position: 50% 86.5%; border-radius: 6px; image-rendering: pixelated; }
.path { display: grid; grid-template-columns: auto repeat(4, minmax(0, 1fr)) auto; gap: 10px 26px; align-items: center; list-style: none; margin: 0 0 18px; padding: 0; }
.path > li { position: relative; } .path > li + li::before { content: "\\2192"; position: absolute; left: -23px; top: calc(50% - 13px); font-size: 20px; color: var(--brand-rust); }
.path .plate + .plate { margin-top: 6px; } .path small { display: block; margin-top: 6px; font-size: 12px; color: var(--brand-muted); }
.path .end { font: 600 19px/1.2 var(--brand-display); }
.six-ch { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px 28px; list-style: none; margin: 0 0 20px; padding: 0; }
.six-ch li { display: grid; grid-template-columns: 38px repeat(3, minmax(0, 1fr)); gap: 6px; align-items: center; }
.six-ch i { width: 34px; padding: 14px 0 6px; border-radius: 17px; background: #1c1610; color: #f3ead7; font: 700 17px/1 var(--brand-display); text-align: center; }
.how { display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 26px; align-items: center; margin: 0 0 18px; }
.ht { display: block; width: 100%; height: auto; } .ht .hk { stroke: var(--brand-ink); stroke-width: 2.5; stroke-linecap: round; }
.ht .hn { font: 700 34px var(--brand-display); } .ht .hw { font: 600 24px var(--brand-display); fill: var(--brand-ink); } .ht .hp { font: 600 40px var(--brand-display); fill: var(--brand-rust); }
@media (max-width: 47.99rem) {
  .lane { grid-template-columns: minmax(0, 1fr); gap: 0; } .soon { grid-template-columns: minmax(0, 1fr); gap: 10px; }
  .does { grid-template-columns: minmax(0, 1fr); } .six-ch, .how { grid-template-columns: minmax(0, 1fr); } .how .ht { max-width: 220px; }
  .path { grid-template-columns: minmax(0, 1fr); gap: 26px; } .path > li { width: 210px; }
  .path > li + li::before { content: "\\2193"; left: 0; top: -26px; }
  .knobs, .tiles, .order, .order.six { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .tiles.small { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .pd-two { grid-template-columns: minmax(0, 1fr); } .pd-two img { max-width: 260px; }
}
"""


def chain(label, *steps):
    """What plugs into what: a box is (picture, name, words) or (.., class); a string between two is the lead."""
    out = "".join(f'<li class="by">{s}</li>' if isinstance(s, str) else
                  f'<li{f" class={chr(34)}{s[3]}{chr(34)}" if len(s) > 3 else ""}>{pics.icon(s[0])}<b>{s[1]}</b><span>{s[2]}</span></li>' for s in steps)
    return f'<ol class="chain" aria-label="{label}">{out}</ol>'


CARD = ("card", "USB sound card", "pink microphone socket", "on")
ONWARD = ("USB", ("hub", "Powered splitter", "charger on its other leg"), "USB-C",
          ("fx1", "FX-1", "Input: Card", "fx"), "3.5&nbsp;mm", ("ears", "Headphones", "or speaker, or amp"))


def feat(num, kick, head, body, id_):
    return (f'<section class="mg-feat" id="{id_}" aria-labelledby="{id_}h">\n<div class="mg-head"><div class="mg-num" aria-hidden="true">{num:02d}</div>\n'
            f'<div><p class="mg-kick">{kick}</p><h2 id="{id_}h">{head}</h2></div></div>\n{body}\n</section>\n')


def page(title, desc, path, colours, body, site, by, version, root):
    (g, i, s), a, t = colours
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} · AISLING FX-1</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)} · AISLING FX-1">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{site}{path}">
<style>{pics.CSS}{CSS}</style>
<!--AISLING-HEAD-->
</head>
<body>
<!--AISLING-BAR-->
<main class="bench pd" style="--g:{g};--i:{i};--s:{s};--a:{a};--t:{t}">
<div class="strip">
<p class="lab"><b>aisling fx-1</b> · the pedals</p>
<p class="lab">{by}</p>
</div>
{body}
<div class="pane notice" role="note"><p>The pedals are in the <b>next FX-1</b>. The one you can install today, {version}, doesn't have them yet.
They have been played on one FM-1. <a href="{root}fx1/">About FX-1</a></p></div>
</main>
</body>
</html>
"""


def tiles(img, to, small=False, but=None):
    return f'<div class="tiles{" small" if small else ""}">' + "".join(
        f'<a href="{to}{slug(p)}/" style="--g:{p[1][0]};--i:{p[1][1]}"{" aria-current=" + chr(34) + "page" + chr(34) if p is but else ""}>'
        f'<img src="{img}{n}.webp" width="240" height="240" alt="" loading="lazy"><b>{p[0]}</b>{"" if small else f"<span>White key {n + 1}. {E(p[4])}</span>"}</a>'
        for n, p in enumerate(PEDALS)) + "</div>"


CAR_CSS = """
.mg-cover.car-on { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }
.car { position: relative; min-width: 0; display: flex; flex-direction: column; }
.car-run { display: flex; flex: 1; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; }
.car-run::-webkit-scrollbar { display: none; }
.car-run a { flex: 0 0 100%; box-sizing: border-box; scroll-snap-align: start; scroll-snap-stop: always; padding: 22px 64px 20px; background: var(--g); color: var(--i); text-decoration: none; text-align: center; }
.car-run a:focus-visible, .car button:focus-visible { outline: 3px solid var(--brand-rust); outline-offset: -5px; }
.car-run img { display: block; box-sizing: border-box; width: min(100%, 384px); height: auto; margin: 0 auto 14px; image-rendering: pixelated; border: 1px solid var(--i); }
.car-run b { display: block; font: 600 clamp(32px, 4vw, 46px)/1 var(--brand-display); text-transform: uppercase; }
.car-run span { display: block; max-width: 36ch; min-height: 2.9em; margin: 8px auto 0; font-size: 14px; line-height: 1.45; }
.car-run u { display: inline-block; margin-top: 8px; font-size: 13px; text-underline-offset: 3px; }
.car button { font: inherit; cursor: pointer; border: 0; margin: 0; }
.car-go { position: absolute; top: 34%; width: 44px; height: 56px; padding: 0; background: #1c1610; color: #f3ead7; font-size: 24px !important; }
.car-go.prev { left: 0; } .car-go.next { right: 0; }
.car-bar { display: flex; align-items: center; justify-content: space-between; padding: 0 0 0 14px; font-size: 13px; }
.car-bar button { min-height: 44px; padding: 0 14px; background: none; color: inherit; text-decoration: underline; text-underline-offset: 3px; }
.car-pick { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); }
.car-pick button { padding: 5px; background: var(--g); opacity: .6; }
.car-pick button[aria-current] { opacity: 1; box-shadow: inset 0 0 0 3px #e9a23b; }
.car-pick img { display: block; width: 100%; height: auto; }
@media (max-width: 59.99rem) { .mg-cover.car-on { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 47.99rem) { .car-run a { padding: 18px 48px 16px; } }
"""

CAR_JS = """<script>
(function () {
  var c = document.querySelector('.car'), run = c.querySelector('.car-run'), pick = [].slice.call(c.querySelectorAll('.car-pick button')),
      stop = c.querySelector('.car-stop'), n = pick.length, at = 0, over = false, still = matchMedia('(prefers-reduced-motion: reduce)').matches, on = !still;
  function mark(i) { at = i; pick.forEach(function (b, k) { if (k === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }); }
  function go(i) { i = (i + n) % n; run.scrollTo({ left: i * run.clientWidth, behavior: still || Math.abs(i - at) > 1 ? 'auto' : 'smooth' }); mark(i); }
  function play(v) { on = v; stop.textContent = on ? 'Pause' : 'Play'; }
  var wait; run.addEventListener('scroll', function () { clearTimeout(wait); wait = setTimeout(function () { mark(Math.round(run.scrollLeft / run.clientWidth)); }, 120); });
  pick.forEach(function (b, k) { b.onclick = function () { play(false); go(k); }; });
  c.querySelector('.prev').onclick = function () { play(false); go(at - 1); };
  c.querySelector('.next').onclick = function () { play(false); go(at + 1); };
  // Pause stills the pictures too
  function pics(m) { [].forEach.call(run.querySelectorAll('img'), function (g) { g.src = g.src.replace(/a?\\.webp$/, m ? 'a.webp' : '.webp'); }); }
  stop.onclick = function () { play(!on); pics(on); };
  run.addEventListener('pointerdown', function () { play(false); });
  c.addEventListener('mouseenter', function () { over = true; }); c.addEventListener('mouseleave', function () { over = false; });
  c.addEventListener('focusin', function (e) { if (e.target.matches(':focus-visible') && e.target !== stop) play(false); });
  addEventListener('resize', function () { run.scrollTo({ left: at * run.clientWidth, behavior: 'auto' }); });
  setInterval(function () { if (on && !over && !document.hidden) go(at + 1); }, 4500);
  play(on); mark(0);
})();
</script>"""


def moving(img, n, alt, more=""):
    """a pedal's screen as it moves on the FX-1 (Na.webp, a loop from the simulator); still for those who ask for less motion"""
    return (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{img}{n}.webp">'
            f'<img src="{img}{n}a.webp" width="240" height="240" alt="{alt}"{more}></picture>')


def carousel(base="pedals/"):
    """FX-1's cover: the pedals one at a time, each in its own colours; it moves by itself until it is touched"""
    lazy = ' loading="lazy"'
    show = lambda n, p: moving(base + "img/", n, p[0] + " on the FM-1&#39;s screen", lazy if n else "")
    col = lambda p: f'style="--g:{p[1][0]};--i:{p[1][1]}"'
    return ('<div class="car" role="region" aria-label="The eight pedals"><div class="car-run">' + "".join(
        f'<a href="{base}{slug(p)}/" {col(p)}>{show(n, p)}'
        f'<b>{p[0]}</b><span>{E(p[4])}</span><u>How to play it</u></a>' for n, p in enumerate(PEDALS)) +
        '</div><button class="car-go prev" type="button" aria-label="The pedal before">&larr;</button>'
        '<button class="car-go next" type="button" aria-label="The next pedal">&rarr;</button>'
        '<div class="car-pick">' + "".join(f'<button type="button" {col(p)} aria-label="{p[0]}"><img src="{base}img/{n}.webp" width="240" height="240" alt=""></button>'
                                           for n, p in enumerate(PEDALS)) +
        '</div><div class="car-bar"><span>Eight pedals, coming in 2.0</span><button class="car-stop" type="button">Pause</button></div></div>' + CAR_JS)


def pedal_page(n, site, by, version):
    p = PEDALS[n]
    name, cover, accent, tint, line, knobs, tries, note = p
    ks = "".join(f'<div><img src="../img/{n}k{j}.webp" width="240" height="240" alt="{k} filling the screen as it turns" loading="lazy">'
                 f'<h3>{k}</h3><small>starts at {s}</small><p>{E(d)}</p></div>' for j, (k, s, d) in enumerate(knobs))
    ts = "".join(f'<div><h3>{E(a)}</h3><p>{E(s)}</p><p>{E(d)}</p></div>' for a, s, d in tries)
    hook = chain("What to plug into what", ("any", "Guitar, microphone or pickup", "with the right plug or adapter"), "its lead",
                 ("card", "USB sound card", "its microphone socket", "on"), *ONWARD)
    body = f"""<div class="mg-cover">
<div class="mg-words"><div><h1>{name}</h1><p class="mg-gloss">White key {n + 1}, or turn PRESETS</p></div><p class="mg-deck">{E(line)}</p></div>
<div class="mg-pic px">{moving("../img/", n, name + " on the FX-1's screen")}</div>
</div>
""" + feat(1, "The sound", "The four knobs", f'<div class="knobs">{ks}</div>' + (f'\n<p class="mg-stand" style="margin:20px 0 0">{E(note)}</p>' if note else ""), "knobs") \
        + feat(2, "Somewhere to start", "Settings to try", f'<div class="tries">{ts}</div>\n<p class="mg-small">Chosen from what each knob does; not yet played on an instrument.</p>', "try") \
        + feat(3, "No computer", "Plug in", hook + '\n<p>On the FX-1, press GLO and set <b>Input</b> to <b>Card</b>.</p>\n<p class="mg-go" style="margin:12px 0 0"><a class="btn go big" href="../#plug">Which adapter you need</a> <a class="btn big" href="../#chain">Chain it with other pedals</a></p>', "plug") \
        + f'<section class="mg-feat" aria-label="All eight pedals">{tiles("../img/", "../", True, p)}</section>'
    return page(f"{name}: how to play it", f"{name}, one of AISLING FX-1's pedals for guitar, microphone or pickup. {line}", f"fx1/pedals/{slug(p)}/",
                (cover, accent, tint), body, site, by, version, "../../../")


SOON = ("Electric guitar", "Electric bass", "Semi-acoustic", "Mandolin", "Ukulele", "Strum stick", "Banjolele")   # Stephen's list, still to be tested


def index_page(site, by, version):
    lane = lambda name, tried, *steps: f'<div class="lane"><p>{name}<small>{tried}</small></p>{chain(name + " into the sound card", *steps)}</div>'
    gtr = ("guitar", "Guitar or pickup", "big 6.35&nbsp;mm plug")
    plug = ('<p class="mg-stand">The FX-1 has <em>no socket for an instrument</em>. Sound goes in over USB, through a small sound card.</p>\n'
            '<div class="lanes"><h3>First: pick your way into the card</h3>\n'
            + lane("Microphone", "tried, with an fx-mic", ("mic", "Microphone", "3.5&nbsp;mm plug or line out"), "3.5&nbsp;mm", CARD)
            + lane("Guitar or pickup, simple", "coming soon; may sound thin", gtr, "6.35&nbsp;mm",
                   ("adapter", "Adapter", "6.35&nbsp;mm mono socket to 3.5&nbsp;mm plug"), "3.5&nbsp;mm", CARD)
            + lane("Guitar or pickup, fuller", "coming soon", gtr, "6.35&nbsp;mm", ("irig", "iRig", "the kind with a headphone-style plug"), "3.5&nbsp;mm",
                   ("split", "Headset splitter", "use its microphone plug"), "3.5&nbsp;mm", CARD)
            + '<div class="soon"><p>Coming soon</p><ul>' + "".join(f"<li>{x}</li>" for x in SOON) + '</ul></div>\n'
            + '</div>\n<div class="lanes"><h3>Then: from the card to your ears</h3>\n'
            + chain("From the sound card to the headphones", ("card", "USB sound card", "most small ones work", "on"), *ONWARD)
            + """</div>
<h3 class="sub">Tell the FX-1 to listen to the card</h3>
<ol class="press">
  <li><span class="cap">GLO</span>press</li>
  <li><span class="cap k">1</span><span>turn <b>Input</b> to <b>Card</b></span></li>
  <li><span class="cap">GLO</span>hold half a second: saved</li>
  <li><span class="cap">HOME</span>press</li>
  <li><span class="cap keys">1&ndash;8</span>pick a pedal and play</li>
</ol>
<details class="fine"><summary>Howling, power and going back to a computer</summary><ul>
  <li>With a microphone, use headphones or keep the speaker well away, so it doesn't howl.</li>
  <li>The FX-1 gives the card no power, so the charger is needed. A powered USB hub does the same job.</li>
  <li>The card must be USB audio class 1, 16-bit.</li>
  <li>For a computer, set Input back to Mac/PC. If the FX-1 starts with no card connected, it does that itself after 20 seconds.</li>
</ul></details>""")
    pl = lambda *ns: "".join(pics.plate(n, PEDALS[n][0]) for n in ns)
    k = lambda n: (n + 1, PEDALS[n][1][0], PEDALS[n][1][1])
    six = ((2, 4, 0), (7, 0), (5, 0), (1, 0), (6, 1, 0), (3, 4, 0))
    ch = f"""<div class="how">{pics.hold_and_tap(k(2), k(4))}<div><p class="mg-stand">Hold one pedal's key, <em>tap another's</em>.</p>
<p>Do it again to take it off. Up to four at once, one from each step below.</p></div></div>
<h3 class="sub">The order they play in <small>always this one, whichever you add first</small></h3>
<ol class="path"><li class="end">Sound in</li><li>{pl(2, 3, 5)}<small>one of these</small></li><li>{pl(4, 6, 7)}<small>one of these</small></li><li>{pl(1)}</li><li>{pl(0)}</li><li class="end">Out</li></ol>
<h3 class="sub">Six chains, ready to play <small>tap white keys 9 to 14</small></h3>
<ol class="six-ch">{"".join(f"<li><i>{9 + i}</i>{pl(*c)}</li>" for i, c in enumerate(six))}</ol>
{pics.hold("White keys 9 to 14", ("tap", "play that chain"), ("hold 1 second", "keep what is playing there"), ("hold 4 seconds", "the original comes back; again, and the key is empty"))}
<details class="fine"><summary>More about chains</summary><ul>
  <li>A second pedal from the same step takes the first one's place.</li>
  <li>To turn another pedal's knobs, turn PRESETS or tap its lit key. An unlit key goes back to one pedal.</li>
  <li>Each pedal's Dry knob sets how much of the sound before it gets through.</li>
  <li>Undertoad's wah always acts first.</li>
</ul></details>
<p class="mg-go"><a class="btn go big" href="shelf/">More presets, and pedals to add or remove</a></p>"""
    use = pics.panel([p[1][:2] for p in PEDALS], "img/0.webp") + """<ol class="does">
  <li><i>1</i><span><b>PRESETS</b>Next pedal, every three clicks</span></li>
  <li><i>2</i><span><b>Knobs 1 to 4</b>The four on the screen</span></li>
  <li><i>3</i><span><b>GLO</b>Settings; again for the list of pedals</span></li>
  <li><i>4</i><span><b>HOME</b>Back to the pedal</span></li>
  <li><i>5</i><span><b>White keys 1 to 8</b>A pedal each</span></li>
  <li><i>6</i><span><b>White keys 9 to 14</b>A chain each</span></li>
</ol>
""" + pics.hold("The GLO button", ("tap", "settings"), ("hold half a second", "saves the knobs, the chain and the input"), ("keep holding, 1½ seconds", "this pedal's knobs go back to where they started"))
    body = f"""<div class="mg-cover" style="background:#1c1610;color:#f3ead7">
<div class="mg-words"><div><h1>The pedals</h1><p class="mg-gloss" style="color:#c9b99a">Eight, in one box</p></div><p class="mg-deck">For a guitar, a microphone or a stick-on pickup, with no computer. Play one, or chain up to four.</p></div>
<div class="mg-pic px"><img src="img/chain.webp" width="240" height="240" alt="The FX-1's list of pedals, three of them on, and the six presets"></div>
</div>
<nav class="mg-jump" aria-label="On this page"><a href="#eight"><i>01</i>The eight</a><a href="#plug"><i>02</i>Plug in</a><a href="#use"><i>03</i>Use it</a><a href="#chain"><i>04</i>Chain them</a></nav>
""" + feat(1, "Pick one", "The eight", tiles("img/", ""), "eight") + feat(2, "No computer", "What to plug into what", plug, "plug") \
        + feat(3, "The box", "Six things to touch", use, "use") + feat(4, "Up to four", "Chain them", ch, "chain")
    return page("The pedals", "Eight effects pedals in one FM-1, for a guitar, a microphone or a stick-on pickup with no computer: what to plug into what, and how to chain them.",
                "fx1/pedals/", (("#1c1610", "#f3ead7", "#c9b99a"), "#146c41", "#ece2cb"), body, site, by, version, "../../")


SHELF_CSS = """
.sh-top h1 { margin: 0; font: 600 clamp(38px, 6vw, 70px)/.95 var(--brand-display); text-transform: uppercase; }
.sh-top .mg-steps { margin-bottom: 18px; } .sh-two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px 34px; } .sh-two p { margin: 0 0 12px; } @media (max-width: 47.99rem) { .sh-two { grid-template-columns: minmax(0, 1fr); } }
.sh-top, .sh-dev { padding-left: 18px; padding-right: 18px; }
.sh-dev { padding-top: 18px; padding-bottom: 18px; border-top: 1px solid var(--brand-rule); }
.sh-dev h3 { margin: 18px 0 8px; }
.sh-list { list-style: none; display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 8px; margin: 0; padding: 0; }
.sh-list b { display: block; font: 600 18px/1.15 var(--brand-display); overflow-wrap: anywhere; }
.sh-list small { display: block; font: 400 12px/1.4 var(--brand-mono); }
.sh-list button:not(.btn) { width: 100%; height: 100%; padding: 12px 10px; text-align: left; cursor: pointer; border: 1px solid var(--brand-rule); background: none; color: var(--brand-muted); }
.sh-list button.on { background: var(--g); border-color: var(--g); color: var(--i); }
.sh-list button:not(.btn)[disabled] { cursor: default; }
.sh-list button:focus-visible, .pk-acts select:focus-visible { outline: 2px solid var(--brand-rust); outline-offset: 2px; }
.sh-list.six { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.sh-list.six li { padding: 12px 14px; border: 1px solid var(--brand-rule); }
.sh-acts { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 0; }
.sh-said { min-height: 1.6em; margin: 12px 0 0; }
.pk-acts select { max-width: 100%; padding: 8px; border: 1px solid rgba(255, 255, 255, .5); background: var(--d); color: inherit; font: 400 13px/1.3 var(--brand-mono); }
.pk-notes a.btn { text-decoration: none; }
.pk-notes .btn:not(.go):hover:not([disabled]) { color: #fff; }
.pk-notes [disabled] { opacity: .5; }
.pk-art.many { display: flex; align-items: center; justify-content: center; gap: 6px; padding: 10px; }
.pk-art.many img { flex: 0 1 auto; min-width: 0; width: auto; max-width: 48%; height: auto; aspect-ratio: 1; }
.pk-art img { image-rendering: pixelated; }
.pk-art:not(.many) img { object-fit: contain; }
.pk-title b { font-size: clamp(26px, 8.4cqw, 42px); }
@media (max-width: 47.99rem) { .sh-list, .sh-list.six { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
"""
MOTH_T = ("Chorus", "Flange", "Phase", "Trem", "Vibrato", "Warble", "Lo-fi")
LION_T = ("Organ", "Neon", "Robot", "Choir")
MOG_T = ("Back", "Stutter", "Chirp", "All")
CHOICES = {"Man-Moth": MOTH_T, "L-ion": LION_T, "Mogpie": MOG_T}


def shelf_page(site, by, version):
    """The pedals and presets as records (web/shelf): the crate's looks are the sound packs' own."""
    root = Path(__file__).resolve().parents[1] / "web"
    packs = (root / "packs" / "index.html").read_text(encoding="utf-8")
    looks = packs[packs.index(".pk-tabs {"):packs.index("</style>")] + "\n.pk-acts { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0 0 6px; }\n"
    data = {"pedals": [dict(name=p[0], slug=slug(p), line=p[4], g=p[1][0], i=p[1][1], a=p[2], t=p[3], knobs=[k[0] for k in p[5]],
                            types=CHOICES.get(p[0]), k=[CHOICES[p[0]].index(k[1]) if k[1] in CHOICES.get(p[0], ()) else int(k[1]) for k in p[5]]) for p in PEDALS],
            "presets": json.loads((root / "shelf" / "presets.json").read_text(encoding="utf-8"))}
    ink = [p[1][:2] for p in PEDALS]
    body = f"""<style>{looks}{SHELF_CSS}</style>
<div class="sh-top"><div class="mg-head" style="margin-top:22px"><div><p class="mg-kick">FX-1 2.0</p><h1>Add and remove pedals</h1></div></div>
<ol class="mg-steps dos" style="margin-top:16px">
  <li>{pics.icon("cable")}<b>Connect.</b> Plug the FX-1 into your computer.</li>
  <li>{pics.crate_pic([PEDALS[n][1][:2] for n in (0, 7, 3, 1)])}<b>Choose.</b> Flick through the crate and listen.</li>
  <li>{pics.icon("fx1")}<b>Put it on.</b> A preset goes on the white key you pick.</li>
</ol>
{pics.key_row([p[1][:2] for p in PEDALS], label="The white keys: 1 to 8 are the pedals, 9 to 14 are the presets")}
<p>It holds <b>eight pedals</b>, on white keys 1 to 8, and <b>six presets</b>, on 9 to 14. The crate here can hold as many more presets as you like.</p></div>
<section class="sh-dev" aria-label="Your FX-1">
<div class="pk-acts"><button class="btn go big" type="button" id="connect">Connect the FX-1</button></div>
<p class="sh-said" id="said" role="status">Listening works without one. Connecting needs Chrome or Edge, a USB cable, and the FX-1's Input set to Mac/PC.</p>
<div id="device" hidden>
<h3>Pedals on it</h3><ul class="sh-list" id="on-pedals"></ul>
<h3>Presets on it</h3><ul class="sh-list six" id="on-presets"></ul>
</div>
</section>
<section aria-label="The crate">
<nav class="pk-tabs" id="tabs" aria-label="What is in the crate"><button type="button" data-tab="presets"><b>Presets</b><small>ready-made chains</small></button><button type="button" data-tab="pedals"><b>Pedals</b><small>the eight</small></button></nav>
<div class="pk-bin" id="bin">
<div class="pk-crate" id="crate" tabindex="0" role="group" aria-label="The crate. Arrow keys, or a click on the front record, flick through it.">
<div class="pk-disc" aria-hidden="true"></div><div id="sleeves"></div>
<div class="pk-lip"><button type="button" id="back" aria-label="The one before">←</button><output id="where"></output><button type="button" id="next" aria-label="The next one">→</button></div>
</div>
<div class="pk-notes" id="notes"></div>
</div>
</section>
""" + feat(1, "Share one", "Add a preset from a file", """<p>Save a preset from your FX-1 as a file, above, and send it to someone. They add it here, and it joins the crate in their own browser.</p>
<p class="pk-acts"><button class="btn" type="button" id="add">Choose a file</button><input type="file" id="file" accept=".fx1preset" multiple hidden></p>""", "share") \
        + feat(2, "No computer", "On the FX-1 itself", f"""<ol class="press">
  <li><span class="cap">GLO</span>press twice: the list opens</li>
  <li><span class="cap keys">1 to 14</span>then hold a white key</li>
</ol>
<div class="sh-two">
<div><h3 class="sub">A pedal, off and back</h3>
{pics.key_row(ink, ring=4, label="Hold white key 4, Pygmalion")}<p>Hold its key for two seconds.</p>
{pics.key_row(ink, off=4, label="Key 4 is now empty; the other pedals stay where they are")}<p>It's off, and its knobs are kept. Hold the same key again to bring it back.</p></div>
<div><h3 class="sub">A preset, kept or taken off</h3>
{pics.key_row(ink, ring=11, label="Hold white key 11")}
{pics.hold("White keys 9 to 14", ("hold 1 second", "keep what is playing there"), ("hold 4 seconds", "take it off"))}
<p>If the preset was yours, the original comes back first. Hold again to empty the key.</p></div>
</div>
<details class="fine"><summary>What taking one off does, and the clips</summary><ul>
  <li>All eight pedals are built into FX-1. Taking one off hides it; it doesn't free any space. New pedals come with new versions of FX-1.</li>
  <li>The clips are a made harp played through the FX-1's own code on a computer, not a recording of an FM-1.</li>
</ul></details>""", "box") \
        + f"""<script type="application/json" id="shelf-data">{json.dumps(data).replace("<", chr(92) + "u003c")}</script>
<script src="../../../editor/link.js"></script>
<script src="shelf.js"></script>"""
    return page("Add and remove pedals", "The FX-1's pedals and presets as a crate of records: hear each one, then put it on your FX-1 or take it off over USB.",
                "fx1/pedals/shelf/", (("#1c1610", "#f3ead7", "#c9b99a"), "#146c41", "#ece2cb"), body, site, by, version, "../../../")


def pages(site, by, version):
    """(the page's key in FX-1's nav, its folder under fx1/pedals/, how far it is from the root, its html)"""
    yield "pedals", "", "../../", index_page(site, by, version)
    yield "shelf", "shelf", "../../../", shelf_page(site, by, version)
    for n, p in enumerate(PEDALS):
        yield slug(p), slug(p), "../../../", pedal_page(n, site, by, version)
