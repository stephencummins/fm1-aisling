// SPDX-License-Identifier: GPL-3.0-only
// The crate on the Packs page: every pack's pieces as records you flick through, a pack's divider before its eight.
// The way it moves is Lo-FM's record store's (fm1-lofm: site/store/index.html). It has no state of its own but where
// it is: what plays, what can be installed and what is on the FM-1 are packs.js's, and its buttons press that page's.
//   AislingCrate(S, { hear, stop }) -> draw(): packs.js calls it at the end of every render
globalThis.AislingCrate = function (S, act) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const PIC = /^([a-z0-9-]+\/)?[a-z0-9-]+\.(webp|jpg|png)$/;
  const slug = (t) => t.toLowerCase().normalize("NFD").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  const look = (p) => (p.mine ? "" : ` look-${p.id}`);
  const side = (p, pc) => (p.sides || ["Light", "Dark"])[pc.side === "saint" ? 0 : 1];
  const crate = $("crate"), bin = $("bin"), sleeves = $("sleeves"), notes = $("crate-notes");
  let items = [], shown = [], at = 0, tabs = [];

  function image(pc) {                               // (its address waits in data-src till it is near the front)
    if (!pc.picture || !PIC.test(pc.picture)) return null;
    const img = el("img");
    img.dataset.src = `img/${pc.picture}`; img.alt = ""; img.width = 840; img.height = 560; img.draggable = false; img.decoding = "async";
    return img;
  }
  function icon(pc) {
    const NS = "http://www.w3.org/2000/svg", s = document.createElementNS(NS, "svg"), d = document.createElementNS(NS, "path");
    s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true");
    d.setAttribute("d", pc.icon || "M12 4v16M4 12h16");
    s.append(d);
    return s;
  }
  function sleeve(it, i) {
    const p = it.p, e = el("div", `pk-sleeve${look(p)}${it.pc ? ` ${it.pc.side}` : " card"}`);
    e.dataset.i = i;
    if (it.pc) {
      const top = el("div", "pk-art"), foot = el("div", "pk-title");
      top.append(image(it.pc) || icon(it.pc));
      foot.append(el("b", null, it.pc.name), el("span", null, `${p.name} · ${side(p, it.pc)}`));
      e.append(top, foot);
    } else {
      const of = el("div", "pk-of"), foot = el("div", "pk-title");
      for (const pc of p.pieces) of.append(image(pc) || icon(pc));
      foot.append(el("b", null, p.name), el("span", null, `${p.pieces.length} pieces`));
      e.append(of, foot);
      e.dataset.tab = p.name;
    }
    return e;
  }
  function build() {
    const was = items[at];
    shown = S.packs.slice();
    items = shown.flatMap((p) => [{ p, i: -1 }, ...p.pieces.map((pc, i) => ({ p, pc, i }))]);
    at = Math.max(0, was ? items.findIndex((it) => it.p === was.p && it.i === was.i) : 0);
    sleeves.replaceChildren(...items.map(sleeve));
    tabs = shown.map((p) => {
      const b = el("button", look(p).trim());
      b.type = "button";
      b.append(el("b", null, p.name), el("small", null, p.mine ? "yours" : `${p.pieces.length} pieces`));
      b.onclick = () => go(items.findIndex((it) => it.p === p));
      return b;
    });
    $("crate-tabs").replaceChildren(...tabs);
  }

  const playing = (it) => !!(it.pc && S.playing && S.playing.pack === it.p && S.playing.i === it.i);
  function place() {                                 // every sleeve where it stands, and what goes with the front one
    const it = items[at];
    [...sleeves.children].forEach((e, i) => {
      const k = i - at;
      e.classList.toggle("gone", k < 0);
      e.classList.toggle("deep", k > 6);
      e.classList.toggle("front", k === 0);
      e.style.setProperty("--k", Math.max(k, 0));
      e.style.zIndex = k < 0 ? 2000 + i : 1000 - 2 * k;
      e.style.transform = "";
      e.setAttribute("aria-hidden", k === 0 ? "false" : "true");
      if (k > -2 && k < 7) for (const im of e.querySelectorAll("img[data-src]")) { im.src = im.dataset.src; im.removeAttribute("data-src"); }
    });
    bin.className = `pk-bin${look(it.p)}`;
    $("crate-disc").style.visibility = it.pc ? "" : "hidden";
    $("crate-where").textContent = it.pc ? `${it.p.name} · ${it.pc.name} · ${it.i + 1} of ${it.p.pieces.length}` : `${it.p.name} · ${it.p.pieces.length} pieces`;
    $("crate-back").disabled = at === 0;
    $("crate-on").disabled = at === items.length - 1;
    tabs.forEach((b, n) => {
      const on = shown[n] === it.p, row = b.parentNode;
      b.setAttribute("aria-current", on ? "true" : "false");
      if (on && row && row.scrollWidth > row.clientWidth) row.scrollLeft = b.offsetLeft - row.offsetLeft - 16;
    });
  }
  function button(what, cls, text, fn, off) {
    const b = el("button", `btn${cls}`, text);
    b.type = "button"; b.dataset.do = what; b.disabled = !!off; b.onclick = fn;
    return b;
  }
  function tell() {                                  // the notes beside it
    const it = items[at], p = it.p, acts = el("div", "pk-acts"), on = playing(it);
    const had = notes.contains(document.activeElement) && document.activeElement.dataset.do;
    const facts = el("dl"), fact = (k, v) => facts.append(el("dt", null, k), el("dd", null, v));
    if (it.pc) {
      fact("side", side(p, it.pc)); fact("key", `${it.pc.key} ${it.pc.mode}`); fact("tempo", `${it.pc.tempo} bpm`);
      const h = button("hear", " go", on ? "■ Stop" : "▶ Hear it", () => act.hear(p, it.i)), plus = p.ui.adds[it.i];
      h.setAttribute("aria-pressed", on ? "true" : "false");
      acts.append(h);
      if (!plus.hidden) acts.append(button("add", "", plus.textContent, () => plus.click(), plus.disabled));
    } else {
      fact("pieces", String(p.pieces.length));
      acts.append(button("install", " go", p.ui.install.textContent, () => p.ui.install.click(), p.ui.install.disabled));
    }
    if (p.needs) fact("needs", `AISLING ${p.needs}`);
    acts.append(button("see", "", "See the whole pack", () => p.ui.sec.scrollIntoView({ block: "start" })));
    const say = el("p", "pk-said", p.ui.note.textContent);
    say.id = "crate-said";
    notes.replaceChildren(el("span", "pk-kick", it.pc ? p.name : "sound pack"), el("h3", null, it.pc ? it.pc.name : p.name),
      el("p", null, it.pc ? it.pc.about : p.about), facts, acts, say);
    if (had) { const b = notes.querySelector(`[data-do="${had}"]:not(:disabled)`) || notes.querySelector("button:not(:disabled)"); if (b) b.focus(); }
    crate.classList.toggle("playing", on);
  }
  function address() {
    const it = items[at], to = it.p.mine ? "" : `#${it.p.id}${it.pc ? `/${slug(it.pc.name)}` : ""}`;
    try { history.replaceState(null, "", location.pathname + location.search + to); } catch (e) { /* (a file: page) */ }
  }
  function go(n) {
    n = Math.max(0, Math.min(items.length - 1, n));
    if (n === at || !items.length) return;
    const left = items[at];
    at = n;
    place();
    address();
    if (playing(left)) act.stop(); else tell();      // (stopping renders, and that tells)
  }
  function linked() {                                // #engawa or #engawa/asagiri: that one to the front
    const [id, name] = decodeURIComponent(location.hash.slice(1)).split("/");
    const n = items.findIndex((it) => !it.p.mine && it.p.id === id && (name ? !!it.pc && slug(it.pc.name) === name : !it.pc));
    if (n < 0) return;
    at = n;
    place(); tell();
    $("crate-tabs").scrollIntoView({ block: "start" });
  }

  $("crate-back").onclick = () => go(at - 1);
  $("crate-on").onclick = () => go(at + 1);
  crate.addEventListener("keydown", (e) => {
    let d = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key];
    if (e.key === "Home") d = -items.length; else if (e.key === "End") d = items.length;
    if (!d || e.altKey || e.ctrlKey || e.metaKey) return;
    go(at + d); e.preventDefault();
  });
  // a click on the front one, or a drag towards you (down, or to the left), flicks it over; a drag the other way brings the last one back
  let drag = null;
  crate.addEventListener("pointerdown", (e) => {
    const s = e.target.closest(".pk-sleeve");
    if (!s || e.button) return;
    drag = { x: e.clientX, y: e.clientY, i: +s.dataset.i, d: 0, s, moved: false };
    if (drag.i === at) { crate.classList.add("held"); try { crate.setPointerCapture(e.pointerId); } catch (x) { /* (it has gone) */ } }
  });
  crate.addEventListener("pointermove", (e) => {
    if (!drag || drag.i !== at) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.d = Math.abs(dx) > Math.abs(dy) ? -dx : dy;
    if (Math.abs(drag.d) > 6) drag.moved = true;
    drag.s.style.transform = drag.d > 0 ? `translateY(${Math.min(drag.d / 8, 26)}px) rotateX(${-Math.min(drag.d / 2.4, 80)}deg)` : `rotateX(${Math.min(-drag.d / 14, 7)}deg)`;
  });
  function drop(e) {
    if (!drag) return;
    const d = drag;
    drag = null;
    crate.classList.remove("held");
    d.s.style.transform = "";
    if (d.i !== at) { if (e.type === "pointerup") go(d.i); return; }      // one further back: straight to it
    if (d.d > 56) go(at + 1);
    else if (d.d < -56) go(at - 1);
    else if (!d.moved && e.type === "pointerup") go(at < items.length - 1 ? at + 1 : 0);
  }
  crate.addEventListener("pointerup", drop);
  crate.addEventListener("pointercancel", drop);
  addEventListener("hashchange", linked);

  let first = true;
  return function draw() {
    if (shown.length !== S.packs.length || shown.some((p, n) => p !== S.packs[n])) { build(); if (items.length) place(); }
    $("crate-box").hidden = !items.length;
    if (!items.length) return;
    tell();
    if (first) { first = false; linked(); requestAnimationFrame(() => requestAnimationFrame(() => crate.classList.remove("still"))); }
  };
};
