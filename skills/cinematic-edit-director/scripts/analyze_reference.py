#!/usr/bin/env python3
"""Measure the editing of a video: pacing, sync, colour, sound and flash risk.

Usage:
  python3 analyze_reference.py VIDEO --out DIR [--burst START-END ...]

Needs ffmpeg/ffprobe on PATH and numpy. Pillow adds timecodes to the contact
sheets; opencv-python adds camera-move measurements. Both are optional.

Writes report.json, report.md and sheets/*.jpg into DIR. The numbers show what
happens and when. Look at the sheets to learn why.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

W = 160  # analysis width in pixels


def run(cmd, binary=False):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        sys.exit(f"{cmd[0]} failed: {r.stderr.decode(errors='replace')[-600:]}")
    return r.stdout if binary else r.stdout.decode(errors="replace")


def probe(video):
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if v is None:
        sys.exit("No video stream found.")
    rate = v["avg_frame_rate"] if v.get("avg_frame_rate", "0/0") != "0/0" else v["r_frame_rate"]
    num, den = rate.split("/")
    turned = any(abs(int(d.get("rotation", 0))) % 180 == 90 for d in v.get("side_data_list", []))
    w, h = (v["height"], v["width"]) if turned else (v["width"], v["height"])
    return {
        "width": w, "height": h, "fps": float(num) / float(den),
        "duration": float(info["format"]["duration"]),
        "has_audio": any(s["codec_type"] == "audio" for s in info["streams"]),
    }


def frames(video, meta):
    h = int(round(W * meta["height"] / meta["width"] / 2) * 2)
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{h}:flags=area,fps={meta['fps']:.6f}",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    size = W * h * 3
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, W, 3)
    p.stdout.close()
    p.wait()


def linear(rgb):
    x = rgb / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def to_lab(rgb):
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = linear(rgb) @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def scan(video, meta):
    """One pass over every frame: change scores, colour samples, flash transitions."""
    fps = meta["fps"]
    diff, hist, luma, lab, sat = [0.0], [0.0], [], [], []
    prev_g = prev_h = extreme = direction = None
    flashes = []
    every = max(1, int(round(fps / 6)))
    for i, im in enumerate(frames(video, meta)):
        g = im.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
        q = (im >> 5).astype(np.int32)
        hh = np.bincount((q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]).ravel(), minlength=512) / g.size
        if prev_g is not None:
            diff.append(float(np.abs(g - prev_g).mean()))
            hist.append(float(0.5 * np.abs(hh - prev_h).sum()))
        prev_g, prev_h = g, hh
        luma.append(float(g.mean()))
        lum = linear(im[::4, ::4].astype(np.float32)) @ np.array([0.2126, 0.7152, 0.0722])
        if extreme is None:
            extreme, direction = lum.copy(), np.zeros(lum.shape)
        else:
            # A flash is a pair of opposing luminance swings of 10% or more, darker side under 0.8.
            dark = np.minimum(lum, extreme) < 0.8
            up = (lum - extreme >= 0.1) & dark & (direction <= 0)
            down = (extreme - lum >= 0.1) & dark & (direction >= 0)
            if up.mean() >= 0.25 or down.mean() >= 0.25:
                flashes.append(i / fps)
            direction[up], direction[down] = 1, -1
            turn = up | down
            extreme = np.where(turn, lum, np.where(direction > 0, np.maximum(extreme, lum),
                               np.where(direction < 0, np.minimum(extreme, lum), extreme)))
        if i % every == 0:
            small = im[::3, ::3].reshape(-1, 3).astype(np.float32)
            lab.append(to_lab(small))
            mx, mn = small.max(1), small.min(1)
            sat.append(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0))
    if len(luma) < 3:
        sys.exit("Could not decode enough frames.")
    return {"diff": np.array(diff), "hist": np.array(hist), "luma": np.array(luma),
            "lab": lab, "sat": sat, "flashes": np.array(flashes), "n": len(luma)}


def changes(s, fps):
    """Frames where the picture is replaced: cuts, strobe frames, invert hits, lights out."""
    d, h = s["diff"], s["hist"]
    pad = np.pad(d, 2, mode="edge")
    around = np.max([pad[0:-4], pad[1:-3], pad[3:-1], pad[4:]], axis=0)
    # Big jump, or a palette swap, or a lone spike (a hard cut inside a moving-camera scene).
    hit = (d > 45) | ((h > 0.62) & (d > 12)) | ((d > 18) & (d > 1.8 * around))
    return np.flatnonzero(hit)


def pacing(ch, n, fps):
    edges = np.r_[0, ch, n]
    runs = np.diff(edges)
    secs = int(np.ceil(n / fps))
    holds = [{"start": round(float(edges[i] / fps), 2), "length": round(float(runs[i] / fps), 2)}
             for i in range(len(runs)) if runs[i] >= fps * 0.5]
    return {
        "picture_changes": int(len(ch)),
        "changes_per_second": [int(((ch >= k * fps) & (ch < (k + 1) * fps)).sum()) for k in range(secs)],
        "median_image_life_s": round(float(np.median(runs)) / fps, 3),
        "longest_hold": max(holds, key=lambda x: x["length"]) if holds else None,
        "holds": holds,
        "first_change_s": round(float(ch[0]) / fps, 2) if len(ch) else None,
    }


def flash_risk(flashes, duration):
    worst, at, over = 0.0, 0.0, 0
    grid = np.arange(0, max(duration - 1, 0.1), 0.1)
    for t in grid:
        c = ((flashes >= t) & (flashes < t + 1)).sum() / 2
        over += c > 3
        if c > worst:
            worst, at = float(c), float(t)
    return {"worst_flashes_per_second": worst, "at_s": round(at, 1),
            "share_of_time_over_3_per_s": round(over / len(grid), 2),
            "verdict": "OVER 3 per second: add a warning and offer a strobe-safe cut" if worst > 3 else "within 3 per second"}


def sound(video, ch, meta):
    sr = 22050
    y = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(sr),
                           "-f", "f32le", "-"], binary=True), np.float32)
    n, hop = 1024, 220
    if len(y) < n * 60:
        return None
    win = np.hanning(n).astype(np.float32)
    idx = np.arange(0, len(y) - n, hop)
    mag = np.concatenate([np.abs(np.fft.rfft(np.stack([y[i:i + n] for i in idx[k:k + 2000]]) * win, axis=1))
                          for k in range(0, len(idx), 2000)])
    f = np.fft.rfftfreq(n, 1 / sr)
    t = (idx + n / 2) / sr
    rate = sr / hop

    # Attacks: spectral flux, minus a moving median.
    logm = np.log1p(100 * mag)
    flux = np.r_[0, np.maximum(0, np.diff(logm, axis=0)).mean(1)]
    pad = np.pad(flux, 25, mode="edge")
    flux = np.maximum(0, flux - np.array([np.median(pad[i:i + 51]) for i in range(len(flux))]))
    flux /= flux.max() + 1e-9
    pk = [i for i in range(2, len(flux) - 2) if flux[i] > 0.12 and flux[i] == flux[max(0, i - 5):i + 6].max()]
    on = t[pk]

    out = {"attacks": int(len(on)), "strongest_attacks_s": sorted(round(float(t[i]), 2) for i in sorted(pk, key=lambda i: -flux[i])[:12])}
    ev = ch / meta["fps"]
    if len(on) and len(ev):
        hit = lambda e: float(np.mean([np.abs(on - x).min() <= 0.05 for x in e]))
        rng = np.random.default_rng(0)
        base = [hit(rng.uniform(0, meta["duration"], len(ev))) for _ in range(200)]
        out["sync"] = {"changes_within_50ms_of_attack": round(hit(ev), 2), "chance_level": round(float(np.mean(base)), 2),
                       "beats_chance": bool(hit(ev) > np.percentile(base, 95))}
        if np.mean(base) > 0.45:
            out["sync"]["note"] = "Too dense for this test to mean anything. Judge sync on words and downbeats by eye."

    def band(a, b):
        e = 20 * np.log10(np.sqrt((mag[:, (f >= a) & (f < b)] ** 2).mean(1)) + 1e-7)
        k = int(rate * 0.2)
        return np.convolve(e, np.ones(k) / k, "same")

    def spans(mask, least):
        r, start = [], None
        for i, m in enumerate(np.r_[mask, False]):
            if m and start is None:
                start = i
            if not m and start is not None:
                if (i - start) / rate >= least:
                    r.append([round(float(t[start]), 2), round(float(t[min(i, len(t) - 1)]), 2)])
                start = None
        return r

    air, full = band(4000, 10000), band(60, 10000)
    dull = (air < np.median(air) - 12) & (full > np.median(full) - 14)
    out["muffled_spans_s"] = spans(dull, 0.4)
    out["near_silent_spans_s"] = spans(full < np.percentile(full, 90) - 26, 0.2)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af",
                          "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True).stderr.decode(errors="replace")
    for key, pat in (("integrated_lufs", r"\bI:\s+(-?[\d.]+) LUFS"), ("loudness_range_lu", r"LRA:\s+(-?[\d.]+) LU"),
                     ("true_peak_dbfs", r"Peak:\s+(-?[\d.]+) dBFS")):
        m = re.findall(pat, err)
        if m:
            out[key] = float(m[-1])
    return out


def colour(s, duration):
    allp = np.concatenate(s["lab"])
    L = allp[:, 0]
    lit = L >= 12  # hue is meaningless in near black
    chroma = np.hypot(allp[lit, 1], allp[lit, 2])
    arc = []
    for part in np.array_split(np.arange(len(s["lab"])), 8):
        if len(part):
            m = np.concatenate([s["lab"][i] for i in part]).mean(0)
            arc.append({"from_s": round(duration * part[0] / len(s["lab"]), 1), "L": round(float(m[0])),
                        "a": round(float(m[1]), 1), "b": round(float(m[2]), 1),
                        "reads": "warm" if m[2] > 3 else "cool" if m[2] < -3 else "neutral"})
    return {"lightness_p1_p10_p50_p90_p99": [round(float(x)) for x in np.percentile(L, [1, 10, 50, 90, 99])],
            "share_near_black": round(float((L < 12).mean()), 2), "share_near_neutral": round(float((chroma < 8).mean()), 2) if lit.any() else 1.0,
            "mean_saturation": round(float(np.concatenate(s["sat"])[lit].mean()), 2) if lit.any() else 0.0, "arc": arc}


def camera(video, meta, holds):
    try:
        import cv2
    except ImportError:
        return None
    cap = cv2.VideoCapture(video)
    out = []
    for h in holds[:40]:
        a, b = int(h["start"] * meta["fps"]) + 1, int((h["start"] + h["length"]) * meta["fps"]) - 1
        cap.set(cv2.CAP_PROP_POS_FRAMES, a)
        prev, zoom, move, count = None, 0.0, [], 0
        for _ in range(a, b):
            ok, im = cap.read()
            if not ok:
                break
            g = cv2.cvtColor(cv2.resize(im, (480, int(480 * im.shape[0] / im.shape[1]))), cv2.COLOR_BGR2GRAY)
            if prev is not None:
                p = cv2.goodFeaturesToTrack(prev, 200, 0.01, 7)
                if p is not None and len(p) > 12:
                    q, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p, None)
                    keep = st.ravel() == 1
                    if keep.sum() > 8:
                        m, _ = cv2.estimateAffinePartial2D(p[keep], q[keep], ransacReprojThreshold=1.5)
                        if m is not None:
                            zoom += np.log(np.hypot(m[0, 0], m[1, 0]))
                            c = np.array([240, g.shape[0] / 2])
                            move.append((m[:, :2] @ c + m[:, 2] - c) / np.array([480, g.shape[0]]) * 100)
                            count += 1
            prev = g
        if count > 4:
            mv, secs = np.array(move), count / meta["fps"]
            out.append({"start": h["start"], "zoom_pct_per_s": round(float((np.exp(zoom / secs) - 1) * 100), 1),
                        "pan_pct_w": round(float(mv[:, 0].sum()), 1), "tilt_pct_h": round(float(mv[:, 1].sum()), 1),
                        "jitter": round(float(mv.std(0).mean()), 2)})
    return out


def sheet(video, meta, start, end, step_frames, path, cols):
    fps = meta["fps"]
    tw = 200 if meta["width"] <= meta["height"] else 260
    th = int(round(tw * meta["height"] / meta["width"]))
    raw = run(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-t", f"{end - start:.4f}", "-i", video, "-vf",
               f"select='not(mod(n\\,{step_frames}))',scale={tw}:{th}:flags=area", "-fps_mode", "vfr",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], binary=True)
    ims = np.frombuffer(raw, np.uint8)
    ims = ims[:len(ims) // (tw * th * 3) * (tw * th * 3)].reshape(-1, th, tw, 3)
    if not len(ims):
        return
    rows = -(-len(ims) // cols)
    bar = 16
    canvas = np.zeros((rows * (th + bar), cols * tw, 3), np.uint8)
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        canvas[r * (th + bar) + bar:(r + 1) * (th + bar), c * tw:(c + 1) * tw] = im
    try:
        from PIL import Image, ImageDraw
        img = Image.fromarray(canvas)
        dr = ImageDraw.Draw(img)
        for i in range(len(ims)):
            r, c = divmod(i, cols)
            dr.text((c * tw + 3, r * (th + bar) + 2), f"{start + i * step_frames / fps:.2f}s", fill=(255, 230, 0))
        img.save(path, quality=84)
    except ImportError:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{canvas.shape[1]}x{canvas.shape[0]}", "-i", "-", "-frames:v", "1", str(path)], stdin=subprocess.PIPE)
        p.communicate(canvas.tobytes())


def markdown(r):
    p, c, f, a = r["pacing"], r["colour"], r["flash"], r["sound"]
    peak = max(max(p["changes_per_second"]), 1)
    lines = [f"# Edit report: {r['file']}", "",
             f"{r['meta']['width']}x{r['meta']['height']} at {r['meta']['fps']:.2f} fps, {r['meta']['duration']:.1f}s", "",
             "## Density (picture changes per second)", "", "```text"]
    lines += [f"{i:>3}s {v:>3} {'#' * round(40 * v / peak)}" for i, v in enumerate(p["changes_per_second"])]
    lines += ["```", "", f"- Changes: {p['picture_changes']}; median image life {p['median_image_life_s']}s; first change at {p['first_change_s']}s",
              f"- Longest hold: {p['longest_hold']}", f"- Flash check: worst {f['worst_flashes_per_second']}/s at {f['at_s']}s. {f['verdict']}", "",
              "## Colour", "", f"- Lightness L* p1/p10/p50/p90/p99: {c['lightness_p1_p10_p50_p90_p99']}",
              f"- Near black {c['share_near_black']:.0%} of picture. Of the rest: near neutral {c['share_near_neutral']:.0%}, mean saturation {c['mean_saturation']:.0%}",
              "- Arc: " + " > ".join(f"{x['from_s']}s {x['reads']} L{x['L']}" for x in c["arc"]), "", "## Sound", ""]
    lines += [f"- {k}: {v}" for k, v in a.items()] if a else ["- No usable audio."]
    if r["camera"]:
        lines += ["", "## Camera inside holds", "", "| Start | Zoom %/s | Pan %w | Tilt %h | Jitter |", "|---|---|---|---|---|"]
        lines += [f"| {x['start']} | {x['zoom_pct_per_s']} | {x['pan_pct_w']} | {x['tilt_pct_h']} | {x['jitter']} |" for x in r["camera"]]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--burst", action="append", default=[], metavar="START-END",
                    help="also make a close sheet (every 2nd frame) for this range in seconds")
    args = ap.parse_args()
    if not Path(args.video).is_file():
        sys.exit(f"Not found: {args.video}")
    out = Path(args.out)
    (out / "sheets").mkdir(parents=True, exist_ok=True)
    meta = probe(args.video)
    s = scan(args.video, meta)
    meta["duration"] = min(meta["duration"], s["n"] / meta["fps"])
    ch = changes(s, meta["fps"])
    pace = pacing(ch, s["n"], meta["fps"])
    report = {"file": Path(args.video).name, "meta": meta, "pacing": pace, "change_times_s": [round(float(c) / meta["fps"], 3) for c in ch],
              "flash": flash_risk(s["flashes"], meta["duration"]), "colour": colour(s, meta["duration"]),
              "sound": sound(args.video, ch, meta) if meta["has_audio"] else None,
              "camera": camera(args.video, meta, pace["holds"])}
    (out / "report.json").write_text(json.dumps(report, indent=2))
    (out / "report.md").write_text(markdown(report))

    for old in (out / "sheets").glob("burst_*.jpg"):
        old.unlink()  # sheets from an earlier run of this script
    cols = 10 if meta["width"] <= meta["height"] else 8
    step = max(1, int(np.ceil(s["n"] / (cols * 8))))
    sheet(args.video, meta, 0, meta["duration"], step, out / "sheets" / "overview.jpg", cols)
    cps = pace["changes_per_second"]
    ranges = [tuple(map(float, b.split("-"))) for b in args.burst]
    if not ranges:
        busy = []
        for i in np.argsort(cps)[::-1]:
            if cps[i] >= 3 and len(busy) < 3 and all(abs(i - j) > 1 for j in busy):
                busy.append(int(i))
        busy.sort()
        ranges = [(float(i), min(float(i) + 1.5, meta["duration"])) for i in busy]
    for a, b in ranges:
        sheet(args.video, meta, a, b, 2, out / "sheets" / f"burst_{a:.1f}-{b:.1f}.jpg", cols)
    print((out / "report.md").read_text())
    print("Sheets:", ", ".join(sorted(p.name for p in (out / "sheets").glob("*.jpg"))))


if __name__ == "__main__":
    main()
