# Sound and Music

Sound decides rhythm, weight and trust. Lay it down before effects.

## Order of work

1. Voice, cleaned and cut into phrases with true gaps
2. Silences and drops, placed on purpose
3. Music bed, shaped to leave those gaps
4. Hits on the 3 to 6 moments that matter
5. Textures under joins
6. Room tone, so silence never sounds like a fault

## Layers and levels

Starting points for a mix that finishes near -14 LUFS with peaks no higher than -1 dBTP. Trust your ears after that.

| Layer | Level against the voice | Notes |
|---|---|---|
| Voice | Reference, near -14 LUFS alone | High-pass at 80 Hz, gentle compression, tame harsh s sounds |
| Music under voice | 14 to 20 dB lower | Witness sits at the low end |
| Music alone | 3 to 8 dB lower | Let it rise in the gaps, or let it vanish |
| Hits | Peak near the voice peak | Short. Clear the low end just before them. |
| Textures, clicks | 10 to 16 dB lower | Felt more than heard |
| Room tone | 30 to 40 dB lower | Fills cuts between takes |

## By register

**Witness.** Voice close and dry. One sustained instrument: piano, low strings, a pad. The bed dips or falls away in the gaps (S1). Add real sound from the shots: breath, shoes on gravel, metal. No whooshes.

**Strike.** Voice on top of a dense bed. Put a hit on only three or four words. Plan one underwater passage (S2) and one slam (S3). Small ticks may follow the images; the word always wins.

**Thread.** One low tone from first frame to last. Joins get clicks, tears, crackle or a reversed breath (S4). Holds get nothing but the tone, then a late note (S5). For a loop, end on the tone that starts it.

## Choosing music

Describe it by job, not by title:

```text
Tempo:        [70 to 80, or 140 felt as 70]
Bed:          [one sustained low instrument]
Shape:        [flat until 0:14, new layer at 0:17, stops at 0:21]
Must have:    [a clean gap or stop we can cut to]
Must not:     [vocals, busy drums under the voice]
Search words: [sparse piano, ambient drone, cinematic pulse]
```

Pick tracks whose structure already has your turn in it. It is easier to move a cut than to fake a drop. Confirm the licence covers the platform and paid use.

## Syncing

- **Phrase clock:** place the picture cut 0 to 4 frames after the first sound of the phrase. Music only supports.
- **Word clock:** place the word on the vowel, not on the breath or soft consonant before it. Stay within 0.1s.
- **Pulse clock:** cut on the attack, or one frame before. A late picture feels like an error; a slightly early one feels sharp.
- Hit every downbeat and it becomes a slideshow. Hit two, skip one, hold through the next.
- At 24 fps, one beat lasts 1440 divided by the tempo in frames: 72 BPM is 20 frames, 90 is 16, 120 is 12.

## Designed moments

**The underwater drop (S2 and S3).** Over 4 frames, roll off everything above about 450 Hz. Hold one image for 1 to 1.5s. Bring everything back in a single frame, on a hit and a new image. Use it once.

If the app has no filter you can automate, render the music with FFmpeg and import it. The times are the start and end of the effect:

```bash
ffmpeg -i music.wav -af "lowpass=f=450:enable='between(t,14.8,16.6)',lowpass=f=450:enable='between(t,14.8,16.6)'" music_drop.wav
```

The filter switches on and off instantly, which suits the slam. If the entry clicks, crossfade 4 frames between the original and this version.

**The gap that pulls.** After the first line, remove everything for about a second and hold the shot. The viewer fills it.

**Breath before the turn.** Cut all sound 8 to 12 frames before the biggest change. It makes the change feel twice as large at the same level.

**The late note.** In a long hold, bring in a new low tone about two thirds of the way through, together with one small visual change.

## Sound for each technique

| Technique | Sound |
|---|---|
| J1 phrase cut | None. The voice is the sound. |
| J2 light switch | A real switch click, or the room hum stopping |
| J3 impact invert | One short low hit, 4 to 6 frames |
| J4 black breath | True silence |
| J5 white-out | Rising air, cut off before white |
| J6 shape match | One texture shared by both scenes |
| J8 dive | Rising tone that stops dead on arrival |
| J9 rip cover | Paper or tape sound, one per pair |
| M5 speed ramp | Pitch follows the speed |
| T2 anchor word | Hits on key words only |
| T7 type-on | Soft key ticks |
| C1 invert pulse | A click at the negative peak |

Two rules keep it from sounding cheap: no whoosh on a hard cut, and never use the same effect twice in ten seconds.
