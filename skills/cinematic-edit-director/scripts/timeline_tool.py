#!/usr/bin/env python3
"""Check an edit timeline and export it for editing apps.

Usage:
  python3 timeline_tool.py check  timeline.json
  python3 timeline_tool.py export timeline.json --out DIR

check   finds gaps, overlaps, weak hooks, missing holds, flash risk, captions that
        are too fast, and choices that repeat too often.
export  writes cutsheet.md, captions.srt, timeline.edl (Premiere Pro, Resolve)
        and build_after_effects.jsx.

Standard library only. The JSON format is described in references/templates.md.
"""
import argparse
import json
import sys
from pathlib import Path

REGISTERS = {"witness", "strike", "thread"}
CLOCKS = {"phrase", "word", "pulse"}
PLAIN_JOINS = {"cut", "hard cut", "phrase cut"}


def load(path):
    try:
        t = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Cannot read {path}: {e}")
    missing = [k for k in ("title", "fps", "width", "height", "duration", "shots") if k not in t]
    if missing:
        sys.exit(f"Timeline is missing: {', '.join(missing)}")
    if not t["shots"]:
        sys.exit("Timeline has no shots.")
    for i, s in enumerate(t["shots"], 1):
        s.setdefault("id", f"S{i:02d}")
        for k in ("start", "end", "picture"):
            if k not in s:
                sys.exit(f"Shot {s['id']} is missing '{k}'.")
    return t


def fr(seconds, fps):
    return int(round(seconds * fps))


def tc(frame, fps):
    base = int(round(fps))
    s, f = divmod(int(frame), base)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{f:02d}"


def shot_changes(s, fps):
    """Frames at which the picture is replaced inside this shot, first frame included."""
    a, b = fr(s["start"], fps), fr(s["end"], fps)
    burst = s.get("burst")
    return list(range(a, b, max(1, int(burst["every_frames"])))) if burst else [a]


def flash_events(t):
    """Start times of full-screen flashes. A burst with flashes: true flips light and dark on each change."""
    fps, out = t["fps"], []
    for s in t["shots"]:
        out += [s["start"] + x for x in s.get("flashes_at", [])]
        if (s.get("burst") or {}).get("flashes"):
            out += [f / fps for f in shot_changes(s, fps)[::2]]
    return sorted(out)


