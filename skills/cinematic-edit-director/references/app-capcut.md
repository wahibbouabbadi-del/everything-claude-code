# Building in CapCut (desktop)

Menu names change between versions, regions and plans. Items marked * were found in CapCut's own help or resource pages in late 2026. For anything else, use the search box in the panel, and tell the user when a label may differ. Never claim a feature exists if you are unsure: give the fallback.

Desktop is assumed. The phone app can do most of this, but CapCut's help says it cannot import SRT files.

## Project set-up

1. New project. Set the ratio (9:16, 1:1 or 16:9), 24 or 30 fps, before importing.
2. Track order from the bottom: main video, overlays, adjustment layer, text, voice, music, effects.
3. Import `captions.srt`: **Captions > Add captions > Import file***. Play the first and last caption to check timing.
4. Right-click the music and choose **Auto mark beats***. Treat the marks as suggestions; voice phrases still win in Witness.
5. Zoom the timeline until single frames are visible. Step with the arrow keys.

Work in this order: voice, cuts, sound drops, type, moves, effects, colour. Set speed changes before fine cutting, because they shift everything after them.

## Recipes by technique

| ID | Steps |
|---|---|
| J1 phrase cut | Find the start of the phrase on the waveform. Move 2 to 4 frames right. Split the picture there. |
| J2 light switch | Split at the moment. On the second part lower brightness and shadows, keep highlights. Keyframe the change over 3 frames. |
| J3 impact invert | Split off 1 to 2 frames at the hit. Put the inverted copy there (see below). |
| J4 black breath | Leave a gap of 2 to 6 frames on the main track, or insert a black clip. |
| J5 white-out | Put a white clip above. Keyframe opacity 0 to 100% over 8 frames, cut the picture beneath, then back to 0 over 6. |
| J6 shape match | Put the second clip on the overlay track at 50% opacity. Scale and move until the shapes sit on each other. Return to 100% and add a 4 to 8 frame opacity fade. |
| J7 pose match | Duplicate the clip, remove its background, put black beneath for 6 frames. Keyframe the figure's position. Cut to the matching pose. |
| J8, M4 dive | Scale keyframes: 100% at the start, 112% two thirds in, 400% or more at the end. Set the last interval to a curve that accelerates. Cut at the largest scale. |
| J10 panel wipe | Colour clip on the overlay track, position keyframes 1 to 3 frames apart. |
| M2 creep | Two scale keyframes: 100% at the start, plus 4% for each second at the end. Straight curve. |
| M5 speed ramp | **Speed > Curve > Custom***. Drag points; the graph runs from 0.1x to 10x. |
| M7 settle | Keyframe position and scale. Open the keyframe graph, **Preset curves > Ease out***, or shape it with **Free curve***. |
| T1 whisper | Style one caption, then apply to all. No animation, no background, no stroke. |
| T2 anchor word | One text clip per word, copied from the first so the centre never moves. Change only the word and the size. |
| T4 behind the subject | Three layers: clip, text, then a copy of the clip with the background removed*. |
| T6 typeface shuffle | Duplicate the text clip every 2 to 3 frames, change the font, match the height by eye. |
| J9 rip cover | Paper or light-leak footage on the overlay track, blend Screen or Multiply, cut into 2-frame pieces. |
| J11 tile break | Stack 6 to 12 rectangle-masked* copies of the new clip, each starting 1 frame later. If that is too slow, use J10. |
| M6 radial smear | Search effects for a zoom or radial blur, trim to 3 to 6 frames. Fallback: a fast scale move from 100 to 130%. |
| M8 pixel stretch | Mask* a thin column of a duplicate, then stretch its width as far as it goes. |
| M9 echo figure | Remove the background* on 3 to 5 duplicates, each 2 frames later and more transparent. |
| T5 stretched word, T7 type-on | Duplicate the text clip and add one letter to each copy, 1 to 4 frames each. Left-align T7 so it does not jump. |
| T9 stage direction | Three copies with random letters, 2 frames each, then the real line for 20 frames or more. |
| C2 part invert | Inverted copy above the original, limited with a mask* or background removal. |
| C3 false colour | Search effects or filters for a heat or thermal look, 2 to 4 frames. |
| C4 flat silhouette | Remove the background*, then drop brightness to zero for black. For a colour, place a colour clip below and use the figure as a dark shape on it. |
| C5 single accent | Lower overall saturation, then raise one hue in the HSL panel. |
| C6 arc | One adjustment layer per section, temperature moving from cool to warm. |
| C7 near-black | Lower exposure and highlights, lift the black point slightly, push shadows a little to blue. |
| C9 film gate | Rounded rectangle mask* on the clip, black behind it. |
| C8 mosaic roll | Line up stills in a compound clip*, each 2 to 3 frames, eyes on the same guide. |

Techniques not listed (J12, J13, M1, M3, T8 and the sound set) are choices about footage, timing or audio, and need no special tool.

**Compound clips*** (select, right-click, **Create compound clip**) let you treat a burst as one block.

## Inverted footage and opposite type

Look for a "negative" or "invert" effect or filter first. We could not confirm its name in every version. This always works:

**1. Make an inverted copy outside CapCut**

```bash
ffmpeg -i clip.mp4 -vf negate -c:a copy clip_inverted.mp4
```

- J3: place 1 to 2 frames of it on the hit.
- C1: put it above the original and keyframe opacity 0, 100, 0 over 12 frames. The middle passes through grey by itself.

**2. Opposite type (T3).** If the blend menu (**Video > Basic > Blend**) offers Difference, put white text above the clip and choose it. If it does not:

1. Compound A: the inverted copy, with white text on a black background above it, blend **Multiply**.
2. Compound B: the original, with black text on a white background above it, blend **Multiply**.
3. Put A above B and set A to **Screen**.

This gives the same picture as Difference with white text, apart from the soft edge pixels.

## Sound

- S1: volume keyframes on the music, down over 4 frames after each phrase, back up before the next.
- S2: if no filter can be automated, make the drop with the FFmpeg line in `sound-music.md` and swap the file.
- S6: split and delete. Do not only lower the volume.

## Export

1080 by 1920 (or the matching size), same frame rate as the project, H.264, recommended bitrate or higher. Turn off any end card the app adds. Then run the analyser on the exported file.
