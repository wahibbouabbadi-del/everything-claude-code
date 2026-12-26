# Building in After Effects

Use After Effects for Thread edits, Strike type and any join marked "better in After Effects". Cut Witness edits in Premiere Pro or CapCut: they do not need it.

## Project set-up

1. Run `build_after_effects.jsx` from the timeline export: **File > Scripts > Run Script File**. Keep your clips in the same folder. It makes the comp, a layer per shot (or a grey placeholder), notes as layer markers, sound cues as comp markers, captions and push-ins.
2. The script was tested outside After Effects against a stand-in, not in the application itself. If it stops, build the comp by hand from `cutsheet.md` and tell the user.
3. Comp shutter angle 180. Turn on motion blur for moving layers.
4. Precompose each burst and each join. Name them by technique ID.

## Recipes by technique

| ID | Steps |
|---|---|
| J3 impact invert | Adjustment layer 1 to 2 frames long, **Effect > Channel > Invert**. |
| J5 white-out | Adjustment layer: Exposure 0 to +6 over 8 frames, cut beneath, back to 0 over 6. Add Glow for a softer edge. |
| J6 shape match | Parent both layers to one null at the shape's centre. Match scale and rotation at the join frame. Fade over 4 to 8 frames. For a true morph, animate a mask path between the two outlines. |
| J7 pose match | **Roto Brush** the figure, black solid beneath, animate Position for 6 frames, cut to the new pose with the figure at the same place. |
| J8, M4 dive | Set two scale keyframes, then **Animation > Keyframe Assistant > Exponential Scale**. Place the anchor point exactly on the target. |
| J9 rip cover | Paper or light-leak footage above, Screen or Multiply, time-remapped to two-frame steps. |
| J11 tile break | **Card Wipe**, or a grid of solids as a matte with random delays, 6 to 10 frames. |
| M2 creep | Scale expression: `s = value[0] * Math.pow(1.04, time - inPoint); [s, s]` |
| M6 radial smear | **CC Radial Fast Blur**, amount 0 to 80 to 0 over 6 frames. |
| M7 settle | Easy Ease, then pull the speed graph hard to the start. |
| M8 pixel stretch | **CC Scale Wipe**, or a 2-pixel mask scaled sideways. |
| M9 echo figure | Roto the figure, then **Echo**: 6 to 10 echoes, decay 0.7, small negative time. |
| T2 anchor word | One text layer. Keyframe Source Text with hold keyframes so position never changes. Fit long words with a scale expression (below). |
| T3 opposite fill | White text layer, blend mode **Difference**. |
| T4 behind the subject | Duplicate the footage, Roto Brush the person, text between the two. |
| T5 stretched word | Hold keyframes on Source Text adding a letter every 1 to 2 frames, Position easing in from the side. |
| T6 typeface shuffle | One layer per typeface, 2 frames each, matched by cap height. |
| T7 type-on | Text animator, Opacity 0, animate the range Start to the syllables. |
| T9 stage direction | Text animator with Character Offset randomised, falling to 0 over 4 to 6 frames. |
| C1 invert pulse | **Invert** on an adjustment layer, **Blend With Original** 100, 0, 100 over 12 frames, smooth keyframes. |
| C2 part invert | Invert on a duplicate limited by a mask or the figure's matte. |
| C3 false colour | **Colorama** with a heat palette, 2 to 4 frames. |
| C4 flat silhouette | Figure matte with **Fill**. Hold keyframes on the colour. |
| C8 mosaic roll | Stills in a precomp, 2 to 3 frames each, eyes on a guide. **Mosaic** from 60 blocks up to 200 across the run. |
| C9 film gate | Rounded-rectangle mask, slight position wiggle at 12 a second, a touch of blur at the edges. |

Techniques not listed are plain cuts, grading or sound. Do them in the main editor, before or after this step.

**Fit a word to 90% of the width without moving its centre** (on the Scale property, text centred):

```javascript
r = sourceRectAtTime(time, false);
limit = thisComp.width * 0.9;
k = Math.min(value[0], limit / r.width * 100);
[k, k]
```

**Lock the centre** (on the Anchor Point property):

```javascript
r = sourceRectAtTime(time, false);
[r.left + r.width / 2, r.top + r.height / 2]
```

## Sound

Mark the clock first. **Animation > Keyframe Assistant > Convert Audio to Keyframes** gives a volume curve you can read or link to scale. Finish the mix in Premiere Pro or an audio editor.

## Export

Render Queue to ProRes, or Media Encoder for H.264. Check flashes on the final file with the analyser.
