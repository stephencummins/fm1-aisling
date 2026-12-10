# A real harp with the FM-1

Notes on playing an acoustic harp with AISLING and AISLING FX-1: what connects to what, and what has not been tried.
Nothing here has been tried with a harp yet.

## The one limit

The FM-1 has no analog input. AISLING FX-1 takes sound only from a computer, over USB (see [FX1.md](FX1.md)): its
3.5 mm socket is an output. So a microphone on the harp reaches FX-1's effects only through a computer:

```
harp → mic → audio interface → computer → "AISLING FX-1 FM-1" output → FM-1 (filter, echo, plate) → 3.5 mm out
```

On the computer, either put the mic on a track in your music software with its input monitored and that track's
output set to the FM-1, or (on a Mac) send the interface's input to the FM-1 with a router such as Loopback or
BlackHole. The computer needs two USB ports: the interface and the FM-1.

For a harp, start with Dry at 60 .. 80 and Reverb and Echo up: the tempo-synced echo sits well behind harp phrases.

## Without FX-1

Leave AISLING on the FM-1 and play the harp alongside it, unamplified, or mix a mic and the FM-1's 3.5 mm out in a
small mixer. AISLING's pieces are in D, G, A, E and B; a lever harp can usually reach D and G with its levers, but it
depends on the harp's tuning.

## Microphones

**Teenage Engineering EP-2350 FX MIC.** A handheld mic with its own effects (Echo, Spring, Pixie, Robot) and a 3.5 mm
line out ([Mixdown](https://mixdownmag.com.au/news/introducing-teenage-engineering-ep-2350-fx-mic/),
[Synth Anatomy](https://synthanatomy.com/2026/08/teenage-engineering-ep-2350-fx-mic-the-mic-with-built-in-sample-playback.html)).

- Without a computer: harp → FX MIC → line out → headphones, an amp or a mixer. Its Echo and Spring may be enough on
  their own.
- Into FX-1: FX MIC line out → interface line input (3.5 mm to 1/4" cable, the input on line or instrument) →
  computer → FM-1.
- Its USB-C port loads samples. Whether it also shows up on a computer as a USB microphone is not known: plug it in
  and look. If it does, it needs no interface.
- It is a vocal mic held close, so it hears the strings nearest it, not the whole harp.

## VOXBOX

[VOXBOX](https://aisling.stephen8n.com/voxbox/) (a Waveshare RP2350-PiZero and a 3.5" touch screen, the FM-1 on its
PIO-USB socket) carries MIDI, not sound: it paints and records the notes the FM-1 sends, works its controls, and puts
firmware on it. It has no audio input, and the FM-1's sound does not pass through it. So it can't bring a harp's sound
to FX-1 as it is, and the landscape paints only what the FM-1 plays: an acoustic harp sends it no notes.

What it could become (an idea, not tried): FX-1 is a standard USB audio device, and the box is already a USB host for
the FM-1. With an I2S audio ADC on the board's header (a mic preamp or line in), the box could stream the harp to the
FM-1 itself, with no computer:

```
harp → mic → ADC → VOXBOX (USB host, sending audio) → FM-1 running FX-1 → 3.5 mm out
```

The open questions: a USB audio host for the RP2350 (TinyUSB's host side has no audio class that we know of, so it
would be written), whether PIO-USB's full speed carries the stream beside the screen's drawing (44.1 kHz, 16-bit
stereo is about 176 bytes a millisecond, well under full speed's isochronous limit), and the 26-pin header: the touch
screen sits on it, so the ADC needs pins it leaves free.

## A cheap interface

Not a USB-C headphone dongle: its mic input is a mono headset input on a four-pole plug, and a line out such as the
FX MIC's overloads it. A one-input interface with a combo jack (XLR and 1/4") takes either a mic or a line:

- Behringer UMC22: named the cheapest decent one in a
  [budget roundup](https://musicradar.com/news/best-budget-audio-interfaces). Its USB socket (B or C) not checked; a
  cable to USB-C works either way.
- [Senal XU-2496-C](https://www.bhphotovideo.com/c/product/1754357-REG/senal_xu_2496_c_xlr_usb_barrel_interface.html/reviews):
  USB-C, about $80, but its input is mic level only, so not for the FX MIC's line out.
- Unbranded USB-C interfaces from about $65: read the reviews first.

Prices as found in December 2026.

## Not yet tried

- How late the sound comes back through the computer and FX-1 (FX-1's own latency is not yet measured).
- Feedback: a mic on the harp near a speaker playing the FM-1 will howl. Use headphones first, or a contact pickup
  on the soundboard instead of a mic.
