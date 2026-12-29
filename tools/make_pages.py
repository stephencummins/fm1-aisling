#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Make the AISLING site, as NACHTFAHRT's is made. Its home is https://aisling.stephen8n.com/ (Cloudflare Pages); the same
files go to GitHub Pages too (https://stephencummins.github.io/fm1-aisling/), where the links already out there point
(tools/publish_pages.sh). Its links between pages are relative, and every page names the home as its canonical address.

  favicon.svg, favicon-32.png, apple-touch-icon.png, mark.png, site.css, wall.js, fonts/
                              the harp, the bar, the look and the fonts every page shares (web/brand, tools/site_brand.py)
  _headers, _redirects        Cloudflare's (web/brand); GitHub Pages serves them as two stray files
  sitemap.xml, robots.txt     every page, for search engines (write_sitemap)
  404.html                    the page for an address the site does not have (web/brand); both hosts use it
  llms.txt                    the site in short, for assistants (web/brand/llms.txt, written by hand: a new page, or
                              a change to what has been tried, goes in there too)
  visualiser/                 the visualiser (web/visualiser)
  index.html                  the root: what AISLING is, then its four parts (site_brand.PRODUCTS), each
                              drawn, with how far it has got and its pages; the bar's switch goes between them too
  home/                       the root's cover in 3D: the model (web/home/fm1-3d.js), and the part of three.js it uses
  fm1/index.html              the FM-1's page: what AISLING is, and the ways in: install, try, the visualiser; then the
                              help (manual, controls, cheat sheet, troubleshooting), the download and the source
  fm1/controls/index.html     the FM-1's controls drawn (docs/img/fm1-controls.svg, tools/gen_fm1_figure.py, in the
                              FM-1's colours, chosen on the page), then the README's "In short"
  fx1/index.html, controls/, manual/, install/
                              AISLING FX-1, the FM-1 as a USB effects box: its page, its controls drawn
                              (docs/img/fx1-controls.svg) with docs/FX1.md's table, docs/FX1.md as a manual, and its
                              installer: the FM-1's page and code, worded for FX-1, writing FX-1's release package
  smk37/                      the SMK-37 Elite's pages, from its own tree (tools/make_pages_smk37.py --marks DIR, on its
                              branch): given --smk37 DIR (or SMK37_PAGES=DIR), they are copied in and given this site's
                              bar; without, the bar and the root point at where they are published on their own
  img/                        screenshots (docs/img), the card (docs/card.png, tools/make_card.py) and the
                              visualiser's painting (web/visualiser/share.jpg, also the page's preview image)
  emu/                        AISLING in the browser (build/emu, from web/emu/build.sh), with its screen reader's
                              words and voice in emu/reader/ (fm1-reader, at the commit web/emu/reader.pin names)
  editor/                     the editor (web/editor/index.html; its code from build/editor, web/editor/build.sh)
  packs/                      the sound packs' page (web/packs) and index.json: every packs/*.json, made by tools/make_pack.py
  packs/make/index.html       how to make a pack (tools/manual_html.py --part packs, from docs/PACKS.md and the keys)
  words/                      the screen reader's words files (web/words, from firmware/words.tsv)
  install/index.html          the web installer (web/amb_installer.html, with fm1pkg.js, fm1ota.js and
                              the package's metadata inlined; Chrome or Edge, Web MIDI)
  manual/index.html, img/     the manual (tools/manual_html.py, from docs/MANUAL.md)
  cheat/index.html            the cheat sheet: the flows, four drawings of the steps (web/cheat/), then the README's
                              "In short" (each control drawn as it looks) and pieces table; to print, those on one
                              sheet, then a page for each flow
  firmware/aisling-VERSION.fwsc   the package the installer writes; also the download
  firmware/aislingfx-2.0.fwsc     FX-1's, for fx1/install/: the release's asset, byte for byte (FX1_SHA256), from
                                  build/ or given with --fx1 FILE (or FX1_PKG=FILE)

  tools/make_pages.py build/aisling-0.1.fwsc 0.1 OUT_DIR [--smk37 DIR] [--fx1 FILE]

The package must be a release build (tools/mini_build.sh --release X.Y): its identity, FM-1_353XXYYZZ, is
what the installer checks the download against and what the FM-1 reports after the install. FX-1's is
FM-1_391XXYYZZ."""
import hashlib
import calendar
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SRC / "web"))
sys.path.insert(0, str(SRC / "tools"))
import pedal_pics
import pedals
import site_brand  # noqa: E402
from site_brand import NAV, PRODUCTS, SITE, stamp, switch  # noqa: E402
from make_site import product_of, strip_module  # noqa: E402  (Felucca's: the package format)

REPO = "https://github.com/stephencummins/fm1-aisling"
FX1_REPO, FX1_VERSION = "https://github.com/stephencummins/fx1-aisling", "2.0"           # its release
FX1_SHA256 = "17db516f34595d3cd9ed27c83502ea060424b23881b5ff6030c13f5c924be2e9"           # aislingfx-2.0.fwsc, its asset
SMK37_REPO, SMK37_VERSION = "https://github.com/stephencummins/smk37-aisling", "1.13.1"  # the Elite's
# the maker's mark: a gnome, its hat in AISLING's green, the way to the gnomes' page
GNOME = ('<a class="gnome" href="https://gnomes.stephen8n.com/" title="The gnomes: small music tools in the browser" style="border:0;text-decoration:none"><svg width="15" height="19" viewBox="5 2 22 27" role="img" aria-label="The gnomes" style="margin:-4px 0 -4px 7px;vertical-align:-4px"><path d="M7.4 19.4A8.6 8.6 0 0 1 24.6 19.4A8.6 8.6 0 0 1 18.6 27.6L16 24.6L13.4 27.6A8.6 8.6 0 0 1 7.4 19.4z" fill="#fff" stroke="#a99f8e"/><path d="M5.4 18.6L14.5 4.2Q16 2.7 17.5 4.2L26.6 18.6z" fill="#14603f"/><circle cx="16" cy="18.4" r="3.5" fill="#ff4b00"/></svg></a>')
BY = 'by CÚ_STE · <a href="https://www.stephen8n.com">www.stephen8n.com</a>' + GNOME

LANDING = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AISLING · generative ambient for the FM-1</title>
<meta name="description" content="A generative ambient instrument for the M-VAVE FM-1 that starts in Ireland, with harps and a flute over a held drone, and travels to Istanbul, the Punjab, Tokyo and Addis Ababa. Let it play for hours, or play along on the keys.">
<meta property="og:title" content="AISLING · generative ambient for the FM-1">
<meta property="og:description" content="A generative ambient instrument for the M-VAVE FM-1 that starts in Ireland. Install it from the browser, try it without one, and watch it paint an Irish landscape.">
<meta property="og:url" content="__SITE__fm1/">
<meta property="og:image" content="__SITE__img/visualiser.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
/* The FM-1's page's own: the layers' colours on the list (3:1 or more on the vellum), what's new in two columns.
   The rest is the site's (web/brand/site.css): its magazine parts, mg-* */
:root { --drone: #6a44b3; --seq: #b02f7c; --lead: #9a6400; --seq2: #1d6a94; --atmos: #7a6a54; }
.mg-pic.px { align-items: center; justify-content: center; background: #146c41; }
.mg-pic.px img { width: min(100%, 384px); height: auto; aspect-ratio: 1; }
.pane p, .mg-in p { margin: 0 0 10px; }
.pane p:last-child, .mg-in p:last-child { margin-bottom: 0; }
ul.new { list-style: square; padding-left: 1.2rem; margin: 0; columns: 2; column-gap: 32px; }
ul.new li { margin: 0 0 6px; break-inside: avoid; }
ul.new li::marker { color: var(--brand-green); }
ul.new b { font-weight: 400; color: var(--brand-green); }
ul.layers { list-style: square; padding-left: 1.2rem; margin: 0 0 10px; }
ul.layers li { margin: 0 0 10px; }
ul.layers li.d::marker { color: var(--drone); } ul.layers li.s::marker { color: var(--seq); }
ul.layers li.l::marker { color: var(--lead); } ul.layers li.t::marker { color: var(--seq2); }
ul.layers li.a::marker { color: var(--atmos); }
p.small { color: var(--brand-muted); font-size: 12.5px; }
.mg-in p b { font-weight: 400; color: var(--brand-green); }
@media (max-width: 47.99rem) { ul.new { columns: 1; } }
</style>
<!--AISLING-HEAD-->
</head>
<body>
<!--AISLING-BAR-->
<main class="bench">
<div class="strip">
<p class="lab"><b>aisling</b> · generative ambient for the M-VAVE FM-1</p>
<p class="lab">v__VERSION__ · __BY__</p>
</div>

<div class="mg-cover">
<div class="mg-words">
<div>
<h1>Aisling</h1>
<p class="mg-gloss">Said ASH-ling: Irish for a dream or a vision, and a pun on <i>AI Synth Link</i>.</p>
</div>
<p class="mg-deck">Ambient music for the FM-1 that starts in Ireland, with harps and a flute over a held drone, and travels from there. Let it play for hours, or play the flute with it.</p>
</div>
<div class="mg-pic px"><img src="img/card.png" width="240" height="240" alt="A gold 8-bit harp on green"></div>
</div>

<nav class="mg-jump" aria-label="On this page">
<a href="#try"><i>01</i>Try it</a><a href="#controls"><i>02</i>Controls</a><a href="#install"><i>03</i>Install</a><a href="#visualiser"><i>04</i>Visualiser</a><a href="#voxbox"><i>05</i>Voxbox</a><a href="#cheat"><i>06</i>Cheat sheet</a>
</nav>

<section class="mg-feat" id="try" aria-labelledby="tryh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">01</div>
<div><p class="mg-kick">The emulator</p><h2 id="tryh">Try it in your browser</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The same code the FM-1 runs, <em>with sound</em>. No FM-1 needed.</p>
<p class="mg-go"><a class="btn go big" href="emu/">Open the emulator</a></p>
<p class="mg-small">Mouse, touch or keyboard. Slide the visualiser up beneath it to watch what it plays painted.</p>
<p class="mg-small">New: on a phone it is <a href="emu/?app">an app</a>, full screen from the home screen. <a href="./#app">How</a>. Tested on an iPhone, in Safari and Chrome.</p>
</div>
<div class="mg-shots">
  <img src="img/screen-launch.png" width="240" height="240" alt="The launch screen: a green triskele, AISLING, by CU_STE, www.stephen8n.com">
  <img src="img/screen-main.png" width="240" height="240" alt="The main screen: a harp whose five strings are the layers' meters, and the chord's name among orbiting dots">
  <img src="img/screen-perform.png" width="240" height="240" alt="PERFORM at rest: a map of the 27 effects, a green triskele, and Filter, Wet, Energy and Chorus on the knobs">
</div>
</div>
</section>

<section class="mg-feat" id="controls" aria-labelledby="controlsh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">02</div>
<div><p class="mg-kick">The controls</p><h2 id="controlsh">Every knob, button and key</h2></div></div>
<a class="mg-draw" href="fm1/controls/" title="The controls page">__PANEL__</a>
<p class="mg-stand" style="margin-top:18px">The FM-1 drawn, each control labelled with what it does, <em>in your FM-1's colours</em>.</p>
<p class="mg-go" style="margin:0"><a class="btn go big" href="fm1/controls/">See the controls</a></p>
</section>

<section class="mg-feat" id="install" aria-labelledby="installh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">03</div>
<div><p class="mg-kick">Install</p><h2 id="installh">Put it on your FM-1</h2></div></div>
<ol class="mg-steps">
<li><b>Chrome or Edge,</b> on a computer.</li>
<li><b>The FM-1,</b> connected by a USB data cable.</li>
<li><b>Nothing to install:</b> the page does it from the browser.</li>
</ol>
<p class="mg-go"><a class="btn go big" href="install/">Install v__VERSION__</a></p>
<p class="mg-small"><a href="manual/#s13">If it goes wrong</a> · <a href="install/#stock">Back to stock</a> ·
<a href="firmware/__PKG__">Download __PKG__</a> · No FM-1 yet? <a href="https://store.stephen8n.com/#g-fm1">Where to buy one</a></p>
</section>

<div class="mg-three">
<section id="visualiser" aria-labelledby="vish">
<div class="mg-num" aria-hidden="true">04</div>
<a class="mg-tile" href="visualiser/" tabindex="-1"><img src="img/visualiser.jpg" width="1200" height="630" loading="lazy" alt="The visualiser: the FM-1's layers painted in heather and peat colours on vellum"></a>
<h2 id="vish">Visualiser</h2>
<p>The FM-1 paints an Irish landscape from its MIDI: the flute the sky, the harps the hills, the drone the bog. Demo paints without an FM-1.</p>
<p class="mg-go"><a class="btn go" href="visualiser/">Open the visualiser</a></p>
</section>
<section id="voxbox" aria-labelledby="voxboxh">
<div class="mg-num" aria-hidden="true">05</div>
<a class="mg-tile" href="voxbox/" tabindex="-1"><img src="voxbox/img/over-fm1.jpg" width="1280" height="720" loading="lazy" alt="A small touch screen on a stand above the FM-1, showing the landscape in mauve, pink and gold"></a>
<h2 id="voxboxh">Voxbox</h2>
<p>A touch screen beside the FM-1: the landscape, the FM-1's own screen bigger, its knobs under your finger. A kit you put together.</p>
<p class="mg-go"><a class="btn go" href="voxbox/">See the VOXBOX</a></p>
</section>
<section id="cheat" aria-labelledby="cheath">
<div class="mg-num" aria-hidden="true">06</div>
<a class="mg-tile type" href="cheat/" tabindex="-1" aria-hidden="true"><span><small>more what you'd call</small>Guidelines<small>than actual rules</small></span></a>
<h2 id="cheath">Cheat sheet</h2>
<p>The steps drawn as flows, then every control and the eight pieces, to print on one sheet.</p>
<p class="mg-go"><a class="btn go" href="cheat/">Open the cheat sheet</a></p>
</section>
</div>

<nav class="mg-also" aria-label="More"><span>also</span>
<a href="manual/">Manual</a><a href="editor/">Editor</a><a href="https://gear.stephen8n.com/">Gear</a><a href="__REPO__">Source</a>
</nav>

<section class="mg-fold" aria-label="More about AISLING">
<details><summary>New in v__VERSION__</summary><div class="mg-in" style="max-width:none">
__NEW__
</div></details>
<details><summary>Listen, and play <small>the white keys, the black keys, PERFORM</small></summary><div class="mg-in">
<p>AISLING plays itself from the moment it is switched on, and it never ends: each piece opens from the drone,
flows, gives the flute its turn, crosses a bridge and starts its long rise again. You are invited in. The <b>white
keys</b> play the flute in the piece's scale, so every note fits; play a phrase and it becomes the flute's theme. The
<b>black keys</b> are effects while held: Ceo (KYOH, fog), Macalla (MOCK-al-a, an echo), Fras (FRASS, a burst of rain), Rise and Close sweep
every filter, Transpose lifts the harps, and more. SELECT turns the level of the layer you are looking at; in PERFORM (SEL)
every key is an effect on the whole music while held, 27 of them, and the knobs push Filter, Wet, Energy and Chorus.</p>
</div></details>
<details><summary>What it plays <small>five layers, eight pieces</small></summary><div class="mg-in">
<ul class="layers">
  <li class="d"><b class="lead">Drone.</b> Organ, strings, a reed drone, glass or a choir whose vowel moves, with the root an octave below; its chords swing slowly between two tonics, as the old tunes do.</li>
  <li class="s"><b class="lead">Sequence.</b> The harp: a wire-strung harp's ostinato, often twelve notes in a jig's threes, repeated by the echo, its filter wandering.</li>
  <li class="t"><b class="lead">Sequence 2.</b> A second harp, a step shorter and often an octave down, so the two drift apart and meet again.</li>
  <li class="l"><b class="lead">Lead.</b> The flute, far back in the reverb, phrasing in calls and answers; or your own melody on the keys.</li>
  <li class="a"><b class="lead">Atmosphere.</b> Surf, wind, rain, a turf fire, a curlew or a wind chime, where a piece wants it.</li>
</ul>
<p>Eight pieces: Skellig, Burren, Aran, Carolan, Blasket, Samhain (SOW-in), Connemara and Tir na nOg (teer na NOHG), in
the old modes and the pipes' keys, each remembering how you left it. Every layer has its sound pages and a Move page, where its filter wanders
relative to the knob you set.</p>
</div></details>
</section>

<div class="pane">
<p class="small">AISLING is by CÚ_STE (<a href="https://www.stephen8n.com">www.stephen8n.com</a>). It is a fork of
<a href="https://github.com/FartyPants/fm1-nachtfahrt">NACHTFAHRT</a> by FartyPants, based on
<a href="https://github.com/sbegueria/fm1-dub">DUB-1</a> by sbegueria, itself based on
<a href="https://github.com/charlesvestal/fm1-amb">AMB-1</a> by Charles Vestal; its granular cloud follows JIANT's;
the platform is Felucca by Leo Kuroshita (Hügelton Instruments). GPL-3.0.
M-VAVE and FM-1 are trademarks of their owners. AISLING is not affiliated with M-VAVE, Hügelton Instruments or
NACHTFAHRT's author. Its faces are Barlow Semi Condensed, IBM Plex Mono and Uncial Antiqua (SIL OFL 1.1).</p>
</div>
</main>
</body>
</html>
"""

CHEAT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AISLING cheat sheet</title>
<meta name="description" content="AISLING's steps drawn as flows (changing a sound, playing the effects, every button's pages), then every control and the eight pieces, to print on one sheet.">
<style>
/* On the site's bench on screen (web/brand/site.css); black on white to print, small enough for one sheet */
.wrap { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; vertical-align: top; padding: 5px 8px 5px 0; border-top: 1px solid var(--brand-rule); }
th { font-weight: 400; font-size: 12.5px; color: var(--brand-muted); border-top: 0; }
td b, td i { font-weight: 400; font-style: normal; color: var(--brand-green); }
td:first-child { white-space: nowrap; }
.jump { line-height: 1.8; }
.vh { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
/* The controls, each drawn as the FM-1's panel draws it (docs/img/fm1-panel.svg), beside its job in short lines. In the
   jobs, a button's name is the button and the knobs' names come after a knob */
.fm-ctl { margin: 0; columns: 2 25rem; column-gap: 36px; }
.fm-c { break-inside: avoid; display: grid; grid-template-columns: 7.6rem minmax(0, 1fr); gap: 0 12px; padding: 9px 0 10px;
        border-top: 1px solid var(--brand-rule); }
.fm-c dt { padding-top: 1px; display: flex; flex-wrap: wrap; gap: 4px; align-content: flex-start; align-items: flex-start; }
.fm-c dd { margin: 0; font-size: 12.5px; line-height: 1.55; }
.fm-c p, .fm-pages { margin: 0; }
.fm-c dd > * + * { margin-top: 3px; }
.fm-c b { font: 600 15px/1.3 var(--brand-display); letter-spacing: .01em; color: var(--brand-ink); }
.fm-pages { padding: 0; list-style: none; counter-reset: fm-pg; }
.fm-pages li { counter-increment: fm-pg; display: grid; grid-template-columns: 15px minmax(0, 1fr); gap: 0 7px; }
.fm-pages li + li { margin-top: 2px; }
.fm-pages li::before { content: counter(fm-pg); width: 15px; height: 15px; margin-top: 2px; border-radius: 50%;
        background: var(--brand-green); color: #fff; font: 600 11px/15px var(--brand-display); text-align: center; }
.fm-kn, .fm-note { color: var(--brand-muted); }
.fm-kn { white-space: normal; }
.fm-kn::before, .fm-knob::before { content: ""; display: inline-block; box-sizing: border-box; width: 11px; height: 11px;
        margin: 0 6px 0 3px; vertical-align: -1px; border-radius: 50%; box-shadow: 0 0 0 1.5px #ab5636;
        background: linear-gradient(#fbf0e4, #fbf0e4) 50% 1px / 2px 4px no-repeat, #1c1614;
        -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.fm-tag { display: inline-block; min-width: 4.2em; font: 600 11px/1 var(--brand-display); letter-spacing: .09em;
        text-transform: uppercase; color: var(--brand-muted); }
/* a button: rust, a darker edge, its name in cream capitals, as on the panel */
.fm-btn { display: inline-block; box-sizing: border-box; padding: .22em .5em .16em; border: 1.5px solid #5a2c23;
        border-radius: .45em; background: #8f4d40; color: #fbf0e4; box-shadow: inset 0 1px 0 rgb(255 255 255 / .14);
        font: 600 .78em/1.15 "Helvetica Neue", Helvetica, Arial, sans-serif; letter-spacing: .05em; text-align: center;
        white-space: nowrap; vertical-align: .06em; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.fm-btn + .fm-btn { margin-left: 4px; }
dt .fm-btn { min-width: 58px; padding: 6px 9px 5px; border-radius: 8px; font-size: 13px; }
dt .fm-btn + .fm-btn { margin-left: 0; }
dt .fm-btn:not(:only-child) { min-width: 0; padding-inline: 6px; }
.fm-key + .fm-tag { min-width: 0; margin-left: 2px; }
/* a key: white or black, square at the top, as the keybed's */
.fm-key { display: inline-block; box-sizing: border-box; padding: .4em .45em .14em; border: 1.5px solid #2b2219;
        border-radius: 0 0 .35em .35em; background: #fff; color: #2b2219;
        font: 600 .78em/1.15 "Helvetica Neue", Helvetica, Arial, sans-serif; letter-spacing: .04em; white-space: nowrap;
        vertical-align: .06em; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.fm-key.black { background: #1c1614; border-color: #1c1614; color: #fbf0e4; }
dt .fm-key { padding: 14px 9px 5px; font-size: 13px; }
/* a knob: black on a rust ring with a cream pointer, its name in capitals beside it */
.fm-knob { display: inline-flex; align-items: center; font: 600 13px/1.2 "Helvetica Neue", Helvetica, Arial, sans-serif;
        letter-spacing: .06em; color: #24110a; }
.fm-knob::before { width: 22px; height: 22px; margin: 2px 8px 2px 3px; box-shadow: 0 0 0 3px #ab5636;
        background-size: 3px 7px; background-position: 50% 2px; }
@media (max-width: 30rem) {
  .fm-c { grid-template-columns: minmax(0, 1fr); }
  .fm-c dt { margin-bottom: 6px; }
}
@media (min-width: 56.25rem) { .jump-hint { display: none; } }
/* The flows: four drawings, each drawn at 1123 by 794 (A4 landscape) and scaled to the bench by the script at the end of the
   page. They stop shrinking while they can still be read, and from there each scrolls sideways in its own box */
.flow { overflow-x: auto; overflow-y: hidden; }
.flow:focus-visible { outline: 2px solid var(--brand-ink); outline-offset: -2px; }
.flow-size { width: calc(1123px * var(--s, 1)); height: calc(794px * var(--s, 1)); }
.flow-board { position: relative; width: 1123px; height: 794px; overflow: hidden; background: #fff; color: #2b2219;
              font: 400 12px/16px var(--brand-mono); transform: scale(var(--s, 1)); transform-origin: 0 0;
              -webkit-print-color-adjust: exact; print-color-adjust: exact; }
__FLOWS_CSS__@media print {
  body.cheat { font-size: 7.5pt; line-height: 1.3; }
  body.cheat .pane { padding: 0; margin-top: .6rem; }
  body.cheat .bench > * + * { border-top: 0; }
  body.cheat .lab, body.cheat .bh { font-size: 7.5pt; }
  body.cheat .bh { margin-bottom: 2px; }
  th { font-size: 7.5pt; }
  th, td { padding: 2px 6px 2px 0; }
  tr { break-inside: avoid; }
  /* the sheet first, as before the flows were put at the top: the controls and the pieces, then a page each for them */
  body.cheat .bench { display: flex; flex-direction: column; }
  body.cheat .strip { order: -2; }
  body.cheat .ref { order: -1; }
  .fm-ctl { columns: 2; column-gap: 18px; }
  .fm-c { grid-template-columns: 5.4rem minmax(0, 1fr); gap: 0 8px; padding: 3px 0; }
  .fm-c dd { font-size: 7.5pt; line-height: 1.3; }
  .fm-c dd > * + *, .fm-pages li + li { margin-top: 0; }
  .fm-c b { font-size: 8.5pt; }
  .fm-tag { font-size: 6.5pt; }
  dt .fm-btn { min-width: 40px; padding: 3px 6px 2px; border-radius: 5px; font-size: 7.5pt; }
  dt .fm-btn:not(:only-child) { min-width: 0; padding-inline: 4px; }
  dt .fm-key { padding: 8px 6px 2px; font-size: 7.5pt; }
  .fm-knob { font-size: 7.5pt; }
  .fm-knob::before { width: 13px; height: 13px; margin: 2px 6px 2px 2px; box-shadow: 0 0 0 2px #ab5636; background-size: 2px 4px; background-position: 50% 1px; }
  @page { margin: 10mm; }
  /* after the sheet, a landscape page each. (A hair under A4, or each brings a blank page with it) */
  @page flow { size: A4 landscape; margin: 0; }
  body.cheat .jump { display: none; }
  body.cheat .flow { page: flow; break-before: page; overflow: visible; }
  .flow-size { width: auto; height: auto; }
  .flow-board { width: 1122px; height: 793px; transform: none; }
}
</style>
<!--AISLING-HEAD-->
</head>
<body class="cheat">
<!--AISLING-BAR-->
<main class="bench">
<div class="strip">
<h1 class="lab"><b>cheat sheet</b> · AISLING v__VERSION__</h1>
<p class="lab">__BY__</p>
</div>
<nav class="pane lab jump" aria-label="On this page">The steps, drawn: <a href="#flow-lead">change the Lead's instrument</a> · <a href="#flow-layers">any layer's sound</a> · <a href="#flow-perform">play the effects</a> · <a href="#flow-pages">every button's pages</a><span class="jump-hint"> (on a small screen, scroll each one sideways)</span>. Under them, in words: <a href="#controls">every control</a> · <a href="#pieces">the pieces</a></nav>
__FLOWS__
<section class="pane ref" id="controls">
<h2 class="bh">Every control</h2>
<dl class="fm-ctl">
__CONTROLS__
</dl>
</section>
<section class="pane ref" id="pieces">
<h2 class="bh">The pieces</h2>
<div class="wrap">__PIECES__</div>
</section>
</main>
<script>
// each flow to the bench's width, as far down as it can still be read
(function () {
  var flows = document.querySelectorAll(".flow");
  function fit() {
    flows.forEach(function (f) { f.style.setProperty("--s", Math.max(f.clientWidth / 1123, 0.8)); });
  }
  fit();
  addEventListener("resize", fit);
}());
</script>
</body>
</html>
"""


CHOOSER = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>{ const q = new URLSearchParams(location.search); if (['embed', 'clean', 'scene', 'ground', 'palette', 'demo'].some((k) => q.has(k))) location.replace('visualiser/' + location.search + location.hash) }</script>
<title>AISLING · generative ambient for the FM-1 and the SMK-37</title>
<meta name="description" content="AISLING is a generative ambient instrument that starts in Ireland, with harps and a flute over a held drone, and travels to Istanbul, the Punjab, Tokyo and Addis Ababa. It runs on the M-VAVE FM-1 and the SMK-37 Elite, and AISLING FX-1 makes an FM-1 an effects box for a computer's sound.">
<meta property="og:title" content="AISLING · generative ambient for the FM-1 and the SMK-37">
<meta property="og:description" content="A generative ambient instrument that starts in Ireland, for the M-VAVE FM-1 and the SMK-37 Elite, and AISLING FX-1, an FM-1 as a USB effects box.">
<meta property="og:url" content="__SITE__">
<meta property="og:image" content="__SITE__img/visualiser.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
/* The root's own: the cover (web/home/), the news, then the three things it runs on side by side, numbered and pictured (the drawings without
   their words: here they only tell them apart; FX-1's is a photo of an FM-1 running it), with how far each has got and
   its pages; then the emulator, the screen, the store. The rest is the site's (web/brand/site.css), its mg-* parts */
.ask { margin: 0; padding: 22px 22px 18px; font: 600 clamp(30px, 5vw, 58px)/.98 var(--brand-display); text-transform: uppercase; }
.ask small { display: block; margin: 0 0 6px; font: 400 12px/1.3 var(--brand-mono); letter-spacing: .12em; color: var(--brand-rust); }
.band { border-top: 1px solid var(--brand-rule); }
.band .mg-head { margin-bottom: 18px; }
.posts { margin: 14px 0 0; font: 600 22px/1.2 var(--brand-display); letter-spacing: .02em; text-transform: uppercase; }
.posts b { color: var(--brand-green); font-weight: 600; }
#store .mg-num, #new .mg-num, #run4 .mg-num, #app .mg-num { font-size: clamp(56px, 8vw, 104px); text-transform: uppercase; }
#app .how { margin: 22px 0 10px; font: 600 22px/1.1 var(--brand-display); text-transform: uppercase; }
#app .mg-split { align-items: center; }
.band .shot { display: block; border: 1px solid var(--brand-rule); }
.band .shot img { display: block; width: 100%; height: auto; max-height: 340px; object-fit: cover; }
/* the tip cup, in the cover's corner: our own drawing. Steam all the time; every 14 seconds a sugar lump goes in and it wiggles */
.cup { position: absolute; top: 14px; right: 16px; display: block; width: 64px; text-align: center; text-decoration: none; color: #f3ead7;
       font: 400 11px/1.2 var(--brand-mono, monospace); }
.cup svg { display: block; width: 64px; height: 64px; overflow: visible; }
.cup:hover { color: #e9a23b; }
.cup .mug { transform-origin: 8px 14px; animation: cup-wiggle 14s ease-in-out infinite; }
.cup:hover .mug { animation: cup-wiggle 1.4s ease-in-out infinite; }
.cup .steam rect { animation: cup-steam 3.2s linear infinite; opacity: 0; }
.cup .steam rect:nth-child(2) { animation-delay: 1.1s; } .cup .steam rect:nth-child(3) { animation-delay: 2.1s; }
.cup .lump { animation: cup-lump 14s linear infinite; opacity: 0; }
.cup .plop { animation: cup-plop 14s linear infinite; opacity: 0; }
@keyframes cup-wiggle { 0%, 52%, 64%, 100% { transform: rotate(0); } 54% { transform: rotate(-7deg); } 57% { transform: rotate(6deg); }
                        60% { transform: rotate(-4deg); } 62% { transform: rotate(2deg); } }
@keyframes cup-steam { 0% { transform: translateY(1px); opacity: 0; } 25% { opacity: .75; } 100% { transform: translateY(-4px); opacity: 0; } }
@keyframes cup-lump { 0%, 44% { transform: translateY(-7px); opacity: 0; } 45% { transform: translateY(-7px); opacity: 1; }
                      51% { transform: translateY(0); opacity: 1; } 52%, 100% { transform: translateY(0); opacity: 0; } }
@keyframes cup-plop { 0%, 51% { transform: translateY(0); opacity: 0; } 52% { opacity: 1; } 55% { transform: translateY(-2px); opacity: 0; } 100% { opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .cup .mug, .cup .lump, .cup .plop, .cup .steam rect { animation: none; } .cup .steam rect { opacity: .6; } }
.parts { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: var(--brand-rule); }
.part { display: flex; flex-direction: column; min-width: 0; background: var(--brand-ground); }
.part > a { display: block; flex: 1; padding: 16px 16px 12px; color: var(--brand-ink); text-decoration: none; }
.part > a:hover { background: var(--brand-strip); color: var(--brand-ink); }
.part > a:focus-visible { outline-offset: -3px; }
.pic { height: 168px; margin: 0 0 14px; }
.pic svg { display: block; width: 100%; height: 100%; }
.pic svg text { display: none; }
.pic img { display: block; width: 100%; height: 100%; object-fit: contain; }
.pic img.photo { object-fit: cover; }
.part .mg-num { margin: 0 0 14px; font-size: clamp(60px, 7vw, 92px); -webkit-text-stroke-width: 1.5px; }
.part h2 { margin: 0 0 6px; font: 600 clamp(30px, 3vw, 38px)/1 var(--brand-display); letter-spacing: .04em; text-transform: uppercase; }
.part > a:hover h2 { color: var(--brand-green); }
.state { margin: 0 0 8px; font-size: 12px; letter-spacing: .03em; color: var(--brand-rust); }
.state.out { color: var(--brand-green); }
.does { margin: 0; font-size: 13px; }
.part ul { display: flex; flex-wrap: wrap; gap: 6px; list-style: none; margin: 0; padding: 0 16px 16px; }
p.small { margin: 0; color: var(--brand-muted); font-size: 12.5px; }
/* the store's skins, each on the case it suits best: the store's own pictures, in web/brand/skins/ */
.skins { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 10px; list-style: none; margin: 14px 0 0; padding: 0; }
.skins a { display: block; text-decoration: none; color: inherit; }
.skins img { display: block; width: 100%; height: auto; aspect-ratio: 640 / 382; border-radius: 6px; background: var(--brand-line, #ddd);
  transition: transform .15s ease; }
.skins a:hover img, .skins a:focus-visible img { transform: translateY(-3px) rotate(-1deg); }
.skins span { display: block; margin-top: 6px; font: 400 12px/1.2 var(--brand-mono, monospace); color: var(--brand-muted); }
@media (max-width: 59.99rem) { .skins { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
@media (max-width: 29.99rem) { .skins { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (prefers-reduced-motion: reduce) { .skins img { transition: none; } .skins a:hover img, .skins a:focus-visible img { transform: none; } }
/* narrower: one under another, the drawing beside the words; a phone: the drawing above them */
@media (max-width: 59.99rem) {
  .parts { grid-template-columns: minmax(0, 1fr); }
  .part > a { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); column-gap: 20px; align-content: start; }
  .part > a > * { grid-column: 2; }
  .part > a > .pic { grid-column: 1; grid-row: 1 / span 4; height: 150px; margin: 0; align-self: center; }
}
@media (max-width: 29.99rem) {
  .part > a { display: block; }
  .part > a > .pic { height: 130px; margin: 0 0 12px; }
  .cup { width: 48px; top: 10px; right: 10px; } .cup svg { width: 48px; height: 48px; }
}
__HERO_CSS__</style>
<!--AISLING-HEAD-->
</head>
<body>
<!--AISLING-BAR-->
<main>
__HERO__
<div class="bench">
<div class="strip">
<p class="lab"><b>aisling</b> · generative ambient, from Ireland outwards, for M-VAVE's FM-1 and SMK-37 Elite</p>
<p class="lab">__BY__</p>
</div>

<section class="mg-feat" id="news" aria-labelledby="newsh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">News</div>
<div><p class="mg-kick">Newest first</p><h2 id="newsh">What's new</h2></div></div>
<ul class="news">
__NEWS__
</ul>
</section>

<section class="mg-feat band store" id="store" aria-labelledby="storeh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Store</div>
<div><p class="mg-kick">The store · open now</p><h2 id="storeh">Skins for the FM-1</h2></div></div>
<p class="mg-stand">Vinyl skins and decals, printed and die-cut, <em>for any case colour and any firmware</em>, with the gear that goes with it.</p>
<p class="posts">Posted to <b>the UK</b>, <b>the US</b> and <b>20 EU countries</b></p>
<ul class="skins">
<li><a href="https://store.stephen8n.com/#p-swatch"><img src="skins/swatch.webp" width="640" height="382" loading="lazy" alt="The Swatch skin on a cool grey FM-1"><span>Swatch</span></a></li>
<li><a href="https://store.stephen8n.com/#p-flightdeck"><img src="skins/flightdeck.webp" width="640" height="382" loading="lazy" alt="The Flight Deck skin on a cool grey FM-1"><span>Flight Deck</span></a></li>
<li><a href="https://store.stephen8n.com/#p-kinetic"><img src="skins/kinetic.webp" width="640" height="382" loading="lazy" alt="The Kinetic skin on a cool grey FM-1"><span>Kinetic</span></a></li>
<li><a href="https://store.stephen8n.com/#p-map"><img src="skins/map.webp" width="640" height="382" loading="lazy" alt="The Map skin on a white-blue FM-1"><span>Map</span></a></li>
<li><a href="https://store.stephen8n.com/#p-neonrain"><img src="skins/neonrain.webp" width="640" height="382" loading="lazy" alt="The Neon Rain skin on a black FM-1"><span>Neon Rain</span></a></li>
<li><a href="https://store.stephen8n.com/#p-synthwave"><img src="skins/synthwave.webp" width="640" height="382" loading="lazy" alt="The Synthwave skin on a black FM-1"><span>Synthwave</span></a></li>
<li><a href="https://store.stephen8n.com/#p-ticker"><img src="skins/ticker.webp" width="640" height="382" loading="lazy" alt="The Ticker skin on a black FM-1"><span>Ticker</span></a></li>
<li><a href="https://store.stephen8n.com/#p-brush"><img src="skins/brush.webp" width="640" height="382" loading="lazy" alt="The Brush skin on a black and green FM-1"><span>Brush</span></a></li>
</ul>
<p class="mg-go" style="margin:18px 0 8px"><a class="btn go big" href="https://store.stephen8n.com/">Look around the store</a></p>
<p class="mg-small">Or wear one: <a href="https://store.stephen8n.com/shirt/">the FM-1 t-shirt drawing</a> is free to download and print.</p>
<p class="mg-small">Open since 27 November 2026. £14.99 a skin. Postage, per order: free in the UK, £6.99 to the US, £7.99 to the EU.</p>
</section>

<section class="mg-feat band" id="v1131" aria-labelledby="v1131h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.13.1</div>
<div><p class="mg-kick">What's new · AISLING 1.13.1 · December 2026</p><h2 id="v1131h">A new look</h2></div></div>
<p class="mg-stand">The squares behind this website are behind AISLING's screen now, and the pieces that play a <em>koto</em> show one.</p>
<ul>
<li><b>Squares behind the pages.</b> Faint ones, in each pack's own colours. Every piece lays them out differently.</li>
<li><b>A koto on the screen.</b> It takes the harp's place in all eight pieces of the <a href="packs/#engawa">Engawa pack</a>, with a string for each layer.</li>
</ul>
<figure class="shot" style="margin:1rem 0 1.25rem;display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:540px">
<img src="img/screen-main.png" width="240" height="240" loading="lazy" alt="The main screen in Carolan: the harp over faint squares of heather and green" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-koto.png" width="240" height="240" loading="lazy" alt="The main screen in an Engawa piece: a koto stood on end with five coloured strings, over faint squares of pink, green and lilac on a light screen" style="width:100%;height:auto;border-radius:8px">
<figcaption class="mg-small" style="grid-column:1/-1;padding:0 8px 8px">Carolan, and Hanami from the Engawa pack, from the emulator.</figcaption>
</figure>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a></p>
<p class="mg-small">Nothing in the sound has changed. Your saved pieces and your pack stay. The SMK-37 Elite has 1.13.1 too, on <a href="smk37/">its own page</a>.</p>
</section>

<section class="mg-feat band" id="v113" aria-labelledby="v113h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.13</div>
<div><p class="mg-kick">What's new · AISLING 1.13 · December 2026</p><h2 id="v113h">Late night in Addis</h2></div></div>
<p class="mg-stand">Sing over it: AISLING takes a <em>microphone</em>. It plays music from <em>Addis Ababa</em> too, with a vibraphone, congas and a new pack of eight pieces. And there are gnomes in the quilt.</p>
<ul>
<li><b>A microphone.</b> A voice or an instrument over the piece, through its echo and reverb. It plugs into a USB sound card, and the card, with a charger, into the FM-1. <a href="manual/#a-microphone">How to connect it</a>. If yours is Teenage Engineering's fx-mic, <a href="https://gnomes.stephen8n.com/mic/">Mic Gnome</a> makes its effects.</li>
<li><b>The Vibes.</b> A vibraphone on the Lead and on the Sequence. The notes ring on over each other, with the slow sway of its motor.</li>
<li><b>The Tumbao.</b> A pair of congas on Sequence 2, and a plucked bass going round under them.</li>
<li><b>A xylophone on the screen.</b> While the congas play it takes the harp's place, a bar for each layer.</li>
<li><b>Two Ethiopian scales.</b> Bati and Anchihoye, on the Key page.</li>
<li><b>The Addis pack.</b> Four pieces by day, Rain on Tin, Buna, Adey Abeba and Merkato, and four by night: Entoto, Abay, Last Taxi and “Piassa, Late”.</li>
<li><b>Gnomes in the quilt.</b> Leave the Aisling page alone for 20 seconds and see who turns up. The <a href="https://gnomes.stephen8n.com/">other gnomes</a> are small music tools in the browser.</li>
</ul>
<figure class="shot" style="margin:1rem 0 1.25rem;display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:540px">
<img src="img/screen-xylophone.png" width="240" height="240" loading="lazy" alt="The main screen in Merkato: a xylophone with five coloured bars and two mallets, and the chord Bm9" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-quilt.png" width="240" height="240" loading="lazy" alt="The quilt: eight by eight blocks of green, orange, cream and purple, about half of them gnomes in pointed hats" style="width:100%;height:auto;border-radius:8px">
<figcaption class="mg-small" style="grid-column:1/-1;padding:0 8px 8px">The xylophone and the gnomes, from the emulator.</figcaption>
</figure>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="packs/#addis">Hear Addis</a></p>
<p class="mg-small">Your saved pieces and your pack stay. The SMK-37 Elite has 1.13 too, without the microphone, on <a href="smk37/">its own page</a>. Addis was made by an outsider to the music, every tune is new, and its scales came at second hand: corrections from Ethiopian musicians and listeners are very welcome.</p>
</section>

<section class="mg-feat band" id="v112" aria-labelledby="v112h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.12</div>
<div><p class="mg-kick">What's new · AISLING 1.12 · December 2026</p><h2 id="v112h">A year on the veranda</h2></div></div>
<p class="mg-stand">AISLING plays <em>Japanese</em> music too: a koto, a shamisen, a bamboo flute and a big festival drum, and a new pack of eight pieces, Engawa.</p>
<ul>
<li><b>The Koto.</b> The long Japanese zither on the Sequence. Tap a key for one string, or hold it and the string bends, rolls and sweeps as a player's hands would.</li>
<li><b>The Shamisen.</b> Three strings and a big plectrum: short, dry, with a slap.</li>
<li><b>The Taiko.</b> A deep don and a dry ka on Sequence 2, and a festival beat, T. Matsuri.</li>
<li><b>The Shakuhachi.</b> A bamboo flute on the Lead: each note slides up into place, breathy, then wavers as you hold it.</li>
<li><b>Two five-note scales.</b> Miyako and Hirajoshi, on the Key page.</li>
<li><b>The Engawa pack.</b> A year in eight pieces: Asagiri, Hanami, Fūrin, Matsuri, Yūdachi, Tsukimi, Kitakaze and Yuki.</li>
<li><b>A crate of records.</b> Flick through the packs, each in its own colours, with a picture for every piece.</li>
</ul>
<p class="mg-go"><a class="btn" href="packs/#engawa">Hear Engawa</a> <a class="btn" href="https://sesh.stephen8n.com/?room=japanese">The pavilion at SESH</a></p>
<p class="mg-small">An engawa is the veranda along the side of a Japanese house. Your saved pieces and your pack stay. The SMK-37 Elite has 1.12 too, on <a href="smk37/">its own page</a>. Engawa was made by an outsider to the music, and every tune is new: corrections from Japanese musicians and listeners are very welcome.</p>
</section>

<section class="mg-feat band" id="v111" aria-labelledby="v111h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.11</div>
<div><p class="mg-kick">What's new · AISLING 1.11 · December 2026</p><h2 id="v111h">Three traditions</h2></div></div>
<p class="mg-stand">AISLING's Irish music, now with <em>Turkish</em> and <em>Punjabi</em>: a darbuka and the makams, a dhol and a tumbi, a bar of nine, and two new packs.</p>
<ul>
<li><b>The Darbuka.</b> The goblet drum of Turkish pop on Sequence 2, made from a real one's sound: a round dum, a ringing tek. It plays Düyek and Sofyan, and a kanun takes the harp's place on the screen.</li>
<li><b>The makams.</b> Hicaz, the harmonic minor, and Rast and Uşşak with their notes tuned between the piano's, as they are played.</li>
<li><b>A bar of nine.</b> Aksak, the limping two-two-two-three, on a new Bar &amp; Just page, with just intonation against the drone.</li>
<li><b>Rolls.</b> Hold a key on the drum and it rolls quietly under the music.</li>
<li><b>The Bosphorus pack.</b> Galata, Taksim, Bebek, Moda, Balat, Pera, Cihangir and Marmara.</li>
<li><b>The Dhol and the Tumbi.</b> The barrel drum of bhangra, playing the swung chaal, with a dhol on the screen; and the bright one-string tumbi, picking its notes three times.</li>
<li><b>The Mela pack.</b> Mela, Akhara, Pind, Saun, Lohri, Mahiya, Chann and Supna.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="packs/">Hear Bosphorus and Mela</a> <a class="btn" href="https://sesh.stephen8n.com/">The tea house and the rooftop at SESH</a></p>
<p class="mg-small">Your saved pieces and your pack stay. The SMK-37 Elite has 1.11 too, on <a href="smk37/">its own page</a>. Checked by Turkish musicians and listeners: thanks to kingstannis, and hrs and their musician friend. Mela was made by an outsider to the music: corrections from Punjabi musicians and listeners are very welcome.</p>
</section>

<section class="mg-feat band" id="v110" aria-labelledby="v110h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.10</div>
<div><p class="mg-kick">What's new · AISLING 1.10 · December 2026</p><h2 id="v110h">The table's mixer</h2></div></div>
<p class="mg-stand">An SMK-37 Elite that leads a session now <em>mixes it</em>: a fader for each musician, and a pint for each on the page.</p>
<ul>
<li><b>Faders for the band.</b> When an Elite leads at SESH, its four faders set how loud the others play, and K1 sets its own level.</li>
<li><b>A pint each.</b> The SESH page shows every volume as a pint of stout under its musician: the fuller the glass, the louder they play. Drag a pint, or move a fader; they stay in step.</li>
<li><b>A slower quilt.</b> On the FM-1 and the Elite, the quilt now comes up after twenty seconds untouched, where it was ten.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="https://sesh.stephen8n.com/">Open SESH</a></p>
<p class="mg-small">Your saved pieces and your pack stay. The faders are the SMK-37 Elite's, on <a href="smk37/">its own page</a>; the FM-1's 1.10 is the slower quilt.</p>
</section>

<section class="mg-feat band" id="v191" aria-labelledby="v191h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.9.1</div>
<div><p class="mg-kick">What's new · AISLING 1.9.1 · December 2026</p><h2 id="v191h">Wind Chimes</h2></div></div>
<p class="mg-stand">A <em>wind chime on the gable</em>, tuned to the piece and struck as the wind gusts. And a third sound pack: eight sparse pieces built around it.</p>
<ul>
<li><b>Chimes, on any piece.</b> A tenth Atmosphere, after Curlew. Its knobs set how long the tubes ring, how bright they are, how hard the wind blows and how quickly the gusts come and go.</li>
<li><b>The Wind Chimes pack.</b> Gable End, Porch Light, Bamboo, Storm Coming, Temple Bell, Harbour Wind, Lullaby and Night Garden. It needs 1.9.1.</li>
<li><b>A Bouzouki in time.</b> At a session, hold a key and it plays TU-tu-tu on every beat with the lead. Press on the beat and that is the first of the three. Its paired strings chorus now, as a real one's do.</li>
<li><b>Harp notes that ring on.</b> A note you hold is no longer cut short by the pattern under it.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="packs/">Hear Wind Chimes</a></p>
<p class="mg-small">Your saved pieces and your pack stay. The FM-1 holds one pack at a time. The SMK-37 Elite has 1.9.1 too, on <a href="smk37/">its own page</a>.</p>
</section>

<section class="mg-feat band" id="sesh" aria-labelledby="seshh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.9</div>
<div><p class="mg-kick">Also new · AISLING 1.9 · December 2026</p><h2 id="seshh">SESH: a session of FM-1s</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">Two or more FM-1s, or an FM-1 and an SMK-37 Elite, <em>play together like musicians at a session</em>. One leads; the others follow its chords and beat, each as its own instrument.</p>
<ul>
<li><b>A pub on the page.</b> Plug them into one computer, open <a href="https://sesh.stephen8n.com/">the SESH page</a> in Chrome or Edge and seat each one as a musician: a harp, a fiddle, a bouzouki, a bodhrán, pipes or a whistle.</li>
<li><b>Solos.</b> Play a follower's keys and the tune is theirs; the lead takes it back two bars after they stop.</li>
<li><b>A bodhrán that plays like a person.</b> Low strokes on and ahead of the beat, light ones between, a tap on the rim, a swish of the hand, a reel's or a jig's. On one FM-1 too: Sequence 2's ALGORITHM, past Patch, Bodh Reel and Bodh Jig.</li>
<li><b>A softer Fiddle.</b> Less bow hiss, a gentle top cut.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="https://sesh.stephen8n.com/">Open SESH</a> <a class="btn" href="https://youtu.be/3WLmoJip0GA">Watch on YouTube</a> <a class="btn" href="manual/#sesh-a-session-of-fm-1s">How it works</a></p>
<p class="mg-small">Tried with two FM-1s and an SMK-37 Elite together, each leading in turn. Every device needs 1.9 or later (the Elite's is on <a href="smk37/">its own page</a>).</p>
</div>
<figure class="shot" style="margin:0"><video src="img/sesh.mp4" poster="img/sesh-poster.jpg" width="1280" height="720" controls playsinline preload="none" style="display:block;width:100%;height:auto;border-radius:8px"></video><figcaption class="mg-small">78 seconds: the band comes in one by one. The music is AISLING's own engine; the voice is generated (Gemini).</figcaption></figure>
</div>
<figure class="shot" style="margin:1rem 0 0"><img src="img/sesh-hardware.webp" width="1280" height="960" loading="lazy" alt="Two FM-1s, one purple and one orange, and an SMK-37 Elite keyboard, all three running AISLING 1.9 with the quilt on their screens" style="width:100%;max-width:960px;height:auto;max-height:none;border-radius:8px;display:block;margin:0 auto"><figcaption class="mg-small">The three it was tried on: two FM-1s and an SMK-37 Elite.</figcaption></figure>
</section>

<section class="mg-feat band" id="v182" aria-labelledby="v182h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.8.2</div>
<div><p class="mg-kick">Also new · AISLING 1.8.2 · December 2026</p><h2 id="v182h">The screen is a harp</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The main screen, <em>drawn again</em> around a harp. Its five strings are the layers' meters, and it plays as the music does.</p>
<ul>
<li><b>Strings for meters.</b> Atmosphere, Sequence, Sequence 2, Drone and Lead, each lit from the soundboard up, its filter a tick across it.</li>
<li><b>The sequences on the harp.</b> The Sequence's steps are beads along the neck; Sequence 2's are studs down the pillar.</li>
<li><b>Notes as it plays.</b> A string that has just sounded trembles and lets go a small note in its colour.</li>
<li><b>Torcs, ogham and a triskele.</b> The knobs are twisted rings, the phrase's bars are ogham strokes, and a green triskele goes before every page's name.</li>
<li><b>Purple, and a more Celtic quilt.</b> Sequence 2 is purple now; the quilt has knots and ringed crosses among its patchwork.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="emu/">Try it in the browser</a></p>
<p class="mg-small">Only the look changed: the sound, the pieces and what is saved are 1.8's. There is no FM-1 1.8.1; that number is the SMK-37 Elite's.</p>
</div>
<figure class="shot" style="margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px;align-content:start">
<img src="img/screen-main.png" width="240" height="240" loading="lazy" alt="The main screen: a harp with five coloured strings, their names beside it, and the chord DM7 among orbiting dots" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-launch.png" width="240" height="240" loading="lazy" alt="The launch screen: the harp over AISLING, by CU_STE, and a small green triskele" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-seqsound.png" width="240" height="240" loading="lazy" alt="A sound page: the harp, the chord in orange, and DARKER -0.6 OCT under it" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-quilt-knots.png" width="240" height="240" loading="lazy" alt="The quilt: eight by eight blocks of green, orange, cream and purple, patchwork with knots and ringed crosses among it" style="width:100%;height:auto;border-radius:8px">
<figcaption class="mg-small" style="grid-column:1/-1">The main screen, the launch screen, a sound page and the quilt, from the emulator.</figcaption>
</figure>
</div>
<figure class="shot" style="margin:1rem 0 0;display:grid;grid-template-columns:1fr 1fr;gap:8px">
<img src="img/fm1-harp-photo.webp" width="1280" height="785" loading="lazy" alt="An FM-1 in a pink case running AISLING 1.8.2: the harp on its screen beside the chord Dadd9, the four knobs' values under it" style="width:100%;height:auto;border-radius:8px">
<img src="img/fm1-quilt-photo.webp" width="1280" height="783" loading="lazy" alt="The same FM-1 at rest, its screen filled by the quilt's blocks" style="width:100%;height:auto;border-radius:8px">
<figcaption class="mg-small" style="grid-column:1/-1">On an FM-1: the harp while it plays, and the quilt when it is left alone. A camera turns the screen's colours bluer than they are.</figcaption>
</figure>
</section>

<section class="mg-feat band" id="v18" aria-labelledby="v18h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.8</div>
<div><p class="mg-kick">Also new · AISLING 1.8 · December 2026</p><h2 id="v18h">New screens, and Still Air</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The FM-1's screen, <em>redrawn</em> in green, white and orange with dark blue. And a second sound pack: eight ambient pieces to sit beside AISLING's own.</p>
<ul>
<li><b>A dial while you turn.</b> A knob's value shows large until a moment after you stop.</li>
<li><b>Keys, chords and steps you can see.</b> The Key and Chords pages on a keyboard; the Sequence pages as step bars, with the repeats outlined where they land.</li>
<li><b>A quilt.</b> Leave the Aisling page alone and it becomes a patchwork quilt, its own for each piece, a block pieced again every few seconds. Touch anything and it's back.</li>
<li><b>Still Air.</b> Choir and wind, a waterphone under the ice, harp in the rain, a harbour at night. Needs 1.6 or later; <a href="packs/make/">make your own pack</a> too.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="packs/">Hear Still Air</a></p>
<p class="mg-small">The sound, AISLING's own eight pieces and what is saved are 1.7's. Played on one FM-1 as it was built.</p>
</div>
<figure class="shot" style="margin:0;display:grid;grid-template-columns:1fr 1fr;gap:8px;align-content:start">
<img src="img/screen-grid.png" width="240" height="240" loading="lazy" alt="The effects grid: four rows of four effects, a colour a row" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-key.png" width="240" height="240" loading="lazy" alt="The Key page: two octaves of a keyboard with the scale's notes lit" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-sequence.png" width="240" height="240" loading="lazy" alt="The Sequence page: each step a bar as high as its note" style="width:100%;height:auto;border-radius:8px">
<img src="img/screen-repeats.png" width="240" height="240" loading="lazy" alt="The Repeats page: step bars with their repeats outlined in green and purple" style="width:100%;height:auto;border-radius:8px">
<figcaption class="mg-small" style="grid-column:1/-1">The effects grid, the Key page, a Sequence and its Repeats, from the emulator.</figcaption>
</figure>
</div>
</section>

<section class="mg-feat band" id="run4" aria-labelledby="run4h">
<div class="mg-head"><div class="mg-num" aria-hidden="true">1.7</div>
<div><p class="mg-kick">Also new · AISLING 1.7 · November 2026</p><h2 id="run4h">The FM-1 plays RUN4</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">Tap OCT− and OCT+ together and the FM-1 becomes <em>a controller for RUN4 – Tape &amp; Texture Machine</em> on an iPad, down one USB cable. AISLING keeps playing underneath. Tap them again to come back.</p>
<ul>
<li><b>RUN4's page on the FM-1's screen.</b> Four values as tiles, a big view as you turn one, its lists and its messages.</li>
<li><b>Knobs and keys.</b> The four knobs turn the page's four values; the keys play RUN4.</li>
<li><b>Nothing new to learn.</b> Hold OCT− and OCT+ for five seconds and it's still an update, as before.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="manual/#run4">How it works</a></p>
<p class="mg-small">Tried with RUN4 1.9 on an iPad and one FM-1: the page, the knobs, the keys and page changes work. RUN4's lists and its lights are untried. Not in the browser emulator or the plugin.</p>
</div>
<figure class="shot" style="margin:0"><video src="img/run4.mp4" poster="img/run4-poster.jpg" width="960" height="1708" controls playsinline preload="none" style="display:block;width:auto;max-width:100%;height:auto;max-height:min(78vh,720px);margin:0 auto"></video><figcaption class="mg-small">13 seconds: the FM-1's knobs turning RUN4's TAPE page on the iPad.</figcaption></figure>
</div>
<div id="run4-howto" style="margin-top:28px">
<p class="mg-kick">Update · 30 November 2026</p>
<p class="mg-small" style="margin:0 0 12px">A 42-second how-to: switching RUN4 mode on, the page, the knobs and keys, and getting back to AISLING.</p>
<figure class="shot" style="margin:0"><video src="img/run4-howto.mp4" poster="img/run4-howto-poster.jpg" width="1280" height="720" controls playsinline preload="none" style="display:block;width:100%;max-width:960px;height:auto;margin:0 auto"></video><figcaption class="mg-small">The voice is generated (Gemini).</figcaption></figure>
</div>
</section>

<section class="mg-feat band" id="desk" aria-labelledby="deskh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Box</div>
<div><p class="mg-kick">New · VOXBOX build 32 · December 2026</p><h2 id="deskh">A desk clock, between tunes</h2></div></div>
<p class="mg-stand">Left plugged into a Mac, the VOXBOX now shows <em>the time, the weather and your own numbers</em>, in six looks that move. Play the FM-1 and it goes back to the landscape.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>The Mac feeds it.</b> The box has no network and no clock, so a small program on the Mac sends lines down the USB cable: the time, the weather, and whatever your own program prints (the next event, two counts, services up and down).</li>
<li><b>Six looks.</b> An SMK-37 Elite, eighties neon, a le Brocquy wind chime, a lo-fi record turning, manga, the sixties. Tap for the next one.</li>
<li><b>Nothing changes without a Mac.</b> A box nobody feeds behaves as build 30.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="voxbox/#desk">The desk page</a> <a class="btn" href="https://github.com/stephencummins/aisling-viz-box/releases/tag/voxbox-32">Build 32 on GitHub</a></p>
<p class="mg-small">Tried on one box. The switch back to the landscape with an FM-1 playing is not yet tried. Build 32 has no HDMI file.</p>
</section>

<section class="mg-feat band" id="profiles" aria-labelledby="profilesh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Box</div>
<div><p class="mg-kick">Also new · VOXBOX build 30 · December 2026</p><h2 id="profilesh">Any firmware, from one text file</h2></div></div>
<p class="mg-stand">The VOXBOX can now play <em>any FM-1 firmware</em>, not only AISLING. Everything it needs to know about a firmware is in a short text file on its card, a profile, and anyone can write one.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>The file does the work.</b> Nothing about any firmware is built into the box. A profile is a list of MIDI messages: which channel the firmware listens on, and which CC or program change each control on the box should send.</li>
<li><b>How it maps.</b> Drag one of four faders and it sends that fader's CC, 0 to 127. Drag across the landscape and it sends two CCs at once, one across, one up. A switch sends a CC on or off; a cell on the strip of eight sends a program change. Back the other way, a note on a channel paints the layer the profile gives it, and a CC from the firmware moves its fader when the line says <code>follow</code>.</li>
<li><b>Thirteen examples.</b> h1, SLOOP, JIANT FM, Baud Girl, FMini-1, ChoralRoot, CoralFlower, Felucca, X0X, Dinghy, the B3 Organ, fm1-dock and Zodiac, each written from its own MIDI chart. h1 and SLOOP have been played from the box; the rest are untried. They're a starting point, not a list of what's allowed: if a firmware has a MIDI chart, it can have a profile.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="voxbox/profiles/">How profiles work</a> <a class="btn" href="voxbox/profiles/#write">Write your own</a></p>
<p class="mg-small">Profiles need VOXBOX build 30 or later, on its <a href="voxbox/profiles/#get">profiles page</a> and on <a href="https://github.com/stephencummins/aisling-viz-box/releases/tag/voxbox-32">GitHub</a>. You need a text editor, not a compiler.</p>
</section>

<section class="mg-feat band" id="rec" aria-labelledby="rech">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Rec</div>
<div><p class="mg-kick">New · November 2026 · works with AISLING as it is</p><h2 id="rech">Record what you play, as notes</h2></div></div>
<p class="mg-stand">AISLING sends every note it plays out of the FM-1's USB socket, <em>each layer on its own channel</em>. Catch them as MIDI, two ways, and edit the piece or play it on another instrument.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>Into Ableton Live.</b> The FM-1 plugged into the computer: a MIDI track for each layer, Monitor Off, record. The sound goes on an audio track beside them, in time with the set.</li>
<li><b>With no computer, on the VOXBOX.</b> Tap REC on the touch screen and the piece goes onto its card as a MIDI file: a track a layer, in the FM-1's tempo, starting at the first note. Take it off later and drag it into any DAW. New in VOXBOX build 28.</li>
<li><b>Nothing to install on the FM-1.</b> Both use the MIDI that AISLING already sends. MIDI out is on unless you turned it off, in GLO's Setup page.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="record/#notes">Record into Ableton</a> <a class="btn" href="voxbox/#rec">Record on the VOXBOX</a></p>
<p class="mg-small">The VOXBOX records the notes, not the sound; Ableton can take both. Tried with Ableton Live 12 and AISLING 1.6.1; the VOXBOX on one box with one FM-1.</p>
</section>

<section class="mg-feat band" id="new" aria-labelledby="newh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">New</div>
<div><p class="mg-kick">Also new · AISLING 1.6 · November 2026</p><h2 id="newh">Sounds of your own</h2></div></div>
<p class="mg-stand">A piece in a sound pack can now bring <em>a sound the FM-1 never had</em>: a Patch, for the drone, the harps or the flute. Shape one by ear with AISLING as a plugin in your DAW, and hear it on the FM-1 as you go.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>Patch voices.</b> Sixteen numbers make a sound: two oscillators, FM, a sub, noise, the filter, the attack.</li>
<li><b>AISLING as a plugin.</b> The FM-1's own engine as a VST3, an Audio Unit and an app. Built from <a href="https://github.com/stephencummins/fm1-aisling/tree/main/plugin">source</a> for now; there is no download yet.</li>
<li><b>A piece at a time.</b> The <a href="packs/">Packs page</a> adds or removes a pack's pieces one by one.</li>
<li><b>A light screen.</b> AISLING's own eight show on white on a new FM-1. An FM-1 with saved pieces keeps the screen it had.</li>
<li><b>A richer screen (1.6.1).</b> The screen starts with M-VAVE's own full settings: stronger black, richer colours, where some FM-1s were pale.</li>
<li><b>The update shows on the FM-1.</b> While a later update is written, the screen says UPDATING, with how far it has got.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="install/">Install __VERSION__</a> <a class="btn" href="packs/">Hear Saints &amp; Sinners</a></p>
<p class="mg-small">Installing needs Chrome or Edge and a USB cable. Your saved pieces and your pack stay. With no pack, or a pack without patches, 1.6 sounds as 1.5 did.</p>
</section>

<section class="mg-feat band" id="loader" aria-labelledby="loaderh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Box</div>
<div><p class="mg-kick">Also new · VOXBOX · November 2026</p><h2 id="loaderh">Firmware from a card</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The VOXBOX, the touch screen kit beside the FM-1, now <em>puts firmware on it from a microSD card</em>. Touch a package, INSTALL, SURE?. No computer.</p>
<ul>
<li><b>A shelf of firmware.</b> Copy <code>.fwsc</code> packages into a folder on the card, up to 20. Change to another and back the same way.</li>
<li><b>Tried with five.</b> AISLING 1.5, AISLING FX-1 1.1, Choralroot 0.41, Handy-1 0.3.0 and FMini-1 2.6.0. Others are untried.</li>
<li><b>A landscape that answers.</b> A touch drops paint, a drag leaves a swirl.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="voxbox/#card">How it works</a> <a class="btn" href="voxbox/#get">Get one</a></p>
<p class="mg-small">The FM-1 needs firmware with Felucca's updater on it already, as AISLING has; a stock FM-1 gets its first AISLING from a computer. Tried on one box with two FM-1s.</p>
</div>
<a class="shot" href="voxbox/#card" tabindex="-1"><img src="img/voxbox-loader.webp" width="1000" height="1000" loading="lazy" alt="The VOXBOX in a tray of Lego bricks, showing a list of five firmware packages and the buttons INSTALL, MORE and BACK"></a>
</div>
</section>

<section class="mg-feat band" id="vibe" aria-labelledby="vibeh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Vibe</div>
<div><p class="mg-kick">Also new · AISLING for VIBE FM 1.7 · November 2026</p><h2 id="vibeh">Sound packs, Patch, and play it from your DAW</h2></div></div>
<p class="mg-stand">AISLING also runs with no FM-1, as a firmware for The Firmware Hub's VIBE FM: in its plugin and in its Playground. 1.7 moves it onto the FM-1's engine and brings <em>sound packs and the Patch voice</em> with it.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>Sixteen pieces.</b> AISLING's eight, then a sound pack's eight. Saints &amp; Sinners is built in.</li>
<li><b>A pack of your own.</b> K6 opens the Packs list: the VIBE's card and USB sticks, the plugin's folder, or a folder given to the browser. Any pack on the <a href="packs/">Packs page</a> downloads as an <code>.aispack</code> file it takes.</li>
<li><b>Patch.</b> The Drone, both Sequences and the Lead each have a voice of sixteen numbers, on four pages of their own.</li>
<li><b>By MIDI channel</b> (since 1.3). Channels 1 and 2 play the flute, 3 and 4 pluck the two harps, and program changes 0 to 15 choose the piece. In Strudel: <a href="strudel/">strdltn Live[code]</a>.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="https://github.com/stephencummins/vibe-aisling/releases/latest">Get 1.7</a> <a class="btn" href="https://github.com/stephencummins/vibe-aisling/blob/main/vibe/README.md#sound-packs-and-patch-17">How it works</a></p>
<p class="mg-small">Tried in the VIBE FM VST and in the browser Playground, not yet on a VIBE. AISLING's own eight pieces sound as they did in 1.3.</p>
</section>

<section class="mg-feat band" id="lofm" aria-labelledby="lofmh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">LoFM</div>
<div><p class="mg-kick">Also new · Lo-FM 0.5.0 · December 2026</p><h2 id="lofmh">Three traditions, four new instruments</h2></div></div>
<p class="mg-stand">Lo-FM is another firmware for the FM-1, separate from AISLING and Zodiac: <em>a lofi record player</em>. A small band plays a tune onto a worn record, with soft drums and a bass behind, and the knobs wobble it, add dust and cut it up. The FM-1 holds a crate of thirty-two records, and you choose what goes in it. In 0.5.0 a darbuka, a dhol, a tumbi and a harmonium join the band.</p>
<ul class="mg-small" style="margin:0 0 14px; padding-left:1.2rem">
<li><b>TURF SMOKE.</b> Six Irish records: slow airs, a jig and a reel taken slowly.</li>
<li><b>TULIP GLASS.</b> Six Turkish records, most of them on the darbuka.</li>
<li><b>MUSTARD FIELD.</b> Six records after Punjabi music, most of them on the dhol, some with the tumbi or the harmonium.</li>
<li><b>Covers that move.</b> Windows flicker, stars twinkle, and rain, snow, bubbles or smoke drift over many of the pictures, more of them as you turn DUST up.</li>
<li><b>The record store.</b> Sixty-five records on eight shelves, among them SNOW GNOMES for the winter, KEY OF KEYS for the piano and ELECTROJAZZ for late at night. Listen, pick, and put them on the FM-1 over USB.</li>
<li><b>The record maker.</b> Write a record of your own as a few lines of text, or start one from the beat of a Yamaha style file.</li>
</ul>
<p class="mg-go"><a class="btn go big" href="https://lofm.stephen8n.com/">See Lo-FM</a> <a class="btn" href="https://lofm.stephen8n.com/store/">The record store</a> <a class="btn" href="https://lofm.stephen8n.com/emu/">Play it in the browser</a></p>
<p class="mg-small">An FM-1 holds one firmware at a time. Lo-FM's install page puts it on, and this site's puts AISLING back; either can put M-VAVE's own back.</p>
</section>

<section class="mg-feat band" id="zodiac" aria-labelledby="zodiach">
<div class="mg-head"><div class="mg-num" aria-hidden="true">Zodiac</div>
<div><p class="mg-kick">Also new · Zodiac 1.0 · November 2026</p><h2 id="zodiach">Switch it on and it plays</h2></div></div>
<p class="mg-stand">Zodiac is a second firmware for the FM-1, separate from AISLING. Each sign of the zodiac is <em>a picture and a piece of music that composes itself</em>, so it never repeats. A good first firmware, as there is nothing to learn before it sounds, and one to leave running: left alone it goes round all twelve signs in six hours. Hold the lower buttons for effects.</p>
<p class="mg-go"><a class="btn go big" href="https://zodiac.stephen8n.com/">See Zodiac</a> <a class="btn" href="https://zodiac.stephen8n.com/emu/">Play it in the browser</a></p>
<p class="mg-small">An FM-1 holds one firmware at a time. Zodiac's install page puts it on, and this site's puts AISLING back; either can put M-VAVE's own back.</p>
</section>

<section class="mg-feat band" id="app" aria-labelledby="apph">
<div class="mg-head"><div class="mg-num" aria-hidden="true">App</div>
<div><p class="mg-kick">Also new · November 2026</p><h2 id="apph">Aisling, as an app on your phone</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The whole instrument, full screen, <em>from your home screen</em>. It plays with no connection, and it can wear any of the store's skins.</p>
<p class="mg-go"><a class="btn go big" href="emu/?app">Open the app</a></p>
<p class="mg-small"><b>Tested on an iPhone, in Safari and Chrome.</b> It may well work on an iPad or an Android phone; nobody has tried it there yet.</p>
</div>
<a class="shot" href="emu/?app" tabindex="-1"><img src="img/app-phone.webp" width="1688" height="780" loading="lazy" alt="AISLING filling a phone's screen, turned on its side: the FM-1 drawn with a map skin on it, its screen playing"></a>
</div>
<h3 class="how">An icon on your home screen</h3>
<ol class="mg-steps">
<li><b>Open the app in Safari</b> on your iPhone, with the button above.</li>
<li><b>Tap Share,</b> the square with an arrow pointing up. On a newer iPhone it may be under the three dots.</li>
<li><b>Choose Add to Home Screen,</b> then Add. You may need to scroll down the list to find it.</li>
<li><b>Open AISLING from its icon.</b> It fills the screen. Tap the FM-1 once to start the sound.</li>
</ol>
<p class="mg-small">It sounds even with the phone's silent switch on. For a skin, tap the menu button in the corner and choose one under Decal. Once it has been opened from its icon, it works with no connection.</p>
</section>

<h2 class="ask band"><small>three firmwares and a screen</small>Which have you got?</h2>
<div class="parts">
__PARTS__
</div>

<section class="mg-feat band" aria-labelledby="tryh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">04</div>
<div><p class="mg-kick">None of them?</p><h2 id="tryh">Try it in your browser</h2></div></div>
<div class="mg-split">
<div>
<p class="mg-stand">The same code the FM-1 runs, <em>with sound</em>. No FM-1 needed.</p>
<p class="mg-go" style="margin:0"><a class="btn go big" href="emu/">Open the emulator</a></p>
</div>
<div class="mg-shots">
  <img src="img/screen-launch.png" width="240" height="240" loading="lazy" alt="The launch screen: a green triskele, AISLING, by CU_STE, www.stephen8n.com">
  <img src="img/screen-main.png" width="240" height="240" loading="lazy" alt="The main screen: a harp whose five strings are the layers' meters, and the chord's name among orbiting dots">
  <img src="img/screen-perform.png" width="240" height="240" loading="lazy" alt="PERFORM at rest: a map of the 27 effects, a green triskele, and Filter, Wet, Energy and Chorus on the knobs">
</div>
</div>
</section>

<div class="pane tip">
<p>Love my firmware? Support its development by <a href="https://ko-fi.com/stejcu">tipping me on Ko-fi</a>. :)</p>
</div>
<div class="pane">
<p class="small">AISLING is by CÚ_STE (<a href="https://www.stephen8n.com">www.stephen8n.com</a>), a fork of
<a href="https://github.com/FartyPants/fm1-nachtfahrt">NACHTFAHRT</a> by FartyPants, by way of
<a href="https://github.com/sbegueria/fm1-dub">DUB-1</a> and <a href="https://github.com/charlesvestal/fm1-amb">AMB-1</a>;
GPL-3.0. Each part's page has the rest. M-VAVE, FM-1 and SMK-37 are trademarks of their owners; AISLING is not
affiliated with M-VAVE.
<a href="https://stats.stephen8n.com/" rel="nofollow" style="color:inherit;opacity:.45;text-decoration:none">stats</a></p>
</div>
</div>
</main>
<script>
__HERO_JS__</script>
</body>
</html>
"""

CUP = """<a class="cup" href="https://ko-fi.com/stejcu" title="Love my firmware? Tip me on Ko-fi">
<svg viewBox="0 0 16 16" shape-rendering="crispEdges" aria-hidden="true">
<g class="steam" fill="#5b4a3a"><rect x="5" y="2" width="1" height="2"/><rect x="7" y="1" width="1" height="2"/><rect x="9" y="2" width="1" height="2"/></g>
<rect class="lump" x="7" y="4" width="2" height="2" fill="#fff" stroke="#2b2219" stroke-width=".4"/>
<g class="plop" fill="#8c3510"><rect x="5" y="5" width="1" height="1"/><rect x="10" y="5" width="1" height="1"/></g>
<g class="mug">
<rect x="2" y="14" width="11" height="1" fill="#2b2219"/><rect x="3" y="13" width="9" height="1" fill="#d9ccb1"/>
<rect x="3" y="6" width="9" height="7" fill="#2b2219"/><rect x="4" y="7" width="7" height="5" fill="#fff8ea"/>
<rect x="4" y="7" width="7" height="1" fill="#8c3510"/><rect x="4" y="10" width="7" height="1" fill="#146c41"/>
<rect x="12" y="7" width="2" height="1" fill="#2b2219"/><rect x="14" y="8" width="1" height="2" fill="#2b2219"/><rect x="12" y="10" width="2" height="1" fill="#2b2219"/>
</g></svg>tip me</a>"""

# a part on the root: its key, the state it's in (and whether that's out), what it does, its links (label, where, go?)
PART_CARDS = (
    ("fm1", "v__VERSION__ · released", True,
     "The instrument: eight pieces that play themselves for hours, the flute on the white keys, the effects on the black "
     "ones. Install it from Chrome or Edge, or try it here without an FM-1.",
     (("install", "install/", True), ("try it", "emu/", False), ("manual", "manual/", False), ("controls", "fm1/controls/", False))),
    ("fx1", "v__FX1__ · released", True,
     "Eight effects pedals in one FM-1: a guitar, a microphone on a USB sound card, or a computer's sound, through one pedal or a "
     "chain of up to four, out of the FM-1's socket.",
     (("install", "fx1/install/", True), ("download", FX1_REPO + "/releases/tag/v__FX1__", False),
      ("manual", "fx1/manual/", False), ("controls", "fx1/controls/", False))),
    ("smk37", "v__SMK37__ · released · Elite only", True,
     "The same AISLING on M-VAVE's 37-key keyboard: the FM-1's 27 keys in the middle, its pads playing the effects, its "
     "faders the mix.",
     (("download", SMK37_REPO + "/releases/tag/v__SMK37__", True), ("controls", "smk37/controls/", False),
      ("manual", "smk37/manual/", False))),
    ("voxbox", "build 32 · a kit you put together", True,
     "A touch screen beside the FM-1: the landscape it paints, its own screen bigger, its knobs and effects under your "
     "finger, firmware put on from a card, what it plays recorded to the card, and a desk clock between tunes.",
     (("see it", "voxbox/", True), ("get one", "voxbox/#get", False), ("lego tray", "voxbox/tray/", False))),
)

# the controls pages: an FM-1 drawn, in its colours, then a table of the controls
CONTROLS = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<style>
/* The controls page's own (as the SMK-37 Elite's): the drawing, which scrolls sideways rather than shrink past reading,
   its colours, and the table. The rest is the site's (web/brand/site.css) */
.wrap { overflow-x: auto; }
svg.fmp { display: block; width: 100%; min-width: 900px; height: auto; }
/* the headline over the drawing */
.ct-head { display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: end; gap: 6px 26px; }
.ct-head h1 { margin: 0; font: 700 clamp(40px, 7.4vw, 84px)/.86 var(--brand-display); letter-spacing: .01em; text-transform: uppercase; color: var(--brand-ink); }
.ct-head h1 span { color: var(--brand-rust); }
.pane.ct-head p { margin: 0 0 3px; max-width: 36ch; font: 600 clamp(16px, 1.8vw, 20px)/1.3 var(--brand-display); letter-spacing: .01em; }
@media (max-width: 47.99rem) { .ct-head { grid-template-columns: minmax(0, 1fr); } }
.skins { margin: 0 0 10px; }
.skins button { font: inherit; margin-left: 6px; padding: 2px 10px; border: 1px solid var(--brand-rule); border-radius: 0;
                background: transparent; color: inherit; cursor: pointer; }
.skins button[aria-pressed="true"] { border-color: var(--brand-green); box-shadow: inset 0 0 0 1px var(--brand-green); }
.notice { border-left: 4px solid var(--brand-rust); background: var(--brand-strip); }
.notice strong { font: 600 16px/1.3 var(--brand-display); letter-spacing: .02em; color: var(--brand-rust); }
.pane p { margin: 0 0 10px; }
.pane p:last-child { margin-bottom: 0; }
p.small { color: var(--brand-muted); font-size: 12.5px; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; vertical-align: top; padding: 6px 12px 6px 0; border-top: 1px solid var(--brand-rule); }
thead th { font-weight: 400; font-size: 12.5px; color: var(--brand-muted); border-top: 0; }
td:first-child { font: 600 15px/1.4 var(--brand-display); letter-spacing: .02em; white-space: nowrap; }
td b, td i { font-weight: 400; font-style: normal; color: var(--brand-green); }
thead:has(th:empty) { display: none; }
@media (max-width: 47.99rem) {
  table, tbody, tr, td { display: block; }
  thead { display: none; }
  tr { padding: 6px 0; border-top: 1px solid var(--brand-rule); }
  td { padding: 0; border-top: 0; }
  td:first-child { white-space: normal; }
}
</style>
<!--AISLING-HEAD-->
</head>
<body>
<!--AISLING-BAR-->
<main class="bench">
<div class="strip">
<p class="lab"><b>controls</b> · __STRIP__</p>
<a class="btn" href="__BUTTON_HREF__">__BUTTON__</a>
</div>
<div class="pane ct-head">
<h1>The <span>controls</span></h1>
<p>Every knob, button and key, drawn. The table under the drawing says the same in words.</p>
</div>
__NOTICE__<div class="pane wrap">
<p class="skins" id="skins" hidden>Your FM-1's colours: __SKINS__</p>
__PANEL__
<p class="small"><a href="__SVG__">The drawing alone</a>, at full size.</p>
<script>
(function () {
  var svg = document.querySelector("svg.fmp"), bar = document.getElementById("skins"), key = "aisling-fm1-skin";
  function set(k) {
    svg.setAttribute("data-skin", k);
    bar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", b.value === k ? "true" : "false"); });
  }
  var k = "orange";
  try { k = localStorage.getItem(key) || k; } catch (e) {}
  bar.hidden = false;
  set(bar.querySelector('button[value="' + k + '"]') ? k : "orange");
  bar.addEventListener("click", function (e) {
    if (e.target.tagName !== "BUTTON") return;
    set(e.target.value);
    try { localStorage.setItem(key, e.target.value); } catch (x) {}
  });
})();
</script>
</div>
<section class="pane wrap" aria-labelledby="shorth">
<h2 class="bh" id="shorth">__TABLE_HEAD__</h2>
__TABLE__
</section>
<div class="pane">
<p>__AFTER__</p>
</div>
</main>
</body>
</html>
"""

FM1_CONTROLS = dict(
    title="AISLING on the FM-1 · the controls",
    desc="The M-VAVE FM-1 running AISLING, drawn: every knob, button and key labelled with what it does, in the FM-1's colours, then all of it in short.",
    strip="AISLING on the M-VAVE FM-1", button=("../../cheat/", "cheat sheet"), notice="",
    svg="fm1-controls.svg", table_head="In short", table=("README.md", "In short"),
    after='The <a href="../../manual/">manual</a> has the rest; the <a href="../../cheat/">cheat sheet</a> draws the steps '
          'as flows, then this table with each control as it looks, to print on one sheet.')
FX1_CONTROLS = dict(
    title="AISLING FX-1 · the controls",
    desc="An M-VAVE FM-1 running AISLING FX-1, eight effects pedals in one, drawn: what each knob, button and key does.",
    strip="AISLING FX-1, an FM-1 as a USB effects box", button=("../manual/", "manual"),
    notice='<div class="pane notice" role="note">\n<p><strong>2.0.</strong> What is drawn here is what the firmware '
           'does; the <a href="../manual/">manual</a> says which of it has been tried on '
           'the FM-1 itself.</p>\n</div>\n',
    svg="fx1-controls.svg", table_head="The controls", table=("docs/FX1.md", "The controls"), manual="../manual/",
    after='The <a href="../manual/">manual</a> has the rest: setting it up with a computer, the screen, and going back to '
          'AISLING.')

FX1_LANDING = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AISLING FX-1 · an FM-1 as a USB effects box</title>
<meta name="description" content="AISLING FX-1 makes an M-VAVE FM-1 a box of effects: eight effects pedals for a guitar, a microphone or a computer's sound, one at a time or up to four in a chain. __FX1V__, released.">
<meta property="og:title" content="AISLING FX-1 · an FM-1 as a USB effects box">
<meta property="og:description" content="Eight effects pedals in one M-VAVE FM-1, over USB. __FX1V__, released.">
<meta property="og:url" content="__SITE__fx1/">
<style>
/* FX-1's page's own. The rest is the site's (web/brand/site.css): its magazine parts, mg-* */
.pane p, .mg-in p { margin: 0 0 10px; }
.pane p:last-child, .mg-in p:last-child { margin-bottom: 0; }
.mg-in p b, .mg-steps li code { font-weight: 400; }
.mg-in strong { font: 600 16px/1.3 var(--brand-display); letter-spacing: .02em; color: var(--brand-rust); }
.mg-steps li code { overflow-wrap: anywhere; }
ul.plain { list-style: square; padding-left: 1.2rem; margin: 0 0 10px; }
ul.plain li { margin: 0 0 6px; }
ul.plain li::marker { color: var(--brand-green); }
p.small { color: var(--brand-muted); font-size: 12.5px; }
/* the diagrams (tools/pedal_pics.py) */__PICS_CSS____CAR_CSS__
.shots6 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; margin: 0 0 18px; }
.shots6 figure { margin: 0; } .shots6 img { display: block; box-sizing: border-box; width: 100%; height: auto; image-rendering: pixelated; border: 1px solid var(--brand-rule); }
.shots6 figcaption { margin: 7px 0 0; font-size: 12.5px; line-height: 1.4; } .shots6 b { display: block; font: 600 19px/1.2 var(--brand-display); }
@media (max-width: 47.99rem) { .shots6 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; } }
</style>
<!--AISLING-HEAD-->
</head>
<body>
<!--AISLING-BAR-->
<main class="bench">
<div class="strip">
<p class="lab"><b>aisling fx-1</b> · an M-VAVE FM-1 as a USB effects box</p>
<p class="lab">v__FX1V__ · __BY__</p>
</div>

<div class="mg-cover car-on">
<div class="mg-words">
<div>
<h1>Aisling <span>FX-1</span></h1>
<p class="mg-gloss">AISLING with its voices taken out and your own sound let in.</p>
</div>
<p class="mg-deck">Eight effects pedals in one FM-1. Play a guitar, a microphone or anything your computer plays through one, or through up to four in a chain.</p>
</div>
__CAROUSEL__
</div>

<nav class="mg-jump" aria-label="On this page">
<a href="#guitar"><i>01</i>Guitar</a><a href="#mic"><i>02</i>Microphone</a><a href="#controls"><i>03</i>Controls</a><a href="#install"><i>04</i>Install</a><a href="#manual"><i>05</i>The screen</a><a href="pedals/"><i>next</i>The pedals</a>
</nav>

<section class="mg-feat" id="guitar" aria-labelledby="guitarh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">01</div>
<div><p class="mg-kick">What it is for</p><h2 id="guitarh">A guitar through the FM-1</h2></div></div>
<p class="mg-stand">Guitar into the computer, computer into the FM-1. Play through <em>one pedal, or a chain of up to four</em>.</p>
<p class="mg-small">Don't plug the guitar into the FM-1 itself: its socket is an output only.</p>
__CHAIN_GTR__
<h3 class="sub">Set up your music software</h3>
<ol class="mg-steps dos">
  <li>__WIN_SOUND__Sound in from the guitar, out to the FM-1.</li>
  <li>__WIN_TRACK__An audio track that lets you hear the guitar.</li>
  <li><div class="duo"><span class="cap keys">1&ndash;8</span></div>White keys 1 to 8 are a pedal each. The four knobs are its own.</li>
  <li><div class="duo"><span class="key"></span>+<span class="key"></span></div>Hold one pedal's key and tap another's: both play, in a chain.</li>
</ol>
<details class="fine"><summary>What has been tried, and the delay</summary><ul>
  <li>Tried by its author with FX-1 1.2: a guitar through an iRig 2, and through the first iRig, into a MacBook's headphone socket, with Ableton Live 12 on macOS 27. A bass goes the same way and has not been tried.</li>
  <li>The sound goes through the computer, so there is a short delay between the string and the speaker. It has not been measured. Use the smallest buffer that plays cleanly: 64 samples here.</li>
</ul></details>
</section>

<section class="mg-feat" id="mic" aria-labelledby="mich">
<div class="mg-head"><div class="mg-num" aria-hidden="true">02</div>
<div><p class="mg-kick">No computer</p><h2 id="mich">A microphone, and no computer</h2></div></div>
<p class="mg-stand">Microphone into a USB sound card, and <em>the card into the FM-1</em>. The pedals are the same ones.</p>
__CHAIN_MIC__
<h3 class="sub">Tell the FM-1 to listen to the card</h3>
<ol class="press">
  <li><span class="cap">GLO</span>press</li>
  <li><span class="cap k">1</span><span>turn <b>Input</b> to <b>Card</b></span></li>
  <li><span class="cap keys">PLAYING</span>the screen says so: you're on</li>
</ol>
<details class="fine"><summary>Howling, power and going back to a computer</summary><ul>
  <li>Use headphones, or keep the speaker away from the microphone, so it doesn't howl.</li>
  <li>The FM-1 gives the card no power, so the splitter and its charger, or a powered hub, are needed.</li>
  <li>Hold GLO for half a second to save, and it starts on Card next time.</li>
  <li>To use a computer again, or to update the FM-1, set Input back to Mac/PC. If it starts with no card connected, it does that itself after 20 seconds.</li>
  <li>The card must be USB audio class 1, 16-bit, at 44.1 or 48&nbsp;kHz: most small ones are.</li>
  <li>Tried by its author with a microphone and one sound card. Others are untried, and the delay has not been measured.</li>
</ul></details>
</section>

<section class="mg-feat" id="controls" aria-labelledby="controlsh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">03</div>
<div><p class="mg-kick">The controls</p><h2 id="controlsh">Every knob, button and key</h2></div></div>
<a class="mg-draw" href="controls/" title="The controls page">__PANEL__</a>
<p class="mg-stand" style="margin-top:18px">The knobs belong to <em>the pedal on the screen</em>. The white keys choose pedals, chains and presets.</p>
<p class="mg-go" style="margin:0"><a class="btn go big" href="controls/">See the controls</a></p>
</section>

<section class="mg-feat" id="install" aria-labelledby="installh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">04</div>
<div><p class="mg-kick">Install</p><h2 id="installh">Put it on your FM-1</h2></div></div>
<ol class="mg-steps dos">
  <li>__I_GET__Open the <a href="install/">install page</a> in Chrome or Edge.</li>
  <li>__I_CABLE__Join them with a USB data cable, not a charge-only one.</li>
  <li>__WIN_OUT__Choose it as the computer's sound output, and play something.</li>
  <li><img src="../img/fx1-pedal.png" width="240" height="240" alt="A pedal on the screen, with the bar marked IN lit">The bar marked IN moves. Listen at the FM-1's socket.</li>
</ol>
<p class="mg-go"><a class="btn go big" href="install/">Install v__FX1V__</a></p>
<details class="fine"><summary>By hand, recording, and going back</summary><ul>
  <li>By hand: <a href="__FX1_REPO__/releases/tag/v__FX1V__">download __FX1V__</a> (<code>aislingfx-__FX1V__.fwsc</code>) and install it with <code>tools/fm1_install.py</code>.</li>
  <li>It goes on over AISLING, another firmware or the stock one.</li>
  <li>To record what comes out, choose the FM-1 as the computer's input as well.</li>
  <li>Going back: <a href="../install/">install AISLING</a>, or the stock firmware.</li>
</ul></details>
</section>

<section class="mg-feat" id="manual" aria-labelledby="manualh">
<div class="mg-head"><div class="mg-num" aria-hidden="true">05</div>
<div><p class="mg-kick">The screen</p><h2 id="manualh">What it is telling you</h2></div></div>
__SHOTS__
<p class="mg-go" style="margin:0"><a class="btn go big" href="manual/">Read the manual</a></p>
</section>

<section class="mg-fold" aria-label="More about AISLING FX-1">
<details><summary>__FX1V__, released <small>what's new, and what went</small></summary><div class="mg-in">
<p><strong>__FX1V__, released.</strong> New: <a href="pedals/">eight pedals</a>, each with its own screen; chains of up to four;
six presets on white keys 9 to 14; and a page to <a href="pedals/shelf/">add and remove</a> pedals and presets from Chrome or Edge.
The FM-1 can start on a sound card.</p>
<p><strong>What went.</strong> The pedals replace AISLING's filter, echo, reverb and the effects on the keys. If you use those,
stay on <a href="__FX1_REPO__/releases/tag/v1.2">1.2</a>.</p>
<p><strong>Going back.</strong> <a href="../install/">Install AISLING</a>, or the stock firmware. Back up first if you may go back.</p>
</div></details>
<details><summary>Tried, and not yet <small>what works, what's untested</small></summary><div class="mg-in">
<ul class="plain">
  <li>On one FM-1 (the second memory chip, <code>0xB36014</code>): the pedals played with a harp and a clip-on microphone, and with
      an electric guitar.</li>
  <li>The release package is on that FM-1: it starts, kept its saved settings, and showed no dropouts in a short check.</li>
  <li>In the simulator: the full test suite passes.</li>
  <li>Not yet: how hard a chain of four works the FM-1, the add and remove page with a real FM-1, a stick-on pickup, other sound
      cards, how late the sound comes out (the latency), a long session, and putting FX-1 on from the install page.</li>
  <li>To know: FX-1 doesn't save by itself. Hold GLO for half a second.</li>
</ul>
<p class="small">The <a href="manual/">manual</a> keeps this list as it changes.</p>
</div></details>
</section>

<div class="pane">
<p class="small">AISLING FX-1 is AISLING's own code with a second USB sound stream, the one coming in, and the voices
left out; everything else is AISLING's, a fork of <a href="https://github.com/FartyPants/fm1-nachtfahrt">NACHTFAHRT</a>
by FartyPants by way of <a href="https://github.com/sbegueria/fm1-dub">DUB-1</a> and
<a href="https://github.com/charlesvestal/fm1-amb">AMB-1</a>, on Felucca by Leo Kuroshita (Hügelton Instruments).
GPL-3.0. M-VAVE and FM-1 are trademarks of their owners; AISLING is not affiliated with M-VAVE.</p>
</div>
</main>
</body>
</html>
"""

def md_rows(section, path="README.md"):
    """The first table under a markdown file's "## SECTION" (or "## N. SECTION"): its rows, each a list of its cells as
    written (markdown); the first is the head, the second the rule."""
    lines = (SRC / path).read_text(encoding="utf-8").splitlines()
    heads = [i for i, line in enumerate(lines) if re.fullmatch(r"## (\d+\. )?" + re.escape(section), line)]
    if len(heads) != 1:
        raise SystemExit(f"{path}: {len(heads)} headings ## {section}")
    i = heads[0]
    rows = []
    for line in lines[i + 1:]:
        if line.startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif rows:
            break
    if len(rows) < 3:
        raise SystemExit(f"{path}: no table under ## {section}")
    return rows


def md_table(section, path="README.md", manual=None):
    """The first table under a markdown file's "## SECTION", as HTML (the cells' **bold**, *italics* and `code` kept, and
    their links: one to a section of the same file, [x](#N-slug), goes to MANUAL#sN, where that file is the manual)."""
    rows = md_rows(section, path)

    def link(m):
        text, to = m.groups()
        if to.startswith("#"):
            if manual is None:
                raise SystemExit(f"{path}: {section}: a link to {to} with no manual for it to go to")
            to = manual + "#s" + to[1:].split("-")[0]
        return f'<a href="{html.escape(to)}">{text}</a>'

    def cell(c):
        c = html.escape(c, quote=False)
        c = re.sub(r"`([^`]+)`", r"<code>\1</code>", c)
        c = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, c)
        return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", c))
    head = "".join(f"<th scope=\"col\">{cell(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{cell(c)}</td>" for c in r) + "</tr>\n" for r in rows[2:])
    return f"<table>\n<thead><tr>{head}</tr></thead>\n<tbody>\n{body}</tbody>\n</table>"


# The FM-1's controls as its panel draws them (docs/img/fm1-panel.svg), for the cheat sheet to draw each one as it looks
BUTTONS = ("HOME", "SAVE", "ARP", "SEQ", "PLAY", "REC", "FX", "SEL", "ENV", "LFO", "EDIT", "GLO", "OCT−", "OCT+")
KNOBS = ("MASTER", "SELECT", "PRESETS", "ALGORITHM")
BUTTON_NAME = re.compile(r"(?<![\w−+])(" + "|".join(re.escape(b) for b in BUTTONS) + r")(?![\w−+])")


def split_top(text, sep):
    """TEXT cut at each SEP outside brackets."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(text):
        if text[i] in "()":
            depth += 1 if text[i] == "(" else -1
        elif depth == 0 and text.startswith(sep, i):
            parts.append(text[start:i])
            start = i = i + len(sep)
            continue
        i += 1
    return parts + [text[start:]]


def drawn(text):
    """TEXT as HTML, the buttons it names drawn as buttons, and "white 1–5" or "black 6" as the keys."""
    t = html.escape(text, quote=False)
    t = re.sub(r"\b(white|black) (\d+(?:–\d+)?)\b", r'<span class="fm-key \1"><span class="vh">\1 </span>\2</span>', t)
    return BUTTON_NAME.sub(r'<kbd class="fm-btn">\1</kbd>', t)


def control(name):
    """A control's name in the README's "In short", drawn as the control looks: a button, a knob, the keys."""
    if name in BUTTONS:
        return f'<kbd class="fm-btn">{html.escape(name)}</kbd>'
    if name in KNOBS:
        return f'<span class="fm-knob">{name}</span>'
    if re.fullmatch(r"(White|Black) keys", name):
        return f'<span class="fm-key {name.split()[0].lower()}">{name}</span>'
    if " / " in name:
        return " ".join(control(n) for n in name.split(" / "))
    raise SystemExit(f"README.md ## In short: no drawing for the control {name!r}")


def job(text, row):
    """A control's job, from its cell in the README's "In short", in short lines: the pages a button steps through,
    numbered, each with its knobs; what a tap does and what holding it does, each on its own line; or the cell's own list,
    a line each. ROW names the row when the cell can't be read."""
    def cap(t):
        return t if re.match(r"(white|black) \d", t) else t[:1].upper() + t[1:]

    def knobs(t):
        return f'<span class="fm-kn">{drawn(t)}</span>'

    def page(p):
        m = re.fullmatch(r"(.+?) \(([^()]+)\)", p)
        if not m:
            return f"<li><span><b>{drawn(cap(p))}</b></span></li>"
        name, inside = m.groups()
        # the knobs, by their names; anything else in brackets is a note on the page
        rest = knobs(inside) if all(k[:1].isupper() for k in inside.split(", ")) else f'<span class="fm-note">{drawn(inside)}</span>'
        return f"<li><span><b>{drawn(cap(name))}</b> {rest}</span></li>"

    def line(t):
        head, *rest = split_top(t, ": ")
        if not rest:
            return f"<p>{drawn(cap(t))}</p>"
        rest = ": ".join(rest)
        if head == "a tap":
            return f'<p><span class="fm-tag">tap</span> {drawn(rest)}</p>'
        held = re.fullmatch(r"((?:white|black) \d+(?:–\d+)?) held", head)     # "white 6 held": the key, then held
        if held:
            label = f'{drawn(held.group(1))} <span class="fm-tag">held</span>'
        else:                                       # a note in brackets at the end, lighter: "The top key (G)"
            note = re.fullmatch(r"(.+?) (\([^()]+\))", head)
            label = f'<b>{drawn(cap(note.group(1)))}</b> <span class="fm-note">{drawn(note.group(2))}</span>' if note \
                else f"<b>{drawn(cap(head))}</b>"
        if rest.startswith("the knobs "):
            return f"<p>{label} {knobs(rest[len('the knobs '):])}</p>"
        return f"<p>{label} {drawn(rest)}</p>"

    first, *more = split_top(text, ". ")
    tap = split_top(first, ", held: ")          # "a tap: …, held: …"
    if len(tap) == 2:
        first, more = tap[0], ["Held: " + tap[1]] + more
    pages = split_top(first, "; again, ")
    out = ('<ol class="fm-pages">' + "".join(page(p) for p in pages) + "</ol>") if len(pages) > 1 else \
        "".join(line(i) for i in split_top(first, "; "))
    for sentence in more:
        for h in split_top(sentence, "; "):
            m = re.fullmatch(r"(?i)(held(?: on)?)(?:, |: )(.+)", h)
            if not m:
                raise SystemExit(f"README.md ## In short: row {row!r}: {h!r} isn't what holding it does")
            out += f'<p><span class="fm-tag">{m.group(1).lower()}</span> {drawn(m.group(2))}</p>'
    return out


def controls():
    """The README's "## In short" as the cheat sheet's controls: each control drawn as it looks, beside its job in short
    lines. A row for several controls ("PLAY · REC · EDIT") whose job splits the same way is a control each."""
    out = []
    for key, text in md_rows("In short")[2:]:
        if "*" in key + text:
            raise SystemExit(f"README.md ## In short: row {key!r}: the cheat sheet draws no bold or italics")
        names, jobs = key.split(" · "), split_top(text, " · ")
        if len(names) > 1 and len(jobs) != len(names):
            raise SystemExit(f"README.md ## In short: row {key!r} doesn't split into {names}")
        for name, j in zip(names, jobs if len(names) > 1 else [text]):
            out.append(f'<div class="fm-c"><dt>{control(name)}</dt><dd>{job(j, key)}</dd></div>')
    return "\n".join(out)


def whats_new(version):
    """The landing page's list: the bullets under the README's "## What's new in VERSION", so it's written once. Stops if
    this version has none, or a release would go out with the last one's news."""
    lines = (SRC / "README.md").read_text(encoding="utf-8").splitlines()
    head = "## What's new in " + version
    if head not in lines:
        raise SystemExit(f"README.md: no {head}")
    items = []
    for line in lines[lines.index(head) + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- "):
            items.append(line[2:])
        elif items and not line.strip():
            break                               # (the list is over: what follows it is the README's own)
        elif items:
            items[-1] += " " + line.strip()
    if not items:
        raise SystemExit(f"README.md: nothing under {head}")

    def item(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2).removeprefix(SITE)}">{m.group(1)}</a>', t)
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return '<ul class="new">\n' + "".join(f"  <li>{item(t)}</li>\n" for t in items) + "</ul>"


def flows():
    """The cheat sheet's flows: the drawings. Their screens are docs/img/flow-*.png (tests/listen/flowshots.amb)."""
    page = (SRC / "web" / "cheat" / "flows.html").read_text(encoding="utf-8")
    for name in re.findall(r'src="\.\./img/([^"]+)"', page):
        if not (SRC / "docs" / "img" / name).is_file():
            raise SystemExit(f"web/cheat/flows.html: no docs/img/{name}")
    return page


SMK37_AWAY = "https://aisling.stephen8n.com/smk37/"   # where its pages are, for a build made without them (github.io's copy is retired)


def drawing(path, alt=None):
    """A drawing (an svg of tools/gen_fm1_figure.py's or the SMK-37 Elite's) to put inline: described by `alt`, or, with
    none, hidden from a screen reader (the root's, inside a link that says what it is)."""
    svg = Path(path).read_text(encoding="utf-8")
    if " id=" in svg:
        raise SystemExit(f"{path}: an id in a drawing that goes inline beside others")
    head = re.match(r'<svg [^>]*?role="img" aria-label="[^"]*"', svg)
    if not head:
        raise SystemExit(f"{path}: not one of the drawings")
    say = f'role="img" aria-label="{html.escape(alt)}"' if alt else 'aria-hidden="true" focusable="false"'
    return re.sub(r'role="img" aria-label="[^"]*"', say, svg, count=1)


def where(h):
    """A link on the root to one of the parts' pages: relative, unless that part's pages are published elsewhere."""
    for key, _, start, _ in PRODUCTS:
        if h.startswith(key + "/") and start.startswith("https:"):
            return start + h[len(key) + 1:]
    return h


def vers(s, version):
    """The parts' versions put into a card's words or links."""
    return (s.replace("__VERSION__", html.escape(version)).replace("__FX1__", FX1_VERSION)
            .replace("__SMK37__", SMK37_VERSION))


def part_cards(version, pics):
    cards = []
    for n, (key, state, out, does, links) in enumerate(PART_CARDS, 1):
        label, start, what = next((label, start, what) for k, label, start, what in PRODUCTS if k == key)
        state = vers(state, version)
        btns = "".join(f'<li><a class="btn{" go" if go else ""}" href="{where(vers(h, version))}">{t}</a></li>'
                       for t, h, go in links)
        cards.append(f'<section class="part" aria-labelledby="p-{key}">\n'
                     f'<a href="{start}" title="{html.escape(what)}"><div class="mg-num" aria-hidden="true">0{n}</div><div class="pic">{pics[key]}</div>'
                     f'<h2 id="p-{key}">{label}</h2><p class="state{" out" if out else ""}">{state}</p>'
                     f'<p class="does">{does}</p></a>\n<ul>{btns}</ul>\n</section>')
    return "\n".join(cards)


def controls_page(kind, svg_path):
    """One of the FM-1's controls pages (FM1_CONTROLS, FX1_CONTROLS): its drawing, its skins' buttons, its table."""
    svg = svg_path.read_text(encoding="utf-8")
    skins = ["orange"] + sorted(set(re.findall(r'data-skin="(\w+)"', svg)))
    buttons = "".join(f'<button type="button" value="{k}" aria-pressed="false">{k}</button>' for k in skins)
    btn_href, btn = kind["button"]
    return (CONTROLS.replace("__TITLE__", kind["title"]).replace("__DESC__", html.escape(kind["desc"]))
            .replace("__STRIP__", kind["strip"]).replace("__BUTTON_HREF__", btn_href).replace("__BUTTON__", btn)
            .replace("__NOTICE__", kind["notice"]).replace("__SKINS__", buttons)
            .replace("__PANEL__", drawing(svg_path, re.search(r'aria-label="([^"]*)"', svg).group(1)))
            .replace("__SVG__", "../../img/" + svg_path.name).replace("__TABLE_HEAD__", kind["table_head"])
            .replace("__TABLE__", md_table(kind["table"][1], kind["table"][0], kind.get("manual"))).replace("__AFTER__", kind["after"]))


# FX-1's installer: the FM-1's page (web/amb_installer.html) and its code as they are, FX-1's words where the page has
# AISLING's. Each is changed where it is once, so a change to the page that moves one stops the build instead of leaving
# AISLING's words on FX-1's page. Its "Back to the stock firmware" becomes "Going back", pointing at AISLING's page
FX1_INSTALL_EDITS = (
    ("<title>Install · AISLING</title>", "<title>Install · AISLING FX-1</title>"),
    ('content="Install AISLING, free ambient firmware, on an M-VAVE FM-1 from the browser:',
     'content="Install AISLING FX-1, effects box firmware, on an M-VAVE FM-1 from the browser:'),
    ("put AISLING on your FM-1</p>", "put AISLING FX-1 on your FM-1</p>"),
    ("<h1>Install <span>AISLING</span></h1>", "<h1>Install <span>FX-1</span></h1>"),
    ('href="../manual/#recovering', 'href="../../manual/#recovering'),
    ("AISLING is by CÚ_STE", "AISLING FX-1 is by CÚ_STE"),
    ('"https://github.com/stephencummins/fm1-aisling" target="_blank" rel="noopener">github.com/stephencummins/fm1-aisling<',
     f'"{FX1_REPO}" target="_blank" rel="noopener">{FX1_REPO.removeprefix("https://")}<'),
)
FX1_INSTALL_BACK = """<details id="back">
  <summary data-t="backh"></summary>
  <div class="mg-in">
  <p data-t="back1"></p>
  <p data-t="back2"></p>
  <p class="btns"><a class="btn" href="../../install/" data-t="backgo1"></a>
  <a class="btn" href="../../install/#stock" data-t="backgo2"></a></p>
  </div>
  </details>"""
FX1_INSTALL_TEXT = {
    "en": {"ready": "Ready to install AISLING FX-1 ", "manual": "Back to AISLING FX-1",
           "chipother": "not one AISLING FX-1 knows", "backh": "Going back",
           "back1": "AISLING goes back over FX-1 from its own install page, as over any firmware. When that was tried, with "
                    "no save made in FX-1, AISLING's saved pieces were as they had been.",
           "back2": "The stock firmware goes back as it does from AISLING, and only in the version whose bootloader your "
                    "FM-1 already has: V16 with M-VAVE's M-UPGRADE, V15 from The Firmware Hub. What FX-1 saved may be lost.",
           "backgo1": "Install AISLING", "backgo2": "Back to the stock firmware"},
    "ja": {"ready": "インストールできます: AISLING FX-1 ", "manual": "AISLING FX-1 のページへ",
           "chipother": "AISLING FX-1 の知らないチップ", "backh": "元に戻す",
           "back1": "AISLING は、ほかのファームウェアと同じように、AISLING のインストールページから FX-1 の上に入れられます。"
                    "FX-1 で保存せずに試したところ、AISLING で保存した曲はそのまま残っていました。",
           "back2": "純正ファームウェアも AISLING からと同じように戻せますが、FM-1 にすでに入っているブートローダーと同じバージョンに"
                    "限ります（V16 は M-VAVE の M-UPGRADE で、V15 は The Firmware Hub から）。FX-1 で保存したものは消えることがあります。",
           "backgo1": "AISLING をインストールする", "backgo2": "純正ファームウェアに戻す"},
}


def fx1_installer(page):
    """FX-1's installer page from the FM-1's (before its code and metadata go in)."""
    for old, new in FX1_INSTALL_EDITS:
        if page.count(old) != 1:
            raise SystemExit(f"web/amb_installer.html: {old!r} is not there once, for FX-1's installer")
        page = page.replace(old, new)
    page, n = re.subn(r'<details id="stock">.*?</details>', FX1_INSTALL_BACK, page, flags=re.S)
    if n != 1:
        raise SystemExit("web/amb_installer.html: no one stock section, for FX-1's installer")
    words = "".join(f"Object.assign(TEXT.{lang}, {json.dumps(t, ensure_ascii=False)});\n" for lang, t in FX1_INSTALL_TEXT.items())
    mark = 'let lang = "en";'
    if page.count(mark) != 1:
        raise SystemExit(f"web/amb_installer.html: {mark!r} is not there once, for FX-1's installer")
    return page.replace(mark, "/* AISLING FX-1's words (tools/make_pages.py) */\n" + words + mark)


def fx1_package(path):
    """FX-1's package: the release's asset, byte for byte, with its identity and its loader -> (bytes, identity)."""
    if not path.exists():
        raise SystemExit(f"no {path}: FX-1's package, from its release (gh release download v{FX1_VERSION} "
                         f"-R stephencummins/fx1-aisling -p '*.fwsc' -D build), or give one with --fx1 FILE")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FX1_SHA256:
        raise SystemExit(f"{path}: not FX-1 {FX1_VERSION}'s release package (its sha256 differs from FX1_SHA256)")
    product = product_of(raw)
    if not re.fullmatch(r"FM-1_391(?!000000)\d{6}", product) or b"FELUCCA-LOADER-1" not in raw:
        raise SystemExit(f"{path}: identity {product!r}, or no update loader: not a release of FX-1")
    return raw, product


def fx1_landing():
    """FX-1's page, with its screens if there are any in docs/img (fx1-*.png, from the simulator: tests/scenarios-fx)."""
    page = FX1_LANDING
    shots = [(f, a) for f, a in FX1_SHOTS if (SRC / "docs" / "img" / f).exists()]
    figs = "".join(f'  <figure><img src="../img/{f}" width="240" height="240" alt="{html.escape(a)}"><figcaption><b>{b}</b>{c}</figcaption></figure>\n'
                   for f, a in shots for b, c in [FX1_CAPTIONS[f]])
    out, box = ("ears", "Headphones", "or a speaker or an amp"), lambda w: ("fx1", "FM-1", w, "fx")
    for k, v in {
            "__CAR_CSS__": pedals.CAR_CSS, "__CAROUSEL__": pedals.carousel(), "__PICS_CSS__": pedal_pics.CSS,
            "__CHAIN_GTR__": pedals.chain("The guitar's way through", ("guitar", "Guitar", "or a microphone"), "guitar lead",
                                          ("irig", "Interface", "an iRig, or any with a guitar input"), "its lead",
                                          ("mac", "Computer", "running music software", "on"), "USB", box("running FX-1"), "3.5&nbsp;mm", out),
            "__CHAIN_MIC__": pedals.chain("The microphone's way through", ("mic", "Microphone", "or an instrument"), "its lead",
                                          ("card", "USB sound card", "microphone socket", "on"), "USB",
                                          ("hub", "Powered splitter", "charger on its other leg"), "USB-C", box("Input: Card"), "3.5&nbsp;mm", out),
            "__WIN_SOUND__": pedal_pics.win("Sound settings", ("Input", "your interface"), ("Output", "AISLING FX-1"), ("Rate", "44.1&nbsp;kHz"), ("Buffer", "64")),
            "__WIN_TRACK__": pedal_pics.win("Audio track", ("From", "the guitar"), ("Monitor", "In")),
            "__WIN_OUT__": pedal_pics.win("Sound", ("Output", "AISLING FX-1")),
            "__I_GET__": pedal_pics.icon("get"), "__I_CABLE__": pedal_pics.icon("cable"),
            "__SHOTS__": f'<div class="shots6">\n{figs}</div>' if shots else "",
            "__PANEL__": drawing(SRC / "docs" / "img" / "fx1-controls.svg"),
            "__REPO__": REPO, "__SITE__": SITE, "__BY__": BY, "__FX1_REPO__": FX1_REPO, "__FX1V__": FX1_VERSION}.items():
        page = page.replace(k, v)
    return page


# FX-1's screens, as the simulator draws them, for its page
FX1_SHOTS = (("fx1-pedal.png", "Pan's screen: his four knobs, the level coming in, and his picture"),
             ("fx1-knob.png", "A knob turning: its value large on a dial, with a line of help"),
             ("fx1-list.png", "The list: eight pedals, three of them on, and the six presets"),
             ("fx1-chain.png", "Man-Moth's screen in a chain of three, with the chain's names along the top"),
             ("fx1-settings.png", "The settings: Input, Screen, Lights and Save"),
             ("fx1-card.png", "The settings with a USB sound card as the input: PLAYING, and the card's name (1.2's screen)"))

FX1_CAPTIONS = {"fx1-pedal.png": ("A pedal", "Its picture moves with the sound."),
                "fx1-knob.png": ("A knob, turning", "Its value, large."),
                "fx1-list.png": ("The list", "GLO, twice."),
                "fx1-chain.png": ("A chain", "The pedals that are on, along the top."),
                "fx1-settings.png": ("Settings", "GLO, once."),
                "fx1-card.png": ("Playing, card in", "Sound is coming in from the sound card. This is 1.2's screen.")}


def manual_images(md, dest):
    """The images a manual names (docs/img/...), beside it."""
    dest.mkdir(parents=True, exist_ok=True)
    for name in sorted(set(re.findall(r"\]\(img/([^)\s]+)", (SRC / "docs" / md).read_text(encoding="utf-8")))):
        shutil.copy(SRC / "docs" / "img" / name, dest / name)


def cheat_sheet(version):
    return (CHEAT.replace("__VERSION__", html.escape(version)).replace("__BY__", BY)
            .replace("__CONTROLS__", controls()).replace("__PIECES__", md_table("The pieces"))
            .replace("__FLOWS_CSS__", (SRC / "web" / "cheat" / "flows.css").read_text(encoding="utf-8"))
            .replace("__FLOWS__", flows()))


def check_visualiser_bar():
    """The visualiser carries its own copy of the bar, because it fetches nothing. Stop if it no longer says what the
    switch (site_brand.switch) and the FM-1's NAV say (a new page in NAV, say): it would be published with one page missing.
    (Before site_brand.away: its copy points at the parts' places here, and main moves the SMK-37's if it must.)"""
    page = (SRC / "web" / "visualiser" / "index.html").read_text(encoding="utf-8")
    for cls, items in (("sitebar-kit", switch()), ("sitebar-nav", NAV)):
        nav = re.search(rf'<nav class="{cls}".*?</nav>', page, re.S)
        found = re.findall(r'href="([^"]+)"[^>]*>([^<]+)(?:<small>[^<]*</small>)?</a>', nav.group(0)) if nav else []
        want = [(href if href.startswith("https:") else SITE + href, label) for _, label, href, _ in items]
        if found != want:
            raise SystemExit(f"web/visualiser/index.html: its {cls} differs from tools/site_brand.py's:\n  {found}\n  {want}")


# where a page's gnome goes: after the last label of its header strip, or, on the pages without one, after this text
GNOME_STRIP = re.compile(r'<(?:div class="strip"|div id="strip"|header)>.*?</(?:div|header)>', re.S)
GNOME_AT = {"404.html": r'<p class="kick">[^<]*', "editor/index.html": r'<div class="ed-cover">.*?<p>[^<]*',
            "packs/index.html": r'<div class="pk-cover">.*?<p>[^<]*'}
GNOME_NOT = {"screen/index.html", "emu/visualiser.html"}      # a page that only sends you on; the emulator's drawer


def put_gnomes(out):
    """The gnome, once on every page: those that say who made them have it already, by BY."""
    for f in sorted(out.rglob("*.html")):
        rel = f.relative_to(out).as_posix()
        page = f.read_text(encoding="utf-8")
        if rel in GNOME_NOT:
            continue
        if 'class="gnome"' not in page:
            gnome = GNOME.replace("<a ", '<a target="_blank" rel="noopener" ', 1) if rel.startswith("visualiser/") else GNOME
            m = re.search(GNOME_AT[rel], page, re.S) if rel in GNOME_AT else GNOME_STRIP.search(page)
            if not m:
                raise SystemExit(f"{rel}: nowhere for the gnome (GNOME_AT)")
            at = m.end()
            if rel not in GNOME_AT:
                ends = [e.start() for e in re.finditer(r'</(?:p|h1)>', m.group(0))]
                if not ends:
                    raise SystemExit(f"{rel}: no label in its strip for the gnome")
                at = m.start() + ends[-1]
            word = re.search(r'[^\s<>]*$', page[:at]).start()          # it never starts a line: it stays with the last word
            if word < at:
                gnome = f'<span style="white-space:nowrap">{page[word:at]}{gnome}</span>'
            page = page[:word] + gnome + page[at:]
            f.write_text(page, encoding="utf-8")
        if page.count('class="gnome"') != 1:
            raise SystemExit(f"{rel}: {page.count('class=' + chr(34) + 'gnome' + chr(34))} gnomes, not one")


def write_sitemap(out):
    """sitemap.xml, every page a search engine may list (not those marked noindex), and robots.txt, which names it"""
    pages = [p for p in sorted(out.rglob("index.html")) if not re.search(r'name="robots"[^>]*noindex', p.read_text(encoding="utf-8"))]
    urls = "".join(f"  <url><loc>{SITE}{p.parent.relative_to(out).as_posix() + '/' if p.parent != out else ''}</loc></url>\n"
                   for p in pages)
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")


def news_items():
    """The root's news: every section of it whose kicker (its mg-kick) names a month, newest month first and in the
    page's order within one. So a release's section is all there is to write; the cover's strip and the list follow.
    Each is (the section's id, what it is, its month, its headline, its first sentence)."""
    items = []
    for sid, body in re.findall(r'<section[^>]*\bid="([\w-]+)"[^>]*>(.*?)</section>', CHOOSER, re.S):
        kick = re.search(r'<p class="mg-kick">(.*?)</p>', body, re.S)
        when = kick and re.search(r"\b(" + "|".join(calendar.month_name[1:]) + r") (\d{4})\b", kick[1])
        if not when:
            continue
        what = [t for t in kick[1].split(" · ") if t not in ("What's new", "Also new", "New") and when[0] not in t]
        head = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)[1]
        stand = re.sub(r"<[^>]+>", "", re.search(r'<p class="mg-stand">(.*?)</p>', body, re.S)[1])
        items.append((sid, what[0] if what else "AISLING", when[0], head, re.split(r"(?<=\.)\s", stand)[0],
                      (int(when[2]), list(calendar.month_name).index(when[1]))))
    items.sort(key=lambda i: i[5], reverse=True)      # (stable: the page's order is kept within a month)
    if len(items) < 3:
        raise SystemExit("the root's cover needs three sections with a month in their mg-kick")
    return [i[:5] for i in items]


def home_page(version, parts):
    """The root, before its bar: CHOOSER with its cover (web/home/hero.*) and its news put in."""
    news, home = news_items(), SRC / "web" / "home"
    strip = [f'<li><a href="#{sid}"><small>{what}</small> <b>{head}</b></a></li>' for sid, what, _, head, _ in news[:3]]
    strip.append(f'<li class="all"><a href="#news"><small>what\'s new</small> <b>All {len(news)}</b></a></li>')
    rows = [f'<li><a href="#{sid}"><small>{what}<br>{when}</small><b>{head}</b><span>{first}</span></a></li>'
            for sid, what, when, head, first in news]
    hero = (home / "hero.html").read_text(encoding="utf-8").replace("__CUP__", CUP).replace("__STRIP__", "\n".join(strip))
    return (CHOOSER.replace("__HERO__", hero).replace("__NEWS__", "\n".join(rows))
            .replace("__HERO_CSS__", (home / "hero.css").read_text(encoding="utf-8"))
            .replace("__HERO_JS__", (home / "hero.js").read_text(encoding="utf-8"))
            .replace("__PARTS__", parts).replace("__VERSION__", html.escape(version)).replace("__SITE__", SITE).replace("__BY__", BY))


def main(pkg, version, out, smk37=None, fx1=None):
    check_visualiser_bar()
    pkg, out = Path(pkg), Path(out)
    fx1 = Path(fx1) if fx1 else SRC / "build" / f"aislingfx-{FX1_VERSION}.fwsc"
    fx1_raw, fx1_product = fx1_package(fx1)
    fx1_name = f"aislingfx-{FX1_VERSION}.fwsc"
    if smk37:
        smk37 = Path(smk37)
        for f in ("index.html", "controls/index.html", "manual/index.html", "img/smk37-panel.svg"):
            if not (smk37 / f).exists():
                raise SystemExit(f"{smk37}: no {f}: make the SMK-37 Elite's pages with tools/make_pages_smk37.py --marks DIR")
    else:
        site_brand.away("smk37", SMK37_AWAY)
    raw = pkg.read_bytes()
    product = product_of(raw)
    if not re.fullmatch(r"FM-1_353\d{6}", product):
        raise SystemExit(f"{pkg}: identity {product!r}: make a release build (tools/mini_build.sh --release X.Y)")
    if b"FELUCCA-LOADER-1" not in raw:
        raise SystemExit(f"{pkg}: no update loader in it")
    name = f"aisling-{re.sub(r'[^A-Za-z0-9.-]', '-', version)}.fwsc"
    if out.exists():
        shutil.rmtree(out)
    for d in ("install", "manual", "cheat", "firmware", "fm1/controls", "fx1/controls", "fx1/manual", "fx1/install"):
        (out / d).mkdir(parents=True)
    shutil.copy(pkg, out / "firmware" / name)
    (out / "firmware" / fx1_name).write_bytes(fx1_raw)
    # the installer, and FX-1's: the same page and code, each with its package's metadata
    page = (SRC / "web" / "amb_installer.html").read_text(encoding="utf-8")
    lib = strip_module((SRC / "web" / "fm1pkg.js").read_text(encoding="utf-8")) + "\n" + \
        strip_module((SRC / "web" / "fm1ota.js").read_text(encoding="utf-8"))
    for mark in ("/*LIB*/", "/*META*/"):
        if page.count(mark) != 1:
            raise SystemExit(f"amb_installer.html must contain {mark} once")
    meta = json.dumps({"version": version, "product": product, "pkg": "../firmware/" + name})
    (out / "install" / "index.html").write_text(stamp(page.replace("/*LIB*/", lib).replace("/*META*/", meta), "../", "install"),
                                                encoding="utf-8")
    meta = json.dumps({"version": FX1_VERSION, "product": fx1_product, "pkg": "../../firmware/" + fx1_name})
    (out / "fx1" / "install" / "index.html").write_text(
        stamp(fx1_installer(page).replace("/*LIB*/", lib).replace("/*META*/", meta), "../../", "install", "fx1"), encoding="utf-8")
    # the manual (a complete page; its images beside it). It's made by its own process, so it's told what isn't here
    away = [] if smk37 else ["--away", f"smk37={SMK37_AWAY}"]
    subprocess.run([sys.executable, str(SRC / "tools" / "manual_html.py"), str(SRC / "docs" / "MANUAL.md"),
                    str(out / "manual" / "index.html")] + away, check=True, capture_output=True)
    shutil.copytree(SRC / "docs" / "img", out / "manual" / "img")
    # the pages' pictures: the screenshots and the drawings (docs/img), the cards, the visualiser's painting
    shutil.copytree(SRC / "docs" / "img", out / "img")
    shutil.copy(SRC / "docs" / "card.png", out / "img" / "card.png")
    shutil.copy(SRC / "docs" / "card-fx1.png", out / "img" / "card-fx1.png")
    shutil.copy(SRC / "web" / "visualiser" / "share.jpg", out / "img" / "visualiser.jpg")
    # the root: the four parts, each drawn or pictured
    pics = {"fm1": drawing(SRC / "docs" / "img" / "fm1-controls.svg"),
            "fx1": '<img src="img/fx1-photo.webp" width="984" height="590" alt="">',     # docs/img: CÚ_STE's FM-1, skinned
            "smk37": drawing(smk37 / "img" / "smk37-panel.svg").replace('<svg ', '<svg data-skin="grey" ', 1) if smk37
            else f'<img src="{SMK37_AWAY}img/smk37-panel.svg" alt="">',
            "voxbox": '<img class="photo" src="voxbox/img/over-fm1.jpg" width="1280" height="720" alt="">'}
    (out / "index.html").write_text(stamp(home_page(version, part_cards(version, pics)), "", None, None), encoding="utf-8")
    # the FM-1's page, written as if at the root (as it was) and moved down one
    page = (LANDING.replace("__VERSION__", html.escape(version)).replace("__PKG__", name).replace("__REPO__", REPO)
            .replace("__SITE__", SITE).replace("__BY__", BY).replace("__NEW__", whats_new(version)))
    page = re.sub(r'\b(href|src)="(?!https?:|#|/|mailto:)', r'\1="../', page)
    page = page.replace("__PANEL__", drawing(SRC / "docs" / "img" / "fm1-controls.svg"))
    (out / "fm1" / "index.html").write_text(stamp(page, "../", None, "fm1"), encoding="utf-8")
    # the controls pages, the FM-1's and FX-1's
    (out / "fm1" / "controls" / "index.html").write_text(
        stamp(controls_page(FM1_CONTROLS, SRC / "docs" / "img" / "fm1-controls.svg"), "../../", "controls", "fm1"), encoding="utf-8")
    (out / "fx1" / "controls" / "index.html").write_text(
        stamp(controls_page(FX1_CONTROLS, SRC / "docs" / "img" / "fx1-controls.svg"), "../../", "controls", "fx1"), encoding="utf-8")
    # FX-1's page and its manual (docs/FX1.md, its images beside it)
    (out / "fx1" / "index.html").write_text(stamp(fx1_landing(), "../", None, "fx1"), encoding="utf-8")
    subprocess.run([sys.executable, str(SRC / "tools" / "manual_html.py"), str(SRC / "docs" / "FX1.md"),
                    str(out / "fx1" / "manual" / "index.html"), "--part", "fx1"] + away, check=True, capture_output=True)
    manual_images("FX1.md", out / "fx1" / "manual" / "img")
    # its pedals (tools/pedals.py): all eight together, and a page each
    shutil.copytree(SRC / "web" / "pedals" / "img", out / "fx1" / "pedals" / "img")
    shutil.copytree(SRC / "web" / "shelf" / "audio", out / "fx1" / "pedals" / "shelf" / "audio")
    shutil.copy2(SRC / "web" / "shelf" / "shelf.js", out / "fx1" / "pedals" / "shelf" / "shelf.js")
    for key, folder, root, text in pedals.pages(SITE, BY, FX1_VERSION):
        (out / "fx1" / "pedals" / folder).mkdir(exist_ok=True)
        (out / "fx1" / "pedals" / folder / "index.html").write_text(stamp(text, root, key, "fx1"), encoding="utf-8")
    # the SMK-37 Elite's pages, made on its branch, given this site's bar
    if smk37:
        shutil.copytree(smk37, out / "smk37")
        for f, root, key in (("index.html", "../", None), ("controls/index.html", "../../", "controls"),
                             ("manual/index.html", "../../", "manual")):
            page = stamp((out / "smk37" / f).read_text(encoding="utf-8"), root, key, "smk37")
            # its docs name its pages where they're published on their own: here, a link to one of them goes to its
            # copy beside it, but for the one that shows that address as its text
            page = re.sub(rf'<a href="{re.escape(SMK37_AWAY)}([^"]*)">(?!stephencummins\.github\.io)',
                          lambda m: f'<a href="{root}smk37/{m.group(1)}">', page)
            (out / "smk37" / f).write_text(page, encoding="utf-8")
    # the cheat sheet
    (out / "cheat" / "index.html").write_text(stamp(cheat_sheet(version), "../", "cheat"), encoding="utf-8")
    emu = SRC / "build" / "emu"
    if not (emu / "amb.wasm").exists():
        raise SystemExit("no build/emu/amb.wasm: run web/emu/build.sh (needs Emscripten)")
    shutil.copytree(emu, out / "emu")
    (out / "home").mkdir()                             # the root's cover: its 3D model, and the part of three.js it uses
    for f in ("fm1-3d.js", "three.js"):
        shutil.copy(SRC / "web" / "home" / f, out / "home" / f)
    (out / "emu" / "index.html").write_text(stamp((emu / "index.html").read_text(encoding="utf-8"), "../", "emu"), encoding="utf-8")
    # the editor: its own files (build/editor's copies of the harp, the style and the fonts are for serving it alone)
    ed = SRC / "build" / "editor"
    if not (ed / "amb.wasm").exists():
        raise SystemExit("no build/editor/amb.wasm: run web/editor/build.sh (needs Emscripten)")
    (out / "editor").mkdir()
    for f in ("amb.wasm", "engine.js", "worklet.js", "link.js", "editor.js", "editor.css"):
        shutil.copy2(ed / f, out / "editor" / f)
    (out / "editor" / "index.html").write_text(stamp((SRC / "web" / "editor" / "index.html").read_text(encoding="utf-8"), "../", "editor"), encoding="utf-8")
    # the sound packs: the page, and every pack in packs/ made afresh (tools/make_pack.py), listed in index.json
    (out / "packs").mkdir()
    for f in ("packs.js", "crate.js", "packfile.js", "worklet.js"):
        shutil.copy2(SRC / "web" / "packs" / f, out / "packs" / f)
    if (SRC / "web" / "packs" / "img").is_dir():       # the pieces' pictures (a piece's "picture" in its pack)
        shutil.copytree(SRC / "web" / "packs" / "img", out / "packs" / "img")
    (out / "packs" / "index.html").write_text(stamp((SRC / "web" / "packs" / "index.html").read_text(encoding="utf-8"), "../", "packs"),
                                              encoding="utf-8")
    listed = []
    for src in sorted((SRC / "packs").glob("*.json")):
        subprocess.check_call([sys.executable, str(SRC / "tools" / "make_pack.py"), str(src), "-o", str(SRC / "build" / "packs")])
        listed.append(json.loads((SRC / "build" / "packs" / src.name).read_text(encoding="utf-8")))
    (out / "packs" / "index.json").write_text(json.dumps(listed), encoding="utf-8")
    # how to make one (docs/PACKS.md, with every recipe key from the engine itself: tools/make_pack.py --keys)
    keys = subprocess.check_output([sys.executable, str(SRC / "tools" / "make_pack.py"), "--keys"], text=True)
    made = SRC / "build" / "PACKS.md"
    made.write_text((SRC / "docs" / "PACKS.md").read_text(encoding="utf-8").replace("<!--KEYS-->\n", keys), encoding="utf-8")
    (out / "packs" / "make").mkdir()
    subprocess.run([sys.executable, str(SRC / "tools" / "manual_html.py"), str(made), str(out / "packs" / "make" / "index.html"),
                    "--part", "packs"] + away, check=True, capture_output=True)
    # the harp, the bar's style and the fonts, at the root, for every page; Cloudflare's two files with them
    shutil.copytree(SRC / "web" / "brand", out, dirs_exist_ok=True)
    # the visualiser, as it is, but for its switch's SMK-37 if those pages aren't here
    shutil.copytree(SRC / "web" / "visualiser", out / "visualiser")
    if not smk37:
        v = out / "visualiser" / "index.html"
        v.write_text(v.read_text(encoding="utf-8").replace(f'href="{SITE}smk37/"', f'href="{SMK37_AWAY}"'), encoding="utf-8")
    # VOXBOX, the touch screen: its page, its pictures and builds, its Lego tray's page and its profiles page
    shutil.copytree(SRC / "web" / "voxbox", out / "voxbox")
    (out / "voxbox" / "index.html").write_text(stamp((SRC / "web" / "voxbox" / "index.html").read_text(encoding="utf-8"), "../", None, "voxbox"),
                                               encoding="utf-8")
    (out / "voxbox" / "tray" / "index.html").write_text(
        stamp((SRC / "web" / "voxbox" / "tray" / "index.html").read_text(encoding="utf-8"), "../../", "tray", "voxbox"), encoding="utf-8")
    (out / "voxbox" / "profiles" / "index.html").write_text(
        stamp((SRC / "web" / "voxbox" / "profiles" / "index.html").read_text(encoding="utf-8"), "../../", "profiles", "voxbox"), encoding="utf-8")
    # it was at screen/: Cloudflare sends that on (web/brand/_redirects); GitHub Pages ignores that file, so a page does
    (out / "screen").mkdir()
    (out / "screen" / "index.html").write_text(
        f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>VOXBOX has moved</title>\n'
        f'<link rel="canonical" href="{SITE}voxbox/">\n<meta http-equiv="refresh" content="0; url=../voxbox/">\n'
        f'<meta name="robots" content="noindex">\n</head>\n<body>\n<p>The VOXBOX page is now at <a href="../voxbox/">{SITE}voxbox/</a>.</p>\n'
        f'<script>location.replace("../voxbox/" + location.hash)</script>\n</body>\n</html>\n', encoding="utf-8")
    # the support page: M-Flasher and m-bootloader
    (out / "support").mkdir()
    (out / "support" / "index.html").write_text(stamp((SRC / "web" / "support" / "index.html").read_text(encoding="utf-8"), "../", "support"),
                                                encoding="utf-8")
    # the record page: an FM-1 into Ableton Live
    (out / "record").mkdir()
    (out / "record" / "index.html").write_text(stamp((SRC / "web" / "record" / "index.html").read_text(encoding="utf-8"), "../", "record"),
                                               encoding="utf-8")
    # Strudel in VS Code (strdltn), and the patch bench plug-in
    for name in ("strudel", "plugin"):
        (out / name).mkdir()
        (out / name / "index.html").write_text(stamp((SRC / "web" / name / "index.html").read_text(encoding="utf-8"), "../", name),
                                               encoding="utf-8")
    # the screen reader's words files (fm1-reader): every one ever made, for the devices that point at them
    shutil.copytree(SRC / "web" / "words", out / "words")
    (out / ".nojekyll").write_text("")
    put_gnomes(out)
    write_sitemap(out)
    print(f"site: {out}: index.html, fm1/ (and controls/), fx1/ (controls/, manual/, install/ ({fx1_product})), "
          f"smk37/ {'(from ' + str(smk37) + ')' if smk37 else '(not here: ' + SMK37_AWAY + ')'}, install/ ({product}), "
          f"manual/, cheat/, emu/, editor/, visualiser/, voxbox/ (and tray/), words/, firmware/{name} ({len(raw)} B) "
          f"and {fx1_name} ({len(fx1_raw)} B)")


if __name__ == "__main__":
    import os
    args = sys.argv[1:]
    smk = os.environ.get("SMK37_PAGES") or None
    if "--smk37" in args:
        i = args.index("--smk37")
        if i + 1 >= len(args):
            sys.exit(__doc__)
        smk = args[i + 1]
        del args[i:i + 2]
    fx = os.environ.get("FX1_PKG") or None
    if "--fx1" in args:
        i = args.index("--fx1")
        if i + 1 >= len(args):
            sys.exit(__doc__)
        fx = args[i + 1]
        del args[i:i + 2]
    if len(args) != 3:
        sys.exit(__doc__)
    main(*args, smk37=smk, fx1=fx)
