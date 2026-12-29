# SPDX-License-Identifier: GPL-3.0-only
"""The pedals pages' diagrams: what plugs into what, the FM-1 with the controls FX-1's pedals use, holds as bars, and
the pedals' own nameplates (cut from their screens, web/pedals/img). Used by tools/pedals.py."""
import gen_fm1_figure as fm

_S = '<svg class="ic" viewBox="0 0 120 72" aria-hidden="true">'
ICONS = {
    "mic": '<rect x="46" y="4" width="28" height="38" rx="14" class="f"/><path d="M36 28v4a24 24 0 0 0 48 0v-4M60 56v12M44 68h32M48 16h24M48 26h24"/>',
    "guitar": '<path d="M50 38C40 30 24 34 22 46c-2 14 12 24 26 20 10-3 10-9 18-12 8-4 8-14 0-18-6-3-10 6-16 2z" class="f"/><circle cx="44" cy="50" r="6"/><path d="M62 38 100 10M96 6l10 9"/>',
    "any": '<rect x="18" y="6" width="20" height="30" rx="10" class="f"/><path d="M12 26a16 16 0 0 0 32 0M28 42v14M18 56h20M62 48c-8-6-18-2-18 8 0 9 10 14 20 10 7-3 7-7 12-9 6-3 6-11 0-14-5-2-8 7-14 5zM72 44l32-28M100 12l8 8" />',
    "adapter": '<rect x="28" y="20" width="44" height="32" rx="6" class="f"/><circle cx="42" cy="36" r="8"/><path d="M72 30h12v12H72M84 36h20M94 32v8"/>',
    "irig": '<rect x="24" y="14" width="56" height="44" rx="8" class="f"/><circle cx="42" cy="36" r="9"/><circle cx="66" cy="36" r="5"/><path d="M80 36h10c8 0 4 18 18 18"/>',
    "split": '<rect x="14" y="26" width="30" height="20" rx="6" class="f"/><path d="M44 36h12c14 0 10-18 26-18h6M56 36c14 0 10 18 26 18h6"/><rect x="88" y="11" width="16" height="14" rx="3" class="on"/><rect x="88" y="47" width="16" height="14" rx="3"/>',
    "card": '<rect x="34" y="16" width="62" height="40" rx="7" class="f"/><path d="M34 27H18v18h16"/><circle cx="58" cy="36" r="8" class="pink"/><circle cx="80" cy="36" r="8"/>',
    "hub": '<rect x="42" y="8" width="36" height="24" rx="6" class="f"/><path d="M42 20H10M78 20h32M60 32v12"/><rect x="46" y="44" width="28" height="24" rx="4" class="on"/><path d="M62 47l-7 10h9l-6 9" class="bolt"/>',
    "fx1": '<rect x="14" y="8" width="92" height="56" rx="8" class="f"/><rect x="40" y="14" width="22" height="20" rx="3"/><circle cx="25" cy="18" r="4"/><circle cx="25" cy="30" r="4"/><circle cx="74" cy="18" r="4"/><circle cx="86" cy="18" r="4"/><circle cx="98" cy="18" r="4"/><path d="M22 44v14M32 44v14M42 44v14M52 44v14M62 44v14M72 44v14M82 44v14M92 44v14"/>',
    "mac": '<rect x="28" y="8" width="64" height="42" rx="5" class="f"/><path d="M16 60h88l-8-10H24z"/>',
    "get": '<rect x="28" y="8" width="64" height="42" rx="5" class="f"/><path d="M16 60h88l-8-10H24zM60 15v22M51 29l9 9 9-9"/>',
    "cable": '<rect x="6" y="16" width="38" height="26" rx="4" class="f"/><path d="M0 50h50l-6-8H6zM44 30h26"/><rect x="70" y="16" width="46" height="34" rx="5" class="f"/><rect x="82" y="21" width="12" height="11" rx="2"/><path d="M76 38v8M83 38v8M90 38v8M97 38v8M104 38v8M111 38v8"/>',
    "ears": '<path d="M30 46V36a30 30 0 0 1 60 0v10"/><rect x="22" y="40" width="16" height="26" rx="7" class="f"/><rect x="82" y="40" width="16" height="26" rx="7" class="f"/>',
}


