# Studying a Reference

The goal is to learn how it thinks, so the user can make something that is theirs.

## 1. Measure

```bash
python3 scripts/analyze_reference.py video.mp4 --out study/
python3 scripts/analyze_reference.py video.mp4 --out study/ --burst 5.0-6.5   # closer look, every 2nd frame
```

Needs ffmpeg and numpy. Pillow adds timecodes to the sheets, opencv-python adds camera measurements.

You get density per second, image life, holds, camera drift inside holds, colour arc, loudness, muffled and silent passages, sync and flash risk, plus contact sheets.

**Read the numbers with care**

- The cut finder counts any sudden change of picture, including a light going off. Soft blends will be missed. Confirm on the sheets.
- The sync score compares changes with audio attacks and with chance. If it is not above chance, say the link is unproven. In very dense edits the test means nothing, and the report says so.
- Matching loudness across downloads usually reflects the platform, not the editor.
- If tools are missing or there is no file, work from the user's description or screenshots and say the analysis is limited.

## 2. Look

Open the overview sheet, then every burst sheet. For each section answer:

1. What stays still?
2. What makes the picture change: phrase, word, pulse, or movement in the shot?
3. How does each image hand over to the next?
4. Which image answers which word, and at what distance (direct, consequence, contrast)?
5. Where is the stillest second, and where is the busiest?
6. What happens between 70 and 90%?
7. What does the last frame have in common with the first?

## 3. Listen

Get a transcript if there is speech, with word times if possible. Note where the music leaves, where the highs vanish, which words get a hit, and whether the picture leads or follows the voice.

If you cannot hear or transcribe the audio, say so and rely on the measurements.

## 4. Write the study

```markdown
## [Reference]: one-line identity

Clock:            phrase / word / pulse, with evidence
Anchor:           what stays, and exactly where
Density row:      changes per second
Longest hold:     where, how long, what happens inside
Joins:            the two or three it relies on, with timecodes
Image logic:      three examples of word to picture
Type:             role, size, position, timing
Colour:           strategy and arc
Sound:            bed, drops, hits
Turn:             timecode and percentage
Ending:           how it lets go
Signature:        the one device people remember
Why it works:     two sentences
Closest register: Witness, Strike, Thread, or a mix

Measured: ...
Inferred: ...
```

## 5. Turn it into direction

| Keep from the reference | Replace with the user's own |
|---|---|
| Clock and density shape | Words, footage, story |
| Kind of join | The actual shape or object |
| Role of type | Typeface, wording |
| Place of the turn | What turns |
| Colour strategy | Palette |

Then change at least four of the six surface choices in `registers.md`. If the result would make the original maker say "that is my video", go further.

**Several references:** study each one alone, then fill one table with a row per law. Take the clock from one only. Decide which is home and which is guest. Conflicts are useful: they show where the contrast in the new edit can come from.

**If a reference fits none of the three registers,** describe it on its own terms with the same questions. Do not force it.
