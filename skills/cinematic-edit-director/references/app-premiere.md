# Building in Premiere Pro

Effects were moved between folders in versions 26 and 27, so search by name in the Effects panel instead of browsing. Invert, for example, sits under different categories in different versions.

## Project set-up

1. Export from the timeline tool. **File > Import** `timeline.edl` for a rough cut on one video track, then relink the clips. Premiere accepts CMX3600 EDLs. An EDL carries cuts and simple speed changes only: no effects, no scaling.
2. Import `captions.srt` into the Project panel and drag it to the sequence. If it will not import, save it again as plain UTF-8 text.
3. Sequence settings: 24 or 30 fps, final frame size. Turn on Linked Selection only when you need it.
4. Tracks: V1 picture, V2 overlays, V3 adjustment layers, V4 type. A1 voice, A2 room, A3 music, A4 hits, A5 textures.
5. Press **M** on every phrase start, key word and drop before cutting.

Useful keys: Q and W trim to the playhead, Ctrl or Cmd+K splits, Shift+arrow moves 5 frames, Alt or Option+arrow nudges a clip.

## Recipes by technique

| ID | Steps |
|---|---|
| J1 phrase cut | Put the playhead on the phrase marker, move right 2 to 4 frames, press Q or W. For J13, unlink and roll the audio 6 to 18 frames early. |
| J2 light switch | Lumetri on an adjustment layer: keyframe exposure down about 3 stops over 3 frames. Mask out the lamp or window. |
| J3 impact invert | Adjustment layer of 1 to 2 frames with **Invert**. |
| J5 white-out | Lumetri exposure to maximum over 8 frames, or a white matte with opacity keyframes, 8 up and 6 down. |
| J6 shape match | Stack the clips, lower the top one to 50%, align in Effect Controls, restore opacity, then a 4 to 8 frame opacity ramp. |
| J7 pose match | Mask the figure on a duplicate, black matte beneath, 6 frames, animate Position. |
| J8, M4 dive | Use the **Transform** effect, not Motion. Untick the composition shutter option and set the shutter angle to 180. Scale 100, 112, 400. Ease in on the last keyframe and pull the velocity graph steep at the end. |
| J4 black breath | Lift 2 to 6 frames and leave the gap. |
| J9 rip cover | Paper or light-leak clip above, Screen or Multiply, cut into 2-frame pieces. |
| J10 panel wipe | Colour matte with position keyframes, 1 to 3 frames. |
| J11 tile break | Better in After Effects. Quick version: nested grid of **Crop** copies switched off over 6 to 10 frames. |
| M2 creep | Motion > Scale: +3 to 5% for each second, linear. |
| M5 speed ramp | Right-click the clip, **Show Clip Keyframes > Time Remapping > Speed**. Split a speed keyframe apart to make the ramp, bend the handle. |
| M6 radial smear | Search for a zoom or radial blur, 3 to 6 frames on an adjustment layer. Otherwise send it to After Effects. |
| M7 settle | Position and scale keyframes, Ease In on the last one, velocity handle pulled long. |
| M8 pixel stretch | Duplicate, **Crop** to a thin column, then scale width very large with Uniform Scale off. |
| T1 whisper | Set one track style for captions: centre aligned, centre position, no background. |
| T2 anchor word | One graphic with centred text and the anchor point at its centre. Copy it for each word. |
| T3 opposite fill | White text, **Opacity > Blend Mode > Difference**. |
| T4 behind the subject | Clip, text above, masked copy of the clip on top. Track the mask. |
| T5, T6, T7, T9 | Cut one graphic into 1 to 4 frame pieces and change the text or typeface in each. More than two such words: use After Effects. |
| C1 invert pulse | **Invert** on an adjustment layer. Keyframe **Blend With Original** 100, 0, 100 over 12 frames. |
| C2 part invert | Same effect with a mask around the figure. |
| C3 false colour | Lumetri curves pushed hard, or a gradient-style effect, 2 to 4 frames. |
| C4 flat silhouette | Mask the figure on a duplicate, then Lumetri with zero saturation and exposure at minimum. For a colour, use After Effects. |
| C5 single accent | Lumetri HSL Secondary: select the accent, invert the key, drop saturation to about 10. |
| C6 arc | One adjustment layer per section, dissolve them over 12 to 24 frames. |
| C7 near-black | Lumetri: exposure down, black point of the curve lifted slightly, shadows wheel a touch to blue. |
| C8 mosaic roll | Stills at 2 to 3 frames each in a nest, eyes on a guide. Add **Mosaic** if faces should stay anonymous. |
| C9 film gate | Rounded rectangle opacity mask, black behind. |

Techniques not listed (J12, J13, M1, M3, M9, T8) are choices about footage or timing, or belong in After Effects.

## Sound

- S1: Essential Sound, tag the voice as Dialogue and the bed as Music, turn on ducking, then correct the keyframes by hand so the gaps go truly quiet.
- S2: put **Lowpass** on the music, keyframe the cutoff from 20,000 Hz to 450 Hz over 4 frames and back in one frame.
- S6: cut the clip and leave a gap.
- Measure with the Loudness Meter. Aim for -14 LUFS integrated and -1 dBTP.

## Export

H.264, sequence frame size and rate, high bitrate (15 to 25 Mbps for 1080 by 1920), AAC 320. Run the analyser on the file.
