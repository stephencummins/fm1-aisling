# AISLING FX-1

AISLING FX-1 turns an M-VAVE FM-1 into a box of eight effects pedals. The sound comes in over its USB socket: from a
microphone, a guitar or a pickup through a USB sound card, or from a computer that uses the FM-1 as its sound output.
It goes through one pedal, or a chain of up to four, and comes out of the FM-1's 3.5 mm socket. From a computer, the same
sound goes back up the cable too, so the computer can record it. It is AISLING with its voices taken out.

This manual is for **2.0**, the first with the pedals. 1.2 had AISLING's filter, echo, reverb and key effects instead, and has
[its own manual](https://github.com/stephencummins/fx1-aisling/blob/v1.2/docs/FX1.md).
[What has been tried](#8-what-has-been-tried) says how far 2.0 has got.

AISLING FX-1 is by CU_STE ([www.stephen8n.com](https://www.stephen8n.com)), from AISLING's own source, in a repository
of its own: [github.com/stephencummins/fx1-aisling](https://github.com/stephencummins/fx1-aisling). GPL-3.0. It is
not affiliated with M-VAVE.

![The eight pedals on the FX-1's screen: Undertoad, Snailmale, Man-Moth, Pygmalion, Newtral, L-ion, Mogpie and Pan](img/fx1-pedals.png "The eight pedals, in the order of white keys 1 to 8")

---

## Contents

1. Putting it on the FM-1
2. Setting it up with a computer
3. The controls
4. The screen
5. The pedals
6. Saving
7. MIDI
8. What has been tried
9. Going back to AISLING

---

## 1. Putting it on the FM-1

It goes on over AISLING, over another firmware or over the stock one, in either of two ways.

**From Chrome or Edge**, on [FX-1's install page](https://aisling.stephen8n.com/fx1/install/): connect the FM-1 to the
computer with a USB data cable, press Install, allow the page to use MIDI devices, and leave the cable in until it says
Done. It is AISLING's web installer with FX-1's package; FX-1 has not yet been put on with it, only from the command
line.

**From the command line**: download `aislingfx-2.0.fwsc` from
[the 2.0 release](https://github.com/stephencummins/fx1-aisling/releases/tag/v2.0) and put it on with the installer in
the source, which needs Python 3 with mido and python-rtmidi. Connect the FM-1 by USB first:

```
git clone https://github.com/stephencummins/fx1-aisling
pip3 install mido python-rtmidi
python3 fx1-aisling/tools/fm1_install.py aislingfx-2.0.fwsc
```

To build it yourself, the toolchain is AISLING's (see
[BUILDING.md](https://github.com/stephencummins/fx1-aisling/blob/main/BUILDING.md)), with one flag: in the clone,
`./build.sh --fx` makes `build/aislingfx-dev.fwsc`, and `./build.sh --release 2.0 --fx` makes 2.0.

The FM-1 then starts as **AISLING FX-1**: the launch screen says so, and so does its name over USB. Its identity is
its own, FM-1_391 and six digits (F, X and 1 on a phone's keys: 2.0 is FM-1_391020000, and a build that is not a
release FM-1_391000000), so The Firmware Hub and AISLING's web installer don't take it for AISLING. Without `--fx`
the same source builds AISLING.

## 2. Setting it up with a computer

1. Connect the FM-1's USB-C socket to the computer with a data cable. With a cable that only charges, the screen
   says NO COMPUTER OR SOUND CARD.
2. The computer finds a USB sound device called **AISLING FX-1 FM-1**, with an output (to the FM-1) and an input
   (from it). It needs no driver: it is a standard USB audio device, as AISLING's recording stream is.
3. Choose it as the computer's sound output, or as the output of one track in your music software, and play
   something. The line at the foot of the pedal goes from NO SOUND SENT YET to WAITING FOR SOUND when the computer opens
   the stream, and to PRESETS: CHANGE PEDAL when the sound arrives. Then the IN bar moves.
4. Listen at the FM-1's 3.5 mm socket, on headphones or into a mixer. MASTER sets the level there.
5. To record what comes out, choose the FM-1 as the computer's input too. That stream is at a fixed level, before
   MASTER: the computer sets its volume.

The stream is 44.1 kHz, 16-bit, stereo, the only rate it offers, so the computer converts to it where it must. The
FM-1 keeps time with the computer's clock: it watches how full its buffer is and resamples a little faster or slower
to match, so two clocks that disagree slightly make no clicks.

## 3. The controls

HOME shows the pedal, and the four knobs are its own. White keys are numbered from the left.

| Control | What it does |
|---|---|
| MASTER | The level at the 3.5 mm socket. The stream back to the computer doesn't follow it |
| KNOBS 1 to 4 | The four knobs of the pedal on the screen (see [The pedals](#5-the-pedals)) |
| PRESETS | The next or the last pedal, three clicks each. With a chain on, it goes round the chain's pedals |
| White keys 1 to 8 | A pedal each: Undertoad, Snailmale, Man-Moth, Pygmalion, Newtral, L-ion, Mogpie, Pan. Hold one and tap another to [chain them](#chaining) |
| White keys 9 to 14 | The six [presets](#presets) |
| White keys 15 and 16 | While Snailmale is on: 16 catches the chord that is sounding, 15 lets it go |
| HOME | Back to the pedal |
| GLO | The settings: **Input** (Mac/PC or Card), **Screen** (Dark or Light), **Lights**, **Save**. ALGORITHM there sets the sleep timer. Again: the list of pedals and presets, where KNOB 1 or SELECT changes the pedal |
| GLO or SAVE, held half a second and let go | Save |
| GLO, held for a second and a half | The knobs of the pedal on the screen go back to where they started. That isn't saved until you save it |

The black keys and the other buttons do nothing.

### A sound card instead of a computer

A microphone or an instrument can go through the pedals with no computer: it plugs into a USB sound card, and the card into the FM-1. On the settings page (GLO), turn KNOB 1, **Input**,
to **Card**; back to **Mac/PC** for any computer.

- **Power.** The FM-1 puts no power on its USB socket, so the card needs its own: a USB-C splitter that takes a charger
  on one leg and the card on the other, or a powered hub.
- **The card.** An ordinary USB audio (class 1) input, 16-bit, 44.1 or 48 kHz, stereo or mono (a mono one plays on both
  sides). It works out the rate from what arrives.
- **The sound comes out of the FM-1**, its headphone socket or speaker, not the card's.
- While Input is Card there is no USB to a computer: no MIDI over USB, and no firmware update. Hold
  GLO half a second to save it with the rest, and the FM-1 starts on Card. If it finds no sound card in 20 seconds it
  goes back to Mac/PC, so to update it, unplug the card, switch it off and on, and wait for that.
- The settings page says how it is going: NO SOUND CARD YET (check its power), NOT A SOUND CARD (nothing on it that this can
  use), TOO SLOW A DEVICE, WAITING FOR SOUND, or PLAYING with the card's name.
- With a microphone, use headphones, or keep the speaker well away, so it doesn't howl.

![The settings page with a sound card connected, from 1.2: PLAYING, and the card's name](img/fx1-card.png "Input on Card, a sound card connected (1.2's screen)")

## 4. The screen

![Pan on the screen: its four knobs and their values, two level bars, and its name and picture](img/fx1-pedal.png "A pedal: Pan")

**The pedal** (HOME) shows its four knobs with their values, then two bars: IN is the sound coming in, and the other is
what the pedal is doing. The top of the screen has the pedal's name, or the chain's. The line at the foot says PRESETS:
CHANGE PEDAL while sound comes in. If none does, it says why: NO COMPUTER OR SOUND CARD, NO SOUND SENT YET, or WAITING FOR SOUND.

![A knob turning: its value large on a dial, and a line saying what it does](img/fx1-knob.png "A knob turning")

**A knob you turn** fills the screen, with a line of help, until about a second and a half after you stop.

![The settings page: PLAYING, the level in left and right, the stream's counts, and the knobs Input, Screen, Lights and Save](img/fx1-settings.png "GLO: the settings")

**The settings page** (GLO) shows the sound coming in, in detail:

- **The state**, large: NO COMPUTER (no USB, a cable that only charges, or the computer asleep), NOTHING SENT YET (a
  computer is there, but the FM-1 isn't its output yet), OPEN, NO PACKETS (the computer has opened the stream, and no sound has
  come yet), PLAYING. With Input on Card, the states are [the card's](#a-sound-card-instead-of-a-computer).
- **L and R**, the level coming in, over 40 dB. The bar turns red at full scale: turn the source down a little.
- **The counts**: PACKETS, the packets that have come in; GAPS, the times the buffer ran dry; LOST, packets that arrived
  with the buffer full; WAITING, the fewest frames the buffer has held lately. GAPS and LOST should stay at 0, and the line
  turns orange if they don't. ODD PACKETS, in red, counts packets that weren't a whole number of frames.

![The list: the eight pedals, and the six presets with each part of the name in its pedal's colour](img/fx1-list.png "GLO again: the pedals and the presets")

**The list** (GLO again) has the eight pedals and the six presets.

## 5. The pedals

Every pedal has a **Dry** knob: how much of the sound before it gets through. At 0 you hear only the effect. The number
after each knob's name is where it starts.

**1. Undertoad.** A deep, sinking reverb with a wah in front of it.

- **Sink** (75): how far the tail sinks. At 100 it falls a whole octave.
- **Decay** (80): how long the tail rings.
- **Wah** (38): 0 is off. To the left it rocks slowly by itself; to the right each pluck opens it.
- **Dry** (100).

**2. Snailmale.** Catches a chord and holds it as a drone, so you can play over it. It catches by itself when you play after a
short rest (about a second and a half). White key 16 catches what is sounding now, and keeps it until white key 15 lets it go.

- **Hold** (70): how loud the held chord is.
- **Fade** (100): how long it lasts. At 100 it stays for ever.
- **Tone** (0): left is darker, right is brighter.
- **Dry** (100).

**3. Man-Moth.** Seven kinds of movement in one pedal.

- **Type** (Chorus): Chorus, Flange, Phase, Trem, Vibrato, Warble or Lo-fi.
- **Speed** (40): how fast it sways.
- **Depth** (60): how far it sways. At 0 there is no movement.
- **Dry** (100).

**4. Pygmalion.** Drive and fuzz, from warm to buzzing.

- **Drive** (60): how hard the sound is pushed.
- **Fuzz** (45): left is warm and round, right is buzzing.
- **Tone** (0): left is darker, right is brighter.
- **Dry** (30).

**5. Newtral.** A tape echo that wears out.

- **Time** (60): how far apart the repeats are, from 70 ms to just over a second.
- **Repeats** (50): how many. At 100 they go on for ever: turn it down to let them die away.
- **Wear** (45): worn tape. Each repeat is duller and more wobbly.
- **Dry** (100).

**6. L-ion.** Four synths that follow the strings you play. It hears notes from C4 (middle C) to C6, up to six at once. Clean
plucks work best.

- **Voice** (Neon): Organ, Neon, Robot or Choir.
- **Glow** (55): left is dim, right is bright.
- **Tail** (45): how long a note rings on.
- **Dry** (60).

**7. Mogpie.** Steals bits of your playing and throws them back.

- **Trick** (All): Back (backwards), Stutter, Chirp or All.
- **Size** (50): how big a bit it takes.
- **Chance** (65): how often it takes one.
- **Dry** (80).

**8. Pan.** Panpipes that play along with your strings and circle your head. It hears the same notes as L-ion, C4 to C6, up
to six at once; on a guitar, play high up the neck. Use headphones to hear the pipes go round.

- **Breath** (25): left is a clear whistle, right is all air.
- **Swell** (35): left is a short puff, right is a long pad.
- **Circle** (35): the pipes go round your head, faster to the right. 0 keeps them still.
- **Dry** (50).

### Chaining

Hold one pedal's white key and tap another's to add it. Tap it again, still holding, to take it off. Up to four play at
once, one from each group, and always in this order, whichever you add first:

| First | Second | Third | Last |
|---|---|---|---|
| Man-Moth, Pygmalion or L-ion | Newtral, Mogpie or Pan | Snailmale | Undertoad |

A second pedal from the same group takes the first one's place. Undertoad's wah always acts first.

![Man-Moth on the screen in a chain: the joined name Moth-newt-toad at the top, each part in its pedal's colour](img/fx1-chain.png "A chain: Moth-newt-toad")

The chain gets a joined name at the top of the screen, each part in its pedal's colour, with the one on the screen ringed. Turn
PRESETS, or tap the white key of a pedal in the chain, to see another and turn its knobs. Tap the key of a pedal that isn't in
it to go back to that one alone.

### Presets

Six chains, on white keys 9 to 14:

| Key | Preset | What it is |
|---|---|---|
| 9 | Moth-newt-toad | Shimmer: chorus, tape echo and reverb |
| 10 | Pan-toad | Slow, circling pipes in a big space |
| 11 | Lion-toad | A choir, as in a church |
| 12 | Snail-toad | A held drone |
| 13 | Mog-snail-toad | Glitches over a drone |
| 14 | Pyg-newt-toad | Overdrive with echo |

- **Tap** a key to load its preset, knobs and all. Its key lights.
- **Hold it for a second** to keep what is playing now, knobs included, on that key: PRESET SAVED.
- **Hold it for four seconds** to bring back the one it came with: AS IT CAME.

### Adding and removing pedals and presets

FX-1 holds eight pedals and six presets. You choose which are to hand.

- **On the FX-1**: press GLO twice for the list. Hold a pedal's white key for two seconds to take it off, and again to bring
  it back. Its key then does nothing and PRESETS goes past it, but it keeps its knobs, and a preset that uses it still plays.
  The others stay on their own keys, and one pedal always stays on.
- **On a preset's key**: hold it for four seconds to bring back the one it came with. If it already has that one, this
  empties the key; four seconds more brings it back.
- **From a computer**: [Add and remove pedals](https://aisling.stephen8n.com/fx1/pedals/shelf/), in Chrome or Edge, has more
  presets to listen to and put on any of the six keys. Set Input to Mac/PC first. A preset can be saved as a file and shared.

A new pedal comes with a new version of FX-1, not from the page.

## 6. Saving

FX-1 doesn't save by itself. To keep your settings, hold GLO (or SAVE) for half a second and let go, or turn Save on the
settings page. Knobs you haven't saved are lost when the FM-1 is switched off or updated.

- **Saved**: every pedal's four knobs, the pedal or the chain in use, Input, Screen and Lights.
- **Saved at once**: a preset you keep, bring back or take off, and which pedals are on.
- **Not saved**: the sleep timer.

**Where it saves.** FX-1 is AISLING underneath, so it saves where AISLING does, in AISLING's own format. NACHTFAHRT, DUB-1
and AMB-1 save in the same place in the FM-1's memory, so a save in FX-1 replaces theirs, and theirs replaces FX-1's.
Installing another firmware may lose what FX-1 saved. FX-1 uses no samples.

**Sleep.** The sleep timer (ALGORITHM on the settings page; off unless you set it) fades the socket after the time you choose,
even with sound still coming in, and that sound doesn't wake it: a touch does. The stream back to the computer goes on. If
you use FX-1 for long stretches without touching it, leave the timer off.

## 7. MIDI

FX-1 sends no MIDI: no notes, no clock, no control changes. Over USB from a computer, two things work the pedals:

- **A program change, 0 to 7**, chooses a pedal, in the order of the white keys: 0 is Undertoad, 7 is Pan.
- **CC 16 to 19** turn the four knobs of the pedal on the screen. They leave the settings page alone.

With Input on Card there is no USB to a computer, so no MIDI over it.

## 8. What has been tried

**2.0**, up to 29 Dec 2026:

- They have been played on one FM-1 (the second flash chip), with a harp and a small clip-on microphone through a USB sound card,
  and with an electric guitar.
- Pan, the six presets, and adding and removing pedals are on that FM-1 too. Their tests pass in the simulator; there are no
  notes yet from playing them on it.
- The page that adds presets has been tried against the simulator, not yet with an FM-1.
- The release package is on that FM-1: it starts, kept its saved settings, and showed no dropouts in a short check.
- One pedal alone left the processor room to spare, with no dropout. A chain of four has not been measured.
- A stick-on pickup has not been tried.

What follows is about the earlier versions, which had AISLING's effects and no pedals.

**1.0, on an FM-1** (one, with the first flash chip), with a Mac playing through it:

- The sound plays: PLAYING, with GAPS 0 and LOST 0, the buffer holding about 370 frames.
- It sounds right, and the screen keeps up with no lag.
- Turning Dry down leaves the effects as they were.
- Installing, with `tools/fm1_install.py`: the 1.0 package (the one on the release) over AISLING 1.4, AISLING 1.4 back over 1.0, and 1.0 over the stock
  firmware (V16). Each time FX-1 went on, a tone sent down the cable came back up it through the effects.
- AISLING's saved pieces after going to FX-1 and back, with no save in FX-1: as they were, byte for byte, all eight
  loading.

**1.0, in the simulator** (the whole app run on a computer, fed a tone, bursts and noise, each change measured against
the same run without it): every control and key it had, the saving, and the sleep timer.

**1.1** is 1.0 with the Screen setting and the knob strip's dividers. Its package has gone on one FM-1 over AISLING 1.4.1 from the
command line (16 Nov 2026): the Mac listed it as a sound output and input, the screen looked right, and the
computer's sound came out through the effects. The same screen code ran in AISLING 1.4.1 on that FM-1: both screens looked right, and turning Screen while a full piece
played took the processor to its limit for a moment, with no dropout. In the simulator, FX-1's own tests and
AISLING's pass on 1.1. It has also gone on a newer FM-1 (the second flash chip, `0xB36014`) over AISLING 1.5 from the
command line (20 Nov 2026), and works there. AISLING 1.5 then went back over it: its saved pieces were as they were, byte for byte, and its
sound pack was still installed.

**1.2**, as a test build of the same code (27 Dec 2026), has gone on one FM-1 (the second flash chip) over an earlier test
build, from the command line: it runs with the new look, a Mac's sound played through it with no dropout, and its
settings carried over to the newer save format (see [Going back](#9-going-back-to-aisling)). A microphone through a USB
sound card works on it too, with one card. The release package itself then went on another FM-1 (the first flash chip) over
AISLING, from the command line (28 Dec 2026): a Mac's sound played through it for 12 seconds with no dropout.

**Not yet:**

- Other sound cards than the one, and how late a microphone's sound comes out.
- How late the sound comes out of the socket (the latency).
- A long session on the FM-1, and more than one kind of computer.
- A save in FX-1 on the FM-1, then AISLING reading it (the source says it takes FX-1's settings as the piece's).
- Installing over the stock V15.
- Installing from [the install page](https://aisling.stephen8n.com/fx1/install/) (it does what `tools/fm1_install.py`
  does, and is how AISLING is installed).

## 9. Going back to AISLING

Install AISLING over FX-1 as over any firmware: from Chrome or Edge with the
[web installer](https://aisling.stephen8n.com/install/), or with `tools/fm1_install.py` and a release package
(tried: AISLING 1.4 over FX-1 1.0, its saved pieces as they were). To go back to the stock firmware, see
[Back to stock](https://aisling.stephen8n.com/install/#stock).

**Saves.** 1.2 and 2.0 save in AISLING 1.11's format. An FX-1 before 1.2, or an AISLING before 1.11, can't read what they saved
and starts on its own recipes instead. To keep your pieces for an older version, back them up before putting FX-1 on
(`tools/fm1_link.py backup DIR`).