def check(t):
    fps, shots = t["fps"], sorted(t["shots"], key=lambda s: s["start"])
    err, warn, info = [], [], []
    reg = t.get("register", {})
    if reg.get("home") not in REGISTERS:
        err.append("register.home must be witness, strike or thread.")
    if reg.get("guest") not in REGISTERS | {None}:
        err.append("register.guest must be witness, strike, thread or left out.")
    if t.get("clock") not in CLOCKS:
        err.append("clock must be phrase, word or pulse. One clock per edit.")
    if not t.get("anchor"):
        warn.append("No anchor named. Say what stays in place while everything else changes.")

    end = fr(t["duration"], fps)
    if fr(shots[0]["start"], fps) != 0:
        err.append(f"First shot starts at {shots[0]['start']}s, not 0.")
    for a, b in zip(shots, shots[1:]):
        gap = fr(b["start"], fps) - fr(a["end"], fps)
        if gap:
            err.append(f"{a['id']} to {b['id']}: {abs(gap)} frame {'gap' if gap > 0 else 'overlap'}.")
    if fr(shots[-1]["end"], fps) != end:
        err.append(f"Last shot ends at {shots[-1]['end']}s but duration is {t['duration']}s.")
    for s in shots:
        if fr(s["end"], fps) <= fr(s["start"], fps):
            err.append(f"{s['id']} has no length.")
        if s.get("source") and "in" not in s:
            err.append(f"{s['id']} has a source but no 'in' time.")

    # Hook: something must happen inside the first 0.8 seconds.
    caps = sorted(t.get("captions", []), key=lambda c: c["start"])
    firsts = [c["start"] for c in caps[:1]] + [s["start"] for s in shots[1:2]] + [s["start"] + x for s in shots[:1] for x in s.get("events_at", [])]
    firsts += [shots[0]["start"] + shots[0]["burst"]["every_frames"] / fps] if shots[0].get("burst") else []
    first = min(firsts, default=t["duration"])
    if first > 0.8:
        warn.append(f"First event lands at {first:.2f}s. Aim for 0.8s or sooner: a word, a cut, a sound or a move.")

    lens = [(s["end"] - s["start"], s) for s in shots if not s.get("burst")]
    ch = [f for s in shots for f in shot_changes(s, fps)][1:]
    dens = [sum(1 for f in ch if k * fps <= f < (k + 1) * fps) for k in range(-(-end // int(round(fps))))]
    hold, hs = max(((l, s) for l, s in lens), key=lambda x: x[0], default=(0, None))
    info.append("Changes per second: " + " ".join(map(str, dens)))
    if hs:
        info.append(f"Longest hold: {hs['id']}, {hold:.2f}s at {hs['start']:.2f}s.")
    if max(dens) >= 5 and hold < 1.0:
        warn.append("Fast passage but no hold of 1s or more. Without a rest the speed stops reading as speed.")
    if reg.get("home") == "witness" and lens:
        short = [s["id"] for l, s in lens if l < 0.8]
        if len(short) > len(lens) / 4:
            warn.append(f"Witness edit with many shots under 0.8s ({', '.join(short)}). Pick another home register or slow down.")
    plain = [round(l, 1) for l, _ in lens]
    if len(plain) >= 6 and max(plain) - min(plain) < 0.5:
        warn.append("Shot lengths are nearly equal. Vary them so the rhythm breathes.")

    joins = [s.get("join", "cut") for s in shots[1:]]
    for j in sorted(set(joins) - PLAIN_JOINS):
        if joins.count(j) > max(3, len(joins) * 0.4):
            warn.append(f"Join '{j}' is used {joins.count(j)} times. A device repeated that often turns into a template.")
    quiet = [a for a in t.get("audio", []) if a.get("layer") in ("silence", "drop")]
    if not quiet:
        warn.append("No silence or drop planned in the audio. Plan at least one.")

    fl = flash_events(t)
    worst = max((sum(1 for x in fl if s <= x < s + 1) for s in fl), default=0)
    if worst > 3:
        err.append(f"Flash risk: {worst} full-screen flashes inside one second. The limit is 3. Use a strobe-safe version (references/techniques.md).")
    elif fl:
        info.append(f"Full-screen flashes: {len(fl)}, never more than {worst} in one second.")

    for c in caps:
        d = c["end"] - c["start"]
        if d <= 0:
            err.append(f"Caption '{c['text']}' has no length.")
        elif len(c["text"]) / d > 20:
            warn.append(f"Caption '{c['text']}' runs at {len(c['text']) / d:.0f} characters a second. Keep it to 20 or fewer.")
        if c["end"] > t["duration"] + 0.02:
            err.append(f"Caption '{c['text']}' ends after the video.")
    for a, b in zip(caps, caps[1:]):
        if b["start"] < a["end"] - 0.001:
            err.append(f"Captions '{a['text']}' and '{b['text']}' overlap.")
    return err, warn, info


def cutsheet(t):
    fps = t["fps"]
    reg = t.get("register", {})
    cell = lambda x: str(x).replace("|", "/").replace("\n", " ")
    out = [f"# Cut sheet: {t['title']}", "",
           f"{t['width']}x{t['height']}, {fps} fps, {t['duration']}s. Home register: {reg.get('home')}. Guest: {reg.get('guest') or 'none'}. Clock: {t.get('clock')}.", "",
           f"Anchor: {t.get('anchor', 'not set')}", "",
           "| Shot | In | Out | Frames | Picture | Motion | Join in | Technique | Sound |", "|---|---|---|---|---|---|---|---|---|"]
    for s in sorted(t["shots"], key=lambda s: s["start"]):
        a, b = fr(s["start"], fps), fr(s["end"], fps)
        pic = s["picture"] + (f" (new image every {s['burst']['every_frames']} frames)" if s.get("burst") else "")
        out.append("| " + " | ".join(cell(x) for x in (s["id"], tc(a, fps), tc(b, fps), b - a, pic, s.get("motion", ""), s.get("join", "cut"),
                                                     ", ".join(s.get("techniques", [])), s.get("sound", ""))) + " |")
    if t.get("captions"):
        out += ["", "| Text | In | Out | Style |", "|---|---|---|---|"]
        out += [f"| {cell(c['text'])} | {tc(fr(c['start'], fps), fps)} | {tc(fr(c['end'], fps), fps)} | {cell(c.get('style', ''))} |" for c in t["captions"]]
    if t.get("audio"):
        out += ["", "| Audio layer | In | Out | Cue |", "|---|---|---|---|"]
        out += [f"| {a['layer']} | {tc(fr(a['start'], fps), fps)} | {tc(fr(a['end'], fps), fps)} | {cell(a.get('cue', ''))} |" for a in t["audio"]]
    return "\n".join(out) + "\n"


def srt(t):
    def stamp(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    caps = sorted(t.get("captions", []), key=lambda c: c["start"])
    return "\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(caps, 1))


def edl(t):
    fps = t["fps"]
    out = [f"TITLE: {t['title'].upper()[:60]}", "FCM: NON-DROP FRAME", ""]
    for i, s in enumerate(sorted(t["shots"], key=lambda s: s["start"]), 1):
        a, b, speed = fr(s["start"], fps), fr(s["end"], fps), s.get("speed", 1.0)
        si = fr(s.get("in", 0), fps)
        so = si + max(1, int(round((b - a) * speed)))
        out.append(f"{i:03d}  {'AX' if s.get('source') else 'BL':<8} V     C        {tc(si, fps)} {tc(so, fps)} {tc(a, fps)} {tc(b, fps)}")
        if s.get("source"):
            out.append(f"* FROM CLIP NAME: {Path(s['source']).name}")
        if s.get("source") and speed != 1.0:
            out.append(f"M2   AX       {fps * speed:05.1f}                {tc(si, fps)}")
        out.append(f"* COMMENT: {s['id']} {s['picture']}"[:120])
    return "\n".join(out) + "\n"


JSX = r"""// Built by timeline_tool.py. In After Effects: File > Scripts > Run Script File.
// Makes a comp with one layer per shot, markers, captions and push-ins.
// Put your source clips next to this file, or replace the grey placeholders.
(function () {
    var T = __DATA__;
    var here = new File($.fileName).parent;
    app.beginUndoGroup("Build " + T.title);
    var comp = app.project.items.addComp(T.title, T.width, T.height, 1, T.duration, T.fps);
    var i, s, layer, f, item, sc, k, fitScale;
    for (i = 0; i < T.shots.length; i++) {
        s = T.shots[i];
        layer = null;
        if (s.source) {
            f = new File(here.fsName + "/" + s.source);
            if (f.exists) {
                item = app.project.importFile(new ImportOptions(f));
                layer = comp.layers.add(item);
                layer.stretch = 100 / s.speed;
                layer.startTime = s.start - s.srcIn / s.speed;
                fitScale = Math.max(T.width / item.width, T.height / item.height) * 100;
                layer.property("Transform").property("Scale").setValue([fitScale, fitScale]);
            }
        }
        if (!layer) {
            k = 0.12 + 0.08 * (i % 3);
            layer = comp.layers.addSolid([k, k, k], s.id, T.width, T.height, 1, T.duration);
        }
        layer.name = s.id + " " + s.picture;
        layer.inPoint = s.start;
        layer.outPoint = s.end;
        layer.motionBlur = true;
        layer.property("Marker").setValueAtTime(s.start, new MarkerValue(s.note));
        if (s.pushPctPerS) {
            sc = layer.property("Transform").property("Scale");
            var from = sc.value[0], to = from * Math.pow(1 + s.pushPctPerS / 100, s.end - s.start);
            if (to < from) { from = from * from / to; to = sc.value[0]; }
            sc.setValueAtTime(s.start, [from, from]);
            sc.setValueAtTime(s.end, [to, to]);
        }
    }
    for (i = 0; i < T.captions.length; i++) {
        s = T.captions[i];
        layer = comp.layers.addText(s.text);
        layer.inPoint = s.start;
        layer.outPoint = s.end;
        var src = layer.property("Source Text"), doc = src.value;
        doc.fontSize = Math.round(T.height * (s.heightPct || 2.2) / 100 / 0.7);
        doc.fillColor = [1, 1, 1];
        doc.justification = ParagraphJustification.CENTER_JUSTIFY;
        src.setValue(doc);
        layer.property("Transform").property("Position").setValue([T.width / 2, T.height * (s.yPct || 50) / 100]);
    }
    for (i = 0; i < T.audio.length; i++) {
        s = T.audio[i];
        comp.markerProperty.setValueAtTime(s.start, new MarkerValue(s.layer.toUpperCase() + ": " + s.cue));
    }
    comp.motionBlur = true;
    comp.openInViewer();
    app.endUndoGroup();
})();
"""


def jsx(t):
    data = {k: t[k] for k in ("title", "width", "height", "fps", "duration")}
    data["shots"] = [{"id": s["id"], "picture": s["picture"][:80], "start": s["start"], "end": s["end"], "source": s.get("source", ""),
                      "srcIn": s.get("in", 0), "speed": s.get("speed", 1.0), "pushPctPerS": s.get("push_pct_per_s", 0),
                      "note": " | ".join(x for x in ("join: " + s.get("join", "cut"), ", ".join(s.get("techniques", [])), s.get("motion", ""), s.get("sound", "")) if x)}
                     for s in sorted(t["shots"], key=lambda s: s["start"])]
    data["captions"] = [{"text": c["text"], "start": c["start"], "end": c["end"], "heightPct": c.get("height_pct", 0), "yPct": c.get("y_pct", 0)} for c in t.get("captions", [])]
    data["audio"] = [{"layer": a["layer"], "start": a["start"], "cue": a.get("cue", "")} for a in t.get("audio", [])]
    return JSX.replace("__DATA__", json.dumps(data, indent=1))  # ASCII-only JSON is a valid ExtendScript literal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("check", "export"))
    ap.add_argument("timeline")
    ap.add_argument("--out", default="edit_export")
    args = ap.parse_args()
    t = load(args.timeline)
    err, warn, info = check(t)
    for tag, rows in (("INFO", info), ("WARN", warn), ("ERROR", err)):
        for r in rows:
            print(f"{tag}: {r}")
    if err:
        sys.exit(f"{len(err)} error(s). Fix them before building.")
    print("Timeline is sound." if not warn else f"No errors, {len(warn)} thing(s) to reconsider.")
    if args.command == "export":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        for name, text in (("cutsheet.md", cutsheet(t)), ("captions.srt", srt(t)), ("timeline.edl", edl(t)), ("build_after_effects.jsx", jsx(t))):
            (out / name).write_text(text, encoding="utf-8")
        print(f"Wrote cutsheet.md, captions.srt, timeline.edl and build_after_effects.jsx to {out}/")


if __name__ == "__main__":
    main()
