# A microphone in AISLING

From 1.13, the FM-1's AISLING has a microphone input: a voice, through a USB sound card, over the piece and into its echo and
plate. `tools/build.py --no-mic` leaves it out. The SMK-37 has no microphone input.

1. The microphone's line out into the sound card's **input**; start with the microphone turned down.
2. The card and a charger into a USB-C charge splitter, the splitter into the FM-1 (it gives the card no power itself).
3. HOME three times from another page (twice from HOME's first): knob 3, **Mic**, to on. It reads Search, then **On** once
   sound arrives; No card if the thing on the port is not a sound card it can use; Loud! if the input is at its top.
4. Knob 4, **Level**. Listen on the FM-1's own headphone socket.

- The card: USB Audio Class 1, 16-bit, 44.1 or 48 kHz, mono or stereo, with an input.
- Mic is Off at every start and never saved, so the port is the computer's and installing works as usual. While it is on,
  the FM-1 is not on USB to a computer: no USB MIDI, clock or recording, and no SESH page.
- The grid's effects (Repeat, Tape stop...) act on the piece, not the voice; Wash, the echo and the plate take it.
- Works on an FM-1 with one sound card, a charge splitter and a charger, with no crackles (28 Dec 2026). Not known: other
  cards, and the delay on the voice, which has not been measured.
