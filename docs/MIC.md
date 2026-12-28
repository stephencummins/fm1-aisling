# A microphone in AISLING (test build)

`tools/build.py --mic` (or `sh tools/mini_build.sh --mic`) builds AISLING 1.12 with a microphone input: a voice, through a
USB sound card, over the piece and into its echo and plate. Without `--mic` the package is 1.12's, byte for byte.

1. The microphone's line out into the sound card's **input**; start with the microphone turned down.
2. The card and a charger into a USB-C charge splitter, the splitter into the FM-1 (it gives the card no power itself).
3. HOME three times from another page (twice from HOME's first): knob 3, **Mic**, to on. It reads Search, then **On** once
   sound arrives; No card if the thing on the port is not a sound card it can use; Loud! if the input is at its top.
4. Knob 4, **Level**. Listen on the FM-1's own headphone socket.

- The card: USB Audio Class 1, 16-bit, 44.1 or 48 kHz, mono or stereo, with an input.
- Mic is Off at every start and never saved, so the port is the computer's and installing works as usual. While it is on,
  the FM-1 is not on USB to a computer: no USB MIDI, clock or recording, and no SESH page.
- The grid's effects (Repeat, Tape stop...) act on the piece, not the voice; Wash, the echo and the plate take it.
- **Not yet run on an FM-1.** To find out there: a real card and splitter, the delay on the voice, the charger's noise, and
  the processor's load in the heavy pieces (Skellig, Kitakaze), which are near the top already.
