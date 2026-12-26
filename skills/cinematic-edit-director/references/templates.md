# Templates

- [Edit Direction Pack](#edit-direction-pack)
- [Timeline JSON](#timeline-json)
- [Shot list, when footage does not exist yet](#shot-list-when-footage-does-not-exist-yet)

## Edit Direction Pack

Each section stands alone, so the user can replace one without breaking the others. Leave out what was not asked for.

```markdown
# [Title]: edit direction

**Format:** [ratio, length, fps, platform]
**Made from:** [footage, script or concept, plus references]
**Assumptions:** [what you decided for them]

## 1. Intent and concept
From [feeling] to [feeling], because [belief].
Concept in two or three sentences: what we see, what it means, what nobody expects.

## 2. Style decision
Home register, guest register and where it enters, clock, anchor, thread, signature device.
One line on why this fits the material.
The six surface choices: motif, accent, type voice, signature, hook type, ending.

## 3. Hook
Recommended hook, frame by frame for the first 3 seconds.
Two alternatives in one line each, different in kind.

## 4. Structure
| Time | Part | Job | Changes per second |
Name the hold, the turn (time and percentage) and the release.

## 5. Timeline
| Shot | In | Out | Frames | Picture | Motion | Join in | Technique | Sound |
For Strike bursts, list the images in order.

## 6. Sound and music
Voice treatment, music brief, silences and drops with times, hits, textures, mix target.

## 7. Type and colour
Type: face, size as % of height, position, timing rule.
Colour: strategy, blacks, accent, arc by section.

## 8. Build steps
Numbered steps for the chosen app, by technique ID.

## 9. Checks and export
Flash count, caption speed, safe areas, licences and consent, export settings.
What to test first if it underperforms.
```

## Timeline JSON

Times are in seconds from the start of the edit. The tool rounds them to frames.

```json
{
  "title": "Ovens On",
  "width": 1080, "height": 1920, "fps": 24, "duration": 24.0,
  "register": { "home": "witness", "guest": "thread" },
  "clock": "phrase",
  "anchor": "Caption at exact centre",
  "shots": [
    {
      "id": "S01", "start": 0.0, "end": 2.0,
      "picture": "Match struck in the dark",
      "source": "clip_014.mp4", "in": 3.2, "speed": 0.5,
      "motion": "locked", "push_pct_per_s": 0,
      "join": "cut", "techniques": ["M1", "T1"],
      "sound": "match strike", "events_at": [0.25]
    },
    {
      "id": "S02", "start": 2.0, "end": 3.0,
      "picture": "Burst of loaves, centred, similar brightness",
      "burst": { "every_frames": 3, "flashes": false, "images": ["loaf 1", "loaf 2"] }
    }
  ],
  "captions": [
    { "text": "Four in the morning", "start": 0.25, "end": 1.4, "height_pct": 2.2, "y_pct": 50, "style": "whisper" }
  ],
  "audio": [
    { "layer": "silence", "start": 1.4, "end": 2.0, "cue": "room tone only" }
  ]
}
```

| Field | Needed | Meaning |
|---|---|---|
| `title`, `width`, `height`, `fps`, `duration`, `shots` | yes | Basics |
| `register.home`, `register.guest` | home | `witness`, `strike` or `thread` |
| `clock` | yes | `phrase`, `word` or `pulse`, for the home register |
| `anchor` | advised | What stays still, and where |
| shot `start`, `end`, `picture` | yes | Shots must touch: no gaps, no overlaps |
| shot `source`, `in`, `speed` | with footage | File name, start point in the file, 1.0 is normal speed |
| shot `join` | no | How this shot begins: `cut`, `shape match`, `white-out` and so on |
| shot `techniques` | no | IDs from `techniques.md` |
| shot `push_pct_per_s` | no | Slow zoom, used by the After Effects export |
| shot `events_at` | no | Seconds after the shot starts when something happens inside it |
| shot `flashes_at` | no | Seconds after the shot starts for each full-screen flash |
| shot `burst` | no | `every_frames`, `images`, and `flashes: true` if brightness jumps between images |
| `captions` | no | Text with times. `height_pct` and `y_pct` set size and position |
| `audio` | advised | `layer` is `voice`, `music`, `hit`, `texture`, `silence` or `drop` |

The checker treats errors as blocking and warnings as questions. Overrule a warning when you have a reason, and give the reason in the pack.

## Shot list, when footage does not exist yet

```markdown
| Shot | Picture | Size | Move | Light | Lasts in edit | Film at least | Must match |
|---|---|---|---|---|---|---|---|
| S08 | Father's hands folding dough | Close, from above | Locked | Oven only | 2.8s | 12s | S09: same angle, same hand position |
```

- Film matching pairs one after the other, with the first one on screen as a guide.
- Film everything planned for slow motion at 50 or 60 fps or higher.
- Film each location's silence for 20 seconds.
- Mark each shot film, archive, stock or generated. Tell viewers when an image that could be taken for real is generated.