def win(title, *rows):
    """a settings window: its title, and each setting with what to choose"""
    return (f'<div class="win"><p>{title}</p><dl>' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl></div>")


def icon(k):
    return f"{_S}{ICONS[k]}</svg>"


def plate(n, name):
    """pedal n's nameplate: its name and its creature, as on its screen"""
    return f'<span class="plate" role="img" aria-label="{name}" style="background-image:url(img/{n}.webp)"></span>'


def hold(label, *marks):
    """a press as a bar: (time, what happens), the longer the further along"""
    return (f'<div class="hold"><b>{label}</b><ol>'
            + "".join(f'<li><i>{t}</i><span>{w}</span></li>' for t, w in marks) + "</ol></div>")


def _dot(n, x, y):
    return f'<circle cx="{x}" cy="{y}" r="35" class="dot"/><text x="{x}" y="{y + 15}" text-anchor="middle" class="dotn">{n}</text>'


def panel(colours, shot):
    """the FM-1 with the controls the pedals use ringed and numbered; white keys 1-8 in the pedals' colours (ground, ink)"""
    s = [fm.knob(x, y, 26, n) for n, x, y in (("MASTER", 110, 104), ("SELECT", 256, 104), ("PRESETS", 110, 262), ("ALGORITHM", 256, 262))]
    s.append('<rect x="46" y="372" width="276" height="64" rx="14" class="tray"/>' + fm.button(62, 384, 116, 40, "OCT−") + fm.button(190, 384, 116, 40, "OCT+"))
    s.append(f'<rect x="374" y="40" width="300" height="300" rx="28" class="glass" stroke-width="2"/><image x="404" y="70" width="240" height="240" href="{shot}"/>')
    mid = 736 + (5 * 118 + 92) / 2
    s += [fm.knob(mid + (i - 1.5) * 150, 100, 25, f"KNOB {i + 1}") for i in range(4)]
    s.append('<rect x="718" y="214" width="718" height="190" rx="18" class="tray"/>')
    for r, row in enumerate((("FX", "SEL", "ENV", "LFO", "EDIT", "GLO"), ("HOME", "SAVE", "ARP", "SEQ", "PLAY|STOP", "REC"))):
        s += [fm.button(736 + i * 118, 236 + r * 96, 92, 50, n) for i, n in enumerate(row)]
    s.append(f'<rect x="{mid - 275}" y="42" width="550" height="106" rx="30" class="ring"/><circle cx="110" cy="264" r="37" class="ring"/>'
             '<rect x="1318" y="228" width="108" height="66" rx="16" class="ring"/><rect x="728" y="324" width="108" height="66" rx="16" class="ring"/>')
    x0, y0, w, h = 36, 470, fm.W - 72, 340
    pitch = (w - 24) / 16
    kw = pitch * .78
    s.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="20" class="tray"/>')
    for i in range(16):
        x = x0 + 12 + i * pitch + (pitch - kw) / 2
        g, ink = colours[i] if i < 8 else ("#f3ead7", "#1c1610") if i < 14 else (None, None)
        s.append(f'<rect x="{x:.1f}" y="{y0 + 146}" width="{kw:.1f}" height="177" rx="{kw / 2:.1f}" class="b"{f" style={chr(34)}fill:{g}{chr(34)}" if g else ""}/>')
        if g:
            s.append(f'<text x="{x + kw / 2:.1f}" y="{y0 + 290}" text-anchor="middle" class="kn" style="fill:{ink}">{i + 1}</text>')
    for a in fm.BLACK_AFTER:
        s.append(f'<rect x="{x0 + 12 + (a + 1) * pitch - kw / 2:.1f}" y="{y0 + 17}" width="{kw:.1f}" height="116" rx="{kw / 2:.1f}" class="b"/>')
    at = lambda i: round(x0 + 12 + i * pitch)
    for n, a, b in ((5, 0, 8), (6, 8, 14)):
        s.append(f'<path d="M{at(a) + 12} 838v18H{at(b) - 12}v-18" class="brk"/>' + _dot(n, (at(a) + at(b)) // 2, 866))
    s += [_dot(1, 182, 300), _dot(2, 1392, 95), _dot(3, 1436, 222), _dot(4, 712, 402)]
    return (f'<svg class="fmp pnl" viewBox="0 0 {fm.W} 920" role="img" aria-label="The FM-1, with the six things you use numbered: the PRESETS knob, '
            'knobs 1 to 4, GLO, HOME, white keys 1 to 8 and white keys 9 to 14">' + fm.style()
            + f'<rect x="4" y="4" width="{fm.W - 8}" height="912" rx="44" class="body"/>' + "".join(s) + "</svg>")


def key_row(colours, off=None, ring=None, label=""):
    """the fourteen white keys: 1-8 the pedals (ground, ink), 9-14 the presets; off: a pedal taken off; ring: the key in hand"""
    o = []
    for n in range(1, 15):
        x, (g, i) = 6 + (n - 1) * 36, colours[n - 1] if n < 9 else ("#146c41", "#f3ead7")
        gone = n == off
        o.append(f'<rect x="{x}" y="10" width="30" height="78" rx="15" class="kk{" gone" if gone else ""}"{"" if gone else f" style={chr(34)}fill:{g}{chr(34)}"}/>'
                 f'<text x="{x + 15}" y="74" text-anchor="middle" class="kn"{"" if gone else f" style={chr(34)}fill:{i}{chr(34)}"}>{n}</text>'
                 + (f'<rect x="{x - 4}" y="6" width="38" height="86" rx="19" class="kr"/>' if n == ring else ""))
    return f'<svg class="kbd" viewBox="0 0 510 98" role="img" aria-label="{label}">{"".join(o)}</svg>'


def crate_pic(colours):
    """a few sleeves in a crate, the front one lifted"""
    s = "".join(f'<rect x="{34 + 3 * k}" y="{44 - 8 * k}" width="{52 - 6 * k}" height="30" style="fill:{g}"/>' for k, (g, _) in reversed(list(enumerate(colours[1:4], 1))))
    return (f'{_S}{s}<rect x="32" y="30" width="56" height="34" style="fill:{colours[0][0]}"/><circle cx="60" cy="47" r="9"/><circle cx="60" cy="47" r="1.5"/>'
            '<path d="M22 50v18h76V50"/></svg>')


def hold_and_tap(a, b):
    """two keys: the first held, the second tapped (each: number, ground, ink)"""
    def key(x, k, word, down):
        n, g, i = k
        return (f'<rect x="{x}" y="{26 if down else 14}" width="70" height="130" rx="35" style="fill:{g}" class="hk"/>'
                f'<text x="{x + 35}" y="{128 if down else 116}" text-anchor="middle" class="hn" style="fill:{i}">{n}</text>'
                f'<text x="{x + 35}" y="196" text-anchor="middle" class="hw">{word}</text>')
    return ('<svg class="ht" viewBox="0 -16 260 222" role="img" aria-label="Hold one white key and tap another">'
            + key(30, a, "hold", True) + '<text x="130" y="96" text-anchor="middle" class="hp">+</text>' + key(160, b, "tap", False)
            + '<path d="M195 4v-12M174 8l-7-10M216 8l7-10" class="hk"/></svg>')


# what the diagrams need, on the pedals' pages and on FX-1's own
CSS = """
.sub { margin: 24px 0 10px; font: 600 24px/1.15 var(--brand-display); letter-spacing: .01em; }
.sub small { font: 400 12px/1.4 var(--brand-mono); letter-spacing: 0; color: var(--brand-muted); margin-left: 8px; }
.chain { list-style: none; display: flex; flex-wrap: wrap; align-items: stretch; margin: 0 0 14px; padding: 0; }
.chain li { flex: 1 1 110px; display: flex; flex-direction: column; justify-content: center; padding: 12px; border: 1px solid var(--brand-rule);
            background: var(--brand-ground); font-size: 12.5px; line-height: 1.4; }
.chain li b { display: block; margin: 0 0 3px; font: 600 19px/1.15 var(--brand-display); letter-spacing: .02em; }
.chain li.fx { background: var(--brand-green); border-color: var(--brand-green); color: var(--brand-ground); }
.chain li.on { background: var(--brand-strip); }
.chain li.by { flex: 0 0 auto; align-items: center; padding: 0 8px; border: 0; background: none; color: var(--brand-muted);
               font: 400 11px/1.3 var(--brand-mono); text-align: center; }
.chain li.by::after { content: "\\2192"; font-size: 18px; line-height: 1; color: var(--brand-rust); }
.chain li .ic { display: block; width: 100%; max-width: 116px; height: 70px; margin: 0 0 8px; }
.ic { fill: none; stroke: currentColor; stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
.ic .f { fill: var(--brand-strip); } .on .ic .f { fill: var(--brand-ground); } .fx .ic .f { fill: none; }
.ic .pink { fill: #ef9fb8; } .ic .on { fill: #f4c838; } .ic .bolt { stroke-width: 2; stroke: #1c1610; }
.press { display: flex; flex-wrap: wrap; gap: 10px 26px; align-items: flex-start; list-style: none; margin: 0 0 16px; padding: 0; }
.press li { position: relative; width: 128px; font-size: 12.5px; line-height: 1.4; text-align: center; }
.press li + li::before { content: "\\2192"; position: absolute; left: -24px; top: 16px; font-size: 20px; color: var(--brand-rust); }
.cap { display: flex; align-items: center; justify-content: center; height: 52px; margin: 0 auto 8px; width: 92px; border-radius: 10px;
       background: #8f4d40; color: #fbf0e4; font: 600 19px/1 var(--brand-display); letter-spacing: .04em; }
.cap.k { width: 52px; border-radius: 50%; background: #1c1614; box-shadow: 0 0 0 4px #ab5636; } .cap.keys { background: var(--brand-green); }
.kbd { display: block; width: 100%; max-width: 620px; height: auto; margin: 6px 0 8px; } .kk { stroke: var(--brand-ink); stroke-width: 1.5; }
.kk.gone { fill: none; stroke: var(--brand-muted); stroke-dasharray: 4 4; } .kn { font: 600 17px/1 var(--brand-display); fill: var(--brand-muted); }
.kr { fill: none; stroke: #d9541e; stroke-width: 5; }
.fine { margin: 0 0 16px; font-size: 13px; } .fine summary { cursor: pointer; color: var(--brand-green); } .fine ul { margin: 8px 0 0; padding-left: 20px; }
.dos li > .ic { display: block; width: 100%; max-width: 132px; height: 84px; margin: 0 0 10px; }
.dos li > img { display: block; width: 132px; height: 132px; margin: 0 0 10px; image-rendering: pixelated; }
.win { margin: 0 0 10px; border: 1.5px solid var(--brand-ink); border-radius: 7px; overflow: hidden; background: var(--brand-ground); }
.win > p { margin: 0; padding: 4px 9px; background: var(--brand-strip); border-bottom: 1.5px solid var(--brand-ink); font: 600 14px/1.3 var(--brand-display); }
.win dl { margin: 0; padding: 7px 9px; } .win dl > div { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0 8px; padding: 2px 0; }
.win dt { color: var(--brand-muted); font-size: 12px; } .win dd { margin: 0; font: 600 15px/1.3 var(--brand-display); color: var(--brand-green); }
.four { display: flex; gap: 8px; margin: 14px 0 10px; } .four > span { flex: 1; font: 600 13px/1.2 var(--brand-display); text-align: center; }
.four i { display: block; position: relative; width: 34px; height: 34px; margin: 0 auto 7px; border-radius: 50%; background: #1c1614; box-shadow: 0 0 0 3px #ab5636; }
.four i::after { content: ""; position: absolute; left: 16px; top: 4px; width: 2.5px; height: 11px; background: #fbf0e4; }
.four .up i { box-shadow: 0 0 0 3px #f4c838; transform: rotate(50deg); }
.duo { display: flex; align-items: center; gap: 12px; margin: 12px 0 10px; font: 600 26px/1 var(--brand-display); color: var(--brand-rust); }
.duo .cap { margin: 0; } .duo .key { width: 30px; height: 62px; border-radius: 15px; background: #8f4d40; box-shadow: 0 0 0 3px #f4c838; }
@media (max-width: 47.99rem) {
  .chain li:not(.by) { display: grid; grid-template-columns: 84px minmax(0, 1fr); column-gap: 12px; align-content: center; }
  .chain li .ic { grid-row: 1 / span 2; width: 84px; height: 52px; margin: 0; } .chain li b { align-self: end; }
  .press { display: grid; gap: 14px; } .press li { width: auto; display: grid; grid-template-columns: 92px auto 1fr; gap: 0 .5em; align-items: center; text-align: left; }
  .press .cap { margin: 0 6px 0 0; } .press .cap.k { margin: 0 26px 0 20px; } .press li + li::before { content: none; }
  .chain { flex-direction: column; } .chain li { flex: 0 0 auto; }
  .chain li.by { flex-direction: row; gap: 8px; padding: 6px 0; }
  .chain li.by::after { content: "\\2193"; }
}
"""
