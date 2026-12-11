# SESH 1.9: a session test on hardware (with Stephen)

All three devices run the 1.9 candidate: FMa and FMb `351f9cf`, the Elite `smk37-sesh`. Backups of every device's
saves: `~/Documents/fm1-backups/2026-12-10-pre-1.9-candidate/`.

1. **Connect.** Reload sesh.stephen8n.com, Clear the stage, press Connect. Under "Which FM-1 is theirs?" all three
   should be recognised: "SMK-37 Elite", and the two FM-1s as "FM-1 ·" plus the last four digits of their unit ID
   (the same each visit, whichever socket). "Test" makes one play; "Name it" to call them FMa and FMb.
2. **Elite as a follower.** Seat Fawn on FMa as the lead, Eilish on the Elite and Jamie on FMb, both "their own".
   Press play on FMa. Tags read "their own bodhrán" / "their own fiddle"; both screens say SESH.
3. **Chords.** Let it run through a chord change: do Eilish and Jamie move with Fawn? (Listen too: Jamie's notes
   should fit the new chord.)
4. **The fiddle.** Is it soft enough now? Too dull?
5. **A jig.** Press "a jig (6/8)" under the tunes. Eilish should change to DUM-da-da within a bar. Back to a reel.
6. **The groove on the device alone.** On any FM-1, Sequence 2's ALGORITHM past Patch: Bodh Reel, then Bodh Jig.
   Without the page.
7. **A solo.** Jamie's FM-1 needs MIDI out on (GLO's Setup page, the second knob), or the page never hears his
   keys. Play Jamie's keys: his name tag turns gold, the lead's tune rests, and comes back two bars after.
8. **A tune change.** Call Burren, then Connemara. Everyone follows.
9. **Elite leading.** Clear the stage, seat the Elite as the lead with both FM-1s following, as earlier today.
10. **Volumes.** On a musician's card, the slider: Eilish quieter and louder.

Anything wrong: say which step.

**Result, 11 Dec 2026 (early hours): all ten steps passed** with Stephen on FMa, FMb and the Elite. Fixed during the run
(page, fm1-sesh): the Elite named in full and two FM-1s told apart by their unit ID (ae13ed8); the screen kept awake
while connected (b43ff67); each FM-1's input paired with its output by unit ID, not the browser's order (09697b2),
which is what stopped Jamie's solo turning his tag gold. Step 7 needs the follower's MIDI out on.
