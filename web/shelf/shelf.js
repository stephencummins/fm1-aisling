// SPDX-License-Identifier: GPL-3.0-only
// The FX-1's shelf: its pedals and presets as records, to hear, and to put on or take off an FX-1 over USB (the link's area 11, see lk_shelf_put).
"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const { pedals: PED, presets: CAT } = JSON.parse($("shelf-data").textContent);
  const SLOT = [0, 3, 2, 0, 0, 1, 0, 1, 1];          // each pedal's group (en_ped_slot): one from each in a chain, played in this order
  const TYPES = { 3: 7, 6: 4, 7: 4 }, MID = { 1: 1, 2: 1, 4: 1 };   // a first knob that is a choice; a third that rests in the middle
  const AREA = 11, LEN = 208, ONE = 34, FIRST = 9, KEEP = "aisling-fx1-presets";
  const range = (p, i) => (!i && TYPES[p] ? [0, TYPES[p] - 1] : i === 2 && MID[p] ? [-50, 50] : [0, 100]);
  const order = (k) => Object.keys(k).map(Number).sort((a, b) => SLOT[a] - SLOT[b]);
  const S = { link: null, dev: null, busy: false, tab: "presets", at: { presets: 0, pedals: 0 }, mine: [], playing: null };
  const STILL = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const say = (t) => { $("said").textContent = t; };

  // ---- a preset from outside: checked as the FX-1 checks it
  function checked(x) {
    if (!x || typeof x !== "object" || typeof x.name !== "string" || !x.k || typeof x.k !== "object") return null;
    const name = x.name.replace(/[^ -~]/g, "").trim().slice(0, 15), k = {}, used = new Set();
    for (const [key, v] of Object.entries(x.k)) {
      const p = +key;
      if (!Number.isInteger(p) || p < 1 || p > 8 || used.has(SLOT[p]) || !Array.isArray(v) || v.length !== 4) return null;
      if (!v.every((n, i) => Number.isInteger(n) && n >= range(p, i)[0] && n <= range(p, i)[1])) return null;
      used.add(SLOT[p]);
      k[p] = v.slice();
    }
    return name && used.size ? { name, k, about: String(x.about || "").slice(0, 160), mine: true } : null;
  }
  try { S.mine = (JSON.parse(localStorage.getItem(KEEP)) || []).map(checked).filter(Boolean); } catch (e) { /* (none kept) */ }
  const keep = () => { try { localStorage.setItem(KEEP, JSON.stringify(S.mine)); } catch (e) { /* (private window: for this visit only) */ } };

  // ---- the FX-1's bytes
  function unpack(b) {
    const d = { on: b[1], places: [] };
    for (let i = 0; i < 6; i++) {
      const q = b.subarray(4 + i * ONE, 4 + (i + 1) * ONE), v = new Int8Array(q.slice(2, 18).buffer), k = {};
      if (!q[0]) { d.places.push(null); continue; }
      order(Object.fromEntries(PED.map((_, n) => n + 1).filter((p) => q[0] >> (p - 1) & 1).map((p) => [p, 0]))).forEach((p, j) => { k[p] = [...v.subarray(4 * j, 4 * j + 4)]; });
      const end = q.indexOf(0, 18), name = String.fromCharCode(...q.subarray(18, end < 0 ? ONE : end));
      d.places.push({ k, own: !!q[1], name: q[1] ? CAT.find((c) => c.key === FIRST + i).name : name });
    }
    return d;
  }
  function pack(d) {
    const b = new Uint8Array(LEN);
    b.set([1, d.on, 8, 6]);
    d.places.forEach((x, i) => {
      if (!x) return;
      const at = 4 + i * ONE, on = order(x.k);
      b[at] = on.reduce((m, p) => m | 1 << (p - 1), 0);
      b[at + 1] = x.own ? 1 : 0;
      on.forEach((p, j) => x.k[p].forEach((v, m) => { b[at + 2 + 4 * j + m] = v & 255; }));
      if (!x.own) [...x.name.slice(0, 15)].forEach((c, j) => { b[at + 18 + j] = c.charCodeAt(0); });
    });
    return b;
  }
  async function read() {
    const b = S.link && await S.link.read(AREA);
    return b && b.length === LEN && b[0] === 1 && b[2] === 8 && b[3] === 6 ? unpack(b) : null;
  }
  // Read first, so a change made on the FX-1 meanwhile isn't undone; read again after, so what is shown is what it holds.
  async function change(what, edit) {
    if (!S.link || S.busy) return;
    S.busy = true; draw(); say("Sending to the FX-1.");
    let t = "The FX-1 stopped answering. Nothing is certain until you connect again.";
    try {
      const now = await read();
      if (now) {
        const no = edit(now);
        if (no) t = no;
        else {
          const r = await S.link.write(AREA, pack(now));
          t = r === 0 ? what : r === 4 ? "The FX-1 is busy. Try again in a moment." : r === -1 ? t : "The FX-1 didn't take it. Nothing has changed.";
        }
        S.dev = await read() || S.dev;
      }
    } catch (e) { /* (t says it) */ }
    S.busy = false; draw(); say(t);
  }

  let looking = false;
  async function connect() {
    if (looking) return;
    looking = true;
    try { await seek(); } finally { looking = false; }
  }
  async function seek() {
    if (S.link) { S.link.close(); S.link = S.dev = null; draw(); say("Disconnected."); return; }
    if (!navigator.requestMIDIAccess) { say("Connecting needs Chrome or Edge on a computer. You can still listen here."); return; }
    say("Looking for an FX-1. The browser may ask to allow MIDI.");
    let access;
    try { access = await navigator.requestMIDIAccess({ sysex: true }); } catch (e) { say("MIDI wasn't allowed, so nothing is connected. You can allow it from the padlock by the address."); return; }
    const found = AislingLink.allPorts(access);
    if (!found.length) { say("No FX-1 found. Plug it into this computer by USB, with its Input set to Mac/PC, then connect again."); return; }
    let link = null, other = 0;                      // several FM-1s may be plugged in: the first with a shelf is the one
    for (const ports of found) {
      const l = new AislingLink(ports.input, ports.output, { onGone: () => { if (S.link === l) { S.link = S.dev = null; S.busy = false; draw(); say("The FX-1 has gone: the cable, or it stopped answering."); } } });
      const h = await l.open();
      if (h && h.shelf) { link = l; break; }
      if (h) other++;
      l.close();
    }
    if (!link) { say(other ? "Nothing connected here is running FX-1 2.0, which this page needs." : "It doesn't answer. Close other pages that are connected to it, then try again."); return; }
    S.link = link; S.busy = true; draw();
    S.dev = await read();
    S.busy = false;
    if (!S.dev) { link.close(); S.link = null; }
    draw(); say(S.dev ? "Connected. Changes are saved on the FX-1 as you make them." : "The FX-1 answered, but its shelf couldn't be read. Try again.");
  }

  // ---- listening
  const audio = new Audio();
  audio.preload = "none";
  audio.addEventListener("ended", () => stop());
  audio.addEventListener("error", () => { if (S.playing) { stop(); say("That clip didn't load."); } });
  function stop() { audio.pause(); S.playing = null; draw(); }
  function hear(id) {
    if (S.playing === id) { stop(); return; }
    audio.src = `audio/${id}.m4a`;
    S.playing = id;
    audio.play().catch(() => { if (S.playing === id) { stop(); say("The browser wouldn't play it. Press Listen again."); } });
    draw();
  }

  // ---- the crate
  const crate = $("crate");
  const list = () => (S.tab === "pedals" ? PED.map((p, n) => ({ ped: n + 1, name: p.name, about: p.line, k: { [n + 1]: p.k }, clip: `p${n + 1}` }))
    : [...S.mine, ...CAT].map((c) => ({ ...c, clip: c.mine ? null : c.name.toLowerCase().replace(/[^a-z0-9]+/g, "-") })));
  const dress = (e, p) => { const c = PED[p - 1], dark = parseInt(c.g.slice(1, 3), 16) < 96; for (const [n, v] of [["--a", c.i], ["--t", c.t], ["--l", c.g], ["--d", "#1c1610"], ["--b", dark ? c.i : c.g]]) e.style.setProperty(n, v); };
  let items = [], sleeves = [];
  function build() {
    items = list();
    S.at[S.tab] = Math.min(S.at[S.tab], items.length - 1);
    sleeves = items.map((x, i) => {
      const s = el("div", "pk-sleeve"), art = el("div", "pk-art"), t = el("div", "pk-title"), on = order(x.k);
      dress(s, on[0]);
      s.dataset.i = i;
      art.classList.toggle("many", on.length > 1);
      on.forEach((p) => { const m = el("img"); m.src = `../img/${p - 1}${STILL ? "" : "a"}.webp`; m.alt = ""; m.width = m.height = 240; m.loading = "lazy"; art.append(m); });
      t.append(el("b", "", x.name), el("span", "", x.ped ? `white key ${x.ped}` : on.map((p) => PED[p - 1].name).join(" + ")));
      s.append(art, t);
      return s;
    });
    $("sleeves").replaceChildren(...sleeves);
    for (const b of $("tabs").children) b.setAttribute("aria-current", String(b.dataset.tab === S.tab));
  }
  function go(i) {
    S.at[S.tab] = Math.max(0, Math.min(items.length - 1, i));
    if (S.playing) stop(); else draw();
  }
  function button(text, cls, fn, off) { const b = el("button", `btn ${cls}`, text); b.type = "button"; b.disabled = !!off; b.onclick = fn; return b; }
  const missing = (k) => order(k).filter((p) => S.dev && !(S.dev.on >> (p - 1) & 1));
  function notes(x) {
    const box = $("notes"), dl = el("dl"), acts = el("div", "pk-acts"), on = order(x.k), live = S.dev && !S.busy;
    const focus = box.contains(document.activeElement) ? document.activeElement.dataset.act : null;
    order(x.k).forEach((p) => dl.append(el("dt", "", PED[p - 1].name), el("dd", "", PED[p - 1].knobs.map((n, i) => `${n} ${!i && PED[p - 1].types ? PED[p - 1].types[x.k[p][0]] : x.k[p][i]}`).join(", "))));
    if (x.clip) acts.append(button(S.playing === x.clip ? "Stop" : "Listen", "", () => hear(x.clip)));
    if (x.ped) {
      const has = S.dev && S.dev.on >> (x.ped - 1) & 1, last = has && S.dev.on === 1 << (x.ped - 1);
      acts.append(button(!S.dev || has ? "Take off the FX-1" : "Put on the FX-1", "go", () => toggle(x.ped), !live || last));
      const a = el("a", "btn", "How to play it"); a.href = `../${PED[x.ped - 1].slug}/`; acts.append(a);
    } else {
      const s = el("select");
      s.id = "place"; s.setAttribute("aria-label", "White key to put it on");
      for (let i = 0; i < 6; i++) { const q = S.dev && S.dev.places[i], o = el("option", "", `Key ${FIRST + i}${S.dev ? `: ${q ? q.name || "yours, no name" : "empty"}` : ""}`); o.value = i; s.append(o); }
      s.value = S.place != null ? S.place : Math.max(0, S.dev ? S.dev.places.findIndex((q) => !q) : 0);
      s.onchange = () => { S.place = +s.value; };
      s.disabled = !live;
      acts.append(s, button("Put it on that key", "go", () => put(x, +s.value), !live));
      if (x.mine) acts.append(button("Remove from this browser", "", () => { S.mine = S.mine.filter((m) => m.name !== x.name); keep(); build(); draw(); say(`${x.name} is out of the crate.`); }));
    }
    [...acts.children].forEach((b, i) => { b.dataset.act = i; });
    const out = missing(x.k);
    const hint = !S.dev ? "Connect an FX-1 to change what is on it." : x.ped ? (S.dev.on === 1 << (x.ped - 1) ? "The last pedal stays on." : "") : out.length ? `${out.map((p) => PED[p - 1].name).join(" and ")} is off your FX-1; the preset still plays it.` : "";
    box.replaceChildren(el("h3", "", x.name), el("p", "", x.about || (x.mine ? "From a file." : "")), dl, acts, el("p", "pk-said", hint));
    if (focus != null && acts.children[focus]) acts.children[focus].focus();
  }
  const toggle = (p) => {
    const off = S.dev.on >> (p - 1) & 1, n = PED[p - 1].name;
    change(off ? `${n} is off the FX-1. Its knobs are remembered.` : `${n} is back on white key ${p}.`, (d) => {
      const on = off ? d.on & ~(1 << (p - 1)) : d.on | 1 << (p - 1);
      if (!on) return "The last pedal stays on.";
      d.on = on;
      return "";
    });
  };
  const put = (x, i) => {
    const was = S.dev.places[i];
    S.place = null;
    change(`${x.name} is on white key ${FIRST + i}${was ? `, in place of ${was.name || "the one with no name"}` : ""}.`, (d) => {
      d.places[i] = x.key === FIRST + i ? { k: x.k, own: true, name: x.name } : { k: x.k, own: false, name: x.name };
      return "";
    });
  };

  // ---- what is on the FX-1
  function save(q, i) {
    const name = q.name || `Key ${FIRST + i}`, a = el("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify({ fx1preset: 1, name, k: q.k }) + "\n"], { type: "application/json" }));
    a.download = `${name.replace(/[^A-Za-z0-9]+/g, "-")}.fx1preset`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    say(`${name} saved as a file. Anyone can add it to the crate below.`);
  }
  function device() {
    $("connect").textContent = S.link ? "Disconnect" : "Connect the FX-1";
    $("connect").disabled = S.busy;
    $("device").hidden = !S.dev;
    if (!S.dev) return;
    $("on-pedals").replaceChildren(...PED.map((p, n) => {
      const has = !!(S.dev.on >> n & 1), li = el("li"), b = el("button", has ? "on" : "");
      b.type = "button"; b.style.setProperty("--g", p.g); b.style.setProperty("--i", p.i);
      b.setAttribute("aria-pressed", String(has));
      b.disabled = S.busy || S.dev.on === 1 << n;
      b.append(el("b", "", p.name), el("small", "", has ? `key ${n + 1}` : "off"));
      b.onclick = () => toggle(n + 1);
      li.append(b);
      return li;
    }));
    $("on-presets").replaceChildren(...S.dev.places.map((q, i) => {
      const li = el("li"), acts = el("div", "sh-acts");
      li.append(el("small", "", `key ${FIRST + i}`), el("b", "", q ? q.name || "Yours, no name" : "Empty"), el("small", "", q ? order(q.k).map((p) => PED[p - 1].name).join(" + ") : "nothing on this key"));
      if (q) acts.append(button("Take off", "", () => change(`White key ${FIRST + i} is empty.`, (d) => { d.places[i] = null; return ""; }), S.busy), button("Save as a file", "", () => save(q, i), S.busy));
      if (!q || !q.own) { const c = CAT.find((y) => y.key === FIRST + i); acts.append(button("Put the original back", "", () => put(c, i), S.busy)); }
      li.append(acts);
      return li;
    }));
  }
  function draw() {
    const at = S.at[S.tab];
    sleeves.forEach((s, i) => { s.classList.toggle("gone", i < at); s.classList.toggle("front", i === at); s.classList.toggle("deep", i > at + 7); s.style.setProperty("--k", Math.max(0, i - at)); s.style.zIndex = i < at ? 2000 + i : 1000 - 2 * (i - at);   /* (the disc is at 999: just behind the front one) */ });
    $("where").textContent = `${at + 1} of ${items.length}`;
    $("back").disabled = !at; $("next").disabled = at === items.length - 1;
    crate.classList.toggle("playing", !!S.playing);
    const x = items[at];
    dress($("bin"), order(x.k)[0]);
    notes(x);
    device();
  }

  async function add(files) {
    let n = 0, last = "";
    for (const f of files) {
      let x = null;
      if (f.size < 4096) try { const j = JSON.parse(await f.text()); x = j && j.fx1preset === 1 ? checked(j) : null; } catch (e) { /* (not one) */ }
      if (!x) { last = `${f.name} isn't an FX-1 preset, or its settings are out of range.`; continue; }
      S.mine = [x, ...S.mine.filter((m) => m.name !== x.name)];
      n++; last = `${x.name} is at the front of the crate.`;
    }
    if (n) { keep(); S.tab = "presets"; S.at.presets = 0; build(); draw(); }
    if (last) say(last);
  }

  $("connect").onclick = connect;
  $("back").onclick = () => go(S.at[S.tab] - 1);
  $("next").onclick = () => go(S.at[S.tab] + 1);
  $("tabs").onclick = (e) => { const b = e.target.closest("button"); if (b && b.dataset.tab !== S.tab) { S.tab = b.dataset.tab; if (S.playing) { audio.pause(); S.playing = null; } build(); draw(); } };
  crate.onclick = (e) => { const s = e.target.closest(".pk-sleeve"); if (s) go(+s.dataset.i === S.at[S.tab] ? (S.at[S.tab] + 1) % items.length : +s.dataset.i); };
  crate.onkeydown = (e) => {
    const at = S.at[S.tab], to = { ArrowRight: at + 1, ArrowDown: at + 1, ArrowLeft: at - 1, ArrowUp: at - 1, Home: 0, End: items.length - 1 }[e.key];
    if (to == null || e.altKey || e.ctrlKey || e.metaKey) return;
    go(to); e.preventDefault();
  };
  $("add").onclick = () => $("file").click();
  $("file").onchange = (e) => { add([...e.target.files]); e.target.value = ""; };
  build(); draw();
})();
