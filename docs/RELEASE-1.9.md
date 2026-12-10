# AISLING 1.9: SESH (draft, not released)

AISLING 1.9 can play in a session. Plug two or more FM-1s, or an SMK-37 Elite, into one computer, open the SESH page
in Chrome or Edge, and seat each one as a musician in a pub. One leads; the others follow its chords and beat as their
own instruments, the way a ukulele player at a session watches the guitarist.

## New

- **SESH.** Up to five devices at one table. The lead plays its piece; each follower becomes one instrument:
  Fawn's harp, Paul's bouzouki chords, Eilish's bodhrán, Sean's pipes (drones and bass), Jamie's fiddle, Barry's
  whistle (a harmony). Anyone can take a solo by playing their keys: the tune passes to them and back to the lead two
  bars after they stop. The page tells devices apart by their own unit ID, so it doesn't matter which USB port they
  are on.
- **The bodhrán's groove.** A frame drum that plays like a person: low strokes on and ahead of the beat, light high
  ones between, a tap on the frame's edge, a swish of the hand, and a flourish at the end of a phrase. A reel's
  (4/4) or a jig's (6/8). Quiet, under the tune. On the device: Sequence 2's ALGORITHM, **Bodh Reel** and
  **Bodh Jig**, after Patch.
- **A softer Fiddle:** less bow hiss and bridge, a gentle top cut. Pieces that lead on the Fiddle sound a little
  warmer.
- **MIDI in for playing along:** CC 7 volume, 85 the leader's chord, 86 layers out, 87 the Lead for the keys alone,
  88-92 a layer's voice and what the keys play, 93 the bodhrán's groove (0-31 off, 32-63 a jig's, 64+ a reel's).
  While following, the screen shows SESH under the chord.
- **The SMK-37 Elite** gets all of the above, and can take any seat.

## Not in this release

- Slip jigs (9/8): AISLING's bar is always sixteen sixteenths.
- The SMK-37's faders as the session's mixer (an idea for later).

## To release (the 1.8.2 recipe)

1. Merge `sesh` into `main` by PR; `smk37-sesh` into `smk/main`.
2. Build with `tools/mini_build.sh --release 1.9` (and `--board smk37 --release 1.9`).
3. Bump `fmhub.json`, publish the site (SMK37_PAGES + FM1_READER), attach the packages to the release.
4. Turn on the links to sesh.stephen8n.com from the AISLING site and the family bar.
5. Video: `~/Movies/AISLING-1.9-SESH.mp4`.
