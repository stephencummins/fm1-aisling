# SPDX-License-Identifier: GPL-3.0-only
"""The crate's clips: the FX-1 simulator plays a made harp through every pedal and preset of web/shelf/presets.json.
   python3 tools/shelf_clips.py SIMULATOR WORKDIR   -> web/shelf/audio/{p1..p8,NAME}.m4a
The knobs go in as the web page sends them (the link's area 11), so a preset the firmware would refuse fails here."""
import array, json, os, re, struct, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM, WORK = str(Path(sys.argv[1]).resolve()), Path(sys.argv[2]).resolve()
OUT = ROOT / "web" / "shelf" / "audio"
SLOT = {1: 3, 2: 2, 3: 0, 4: 0, 5: 1, 6: 0, 7: 1, 8: 1}
DEF = {1: (75, 80, 38, 100), 2: (70, 100, 0, 100), 3: (0, 40, 60, 100), 4: (60, 45, 0, 30), 5: (60, 50, 45, 100), 6: (1, 55, 45, 60), 7: (3, 50, 65, 80), 8: (25, 35, 35, 50)}


def harp(path):
    """a plucked string (Karplus-Strong) in C, from 1.8 s: a chord, a tune, a last chord"""
    sr, n = 44100, 13 * 44100
    out, seed = [0.0] * n, 7
    ev = [(0, 60), (.03, 67), (.06, 72), (.9, 76), (1.3, 74), (1.7, 72), (2.1, 67), (2.9, 69), (3.3, 72), (3.7, 74), (4.1, 79), (4.9, 76), (5.3, 72), (5.7, 60), (5.75, 64), (5.8, 67), (5.85, 72)]
    for t, m in ev:
        f = 440 * 2 ** ((m - 69) / 12)
        per = sr / f - .5
        L = int(per)
        fr = per - L
        buf = []
        for _ in range(L + 1):
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            buf.append(seed / 0x3FFFFFFF - 1)
        for _ in range(3):
            buf = [(buf[i] + buf[i - 1]) / 2 for i in range(L + 1)]
        at, prev = int((1.8 + t) * sr), 0.0
        for i in range(min(n - at, int(3.2 * sr))):
            a, b = buf[i % (L + 1)], buf[(i + 1) % (L + 1)]
            x = a * (1 - fr) + b * fr
            y = .9985 * (.5 * x + .5 * prev)
            prev = x
            buf[i % (L + 1)] = y
            out[at + i] += .55 * y * min(1, (3.2 * sr - i) / 8000)
    top = max(map(abs, out))
    path.write_bytes(b"".join(struct.pack("<hh", *(int(x / top * 15000),) * 2) for x in out))


def one(job):
    name, k = job
    d = WORK / name
    d.mkdir(parents=True, exist_ok=True)
    on = sorted(k, key=SLOT.get)
    empty = bytes(34)
    q = bytes([sum(1 << p - 1 for p in on), 0]) + struct.pack("16b", *([v for p in on for v in k[p]] + [0] * (16 - 4 * len(on)))) + bytes(16)
    (d / "shelf.bin").write_bytes(bytes([1, 255, 8, 6]) + (q + empty * 5 if on else empty * 6))
    (d / "s.amb").write_text(f"wait 600\nlink hello\nwait 60\nlinkfile {d}/shelf.bin\nlinkwrite 11\nexpect linkack 0\nlink bye\ntapkey w8\nwait 250\n"
                             + (f"expect chain {q[0]}\n" if on else "") + "wav c.wav\nwait 900\n" + ("wait 900\ntapkey w15\nwait 7300\n" if 2 in on else "wait 8200\n") + "wavstop\n")
    r = subprocess.run([SIM, str(d / "s.amb"), str(d)], capture_output=True, text=True, env={**os.environ, "AMB_FXCARD": "0", "AMB_FXRAW": str(WORK / "harp.raw")})
    if r.returncode or "FAIL" in r.stdout:
        return f"{name}: {r.stdout[-300:]}{r.stderr[-200:]}"
    with wave.open(str(d / "c.wav")) as w:
        if max(map(abs, array.array("h", w.readframes(w.getnframes())))) < 300:
            return f"{name}: silent"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(d / "c.wav"), "-af", "silenceremove=start_periods=1:start_threshold=-60dB,loudnorm=I=-19:TP=-2,afade=t=out:st=7.4:d=0.9", "-t", "8.3", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "112k", "-movflags", "+faststart", "-map_metadata", "-1", str(OUT / f"{name}.m4a")], check=True)
    return ""


WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
harp(WORK / "harp.raw")
jobs = [(f"p{p}", {p: DEF[p]}) for p in DEF]
jobs += [(re.sub(r"[^a-z0-9]+", "-", e["name"].lower()), {int(p): v for p, v in e["k"].items()}) for e in json.loads((ROOT / "web/shelf/presets.json").read_text())]
with ThreadPoolExecutor(6) as ex:
    bad = [b for b in ex.map(one, jobs) if b]
print("\n".join(bad) or f"{len(jobs)} clips")
sys.exit(bool(bad))
