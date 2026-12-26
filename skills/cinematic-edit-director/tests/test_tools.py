#!/usr/bin/env python3
"""Tests for the two scripts. Run: python3 tests/test_tools.py

Analyser tests build a clip whose cuts and flashes are known, so they need ffmpeg
and numpy. The After Effects test runs the exported script against a stand-in and
needs node. Each is skipped when its tool is missing.
"""
import copy
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tt = load("timeline_tool")
EXAMPLE = json.loads((ROOT / "assets" / "example-timeline.json").read_text())

AE_STAND_IN = r"""
const log = { layers: [], compMarkers: 0 };
const prop = (v) => ({ value: v, keys: [], setValue(x) { this.value = x; }, setValueAtTime(t, x) { this.keys.push([t, x]); }, props: {},
  property(n) { return (this.props[n] = this.props[n] || prop(n === 'Scale' ? [100, 100, 100] : n === 'Source Text' ? {} : 0)); } });
const layer = (kind, text) => { const l = Object.assign(prop(0), { kind, text }); log.layers.push(l); return l; };
global.File = function (p) { this.fsName = p; this.parent = { fsName: '/x' }; this.exists = false; };
global.MarkerValue = function (c) { this.comment = c; };
global.ParagraphJustification = { CENTER_JUSTIFY: 1 };
global.$ = { fileName: '/x/build.jsx' };
global.app = { beginUndoGroup() {}, endUndoGroup() {}, project: { items: { addComp(...a) { log.comp = a; return {
  layers: { addSolid: (c, n) => layer('solid', n), addText: (t) => layer('text', t) },
  markerProperty: { setValueAtTime() { log.compMarkers++; } }, openInViewer() {} }; } } } };
require('vm').runInThisContext(require('fs').readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify({ comp: log.comp, compMarkers: log.compMarkers,
  layers: log.layers.map((l) => ({ kind: l.kind, text: l.text, name: l.name, in: l.inPoint, out: l.outPoint,
    scale: l.props.Transform && l.props.Transform.props.Scale ? l.props.Transform.props.Scale.keys : [] })) }));
"""


class Timeline(unittest.TestCase):
    def setUp(self):
        self.t = copy.deepcopy(EXAMPLE)

    def errors(self):
        return " ".join(tt.check(self.t)[0])

    def warnings(self):
        return " ".join(tt.check(self.t)[1])

    def test_example_is_clean(self):
        err, warn, _ = tt.check(self.t)
        self.assertEqual((err, warn), ([], []))

    def test_gap_and_overlap(self):
        self.t["shots"][2]["start"] += 2 / 24
        self.assertIn("2 frame gap", self.errors())
        self.t["shots"][2]["start"] -= 5 / 24
        self.assertIn("3 frame overlap", self.errors())

    def test_wrong_total_length(self):
        self.t["duration"] = 25.0
        self.assertIn("duration is 25.0s", self.errors())

    def test_flash_limit(self):
        self.t["shots"][9]["flashes_at"] = [0.1, 0.3, 0.5]
        self.assertNotIn("Flash risk", self.errors())
        self.t["shots"][9]["flashes_at"].append(0.7)
        self.assertIn("4 full-screen flashes", self.errors())

    def test_flashing_burst_is_caught(self):
        self.t["shots"][9]["burst"] = {"every_frames": 2, "flashes": True}
        self.assertIn("Flash risk", self.errors())
        self.t["shots"][9]["burst"]["flashes"] = False
        self.assertNotIn("Flash risk", self.errors())

    def test_late_hook(self):
        self.t["captions"] = [c for c in self.t["captions"] if c["start"] > 3]
        self.t["shots"][0]["events_at"] = []
        self.assertIn("First event lands at 2.00s", self.warnings())

    def test_fast_caption_and_caption_overlap(self):
        self.t["captions"][0]["end"] = 0.5
        self.assertIn("characters a second", self.warnings())
        self.t["captions"][0]["end"] = 2.5
        self.assertIn("overlap", self.errors())

    def test_repeated_device(self):
        for s in self.t["shots"][1:7]:
            s["join"] = "white-out"
        self.assertIn("'white-out' is used 6 times", self.warnings())

    def test_timecode_and_srt(self):
        self.assertEqual(tt.tc(24 * 61 + 5, 24), "00:01:01:05")
        self.assertTrue(tt.srt(self.t).startswith("1\n00:00:00,250 --> 00:00:01,350\nfour in the morning\n"))

    def test_edl_source_length_follows_speed(self):
        self.t["shots"][0].update(source="a.mp4", speed=0.5)
        self.t["shots"][0]["in"] = 10
        text = tt.edl(self.t)
        self.assertIn("00:00:10:00 00:00:11:00 00:00:00:00 00:00:02:00", text)
        self.assertIn("M2   AX       012.0", text)

    @unittest.skipUnless(shutil.which("node"), "node not found")
    def test_after_effects_script_runs(self):
        with tempfile.TemporaryDirectory() as d:
            jsx, js = Path(d, "build.jsx"), Path(d, "stand_in.js")
            self.t["title"] = 'Quote " and é'
            jsx.write_text(tt.jsx(self.t), encoding="utf-8")
            js.write_text(AE_STAND_IN)
            r = subprocess.run(["node", str(js), str(jsx)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        solids = [x for x in got["layers"] if x["kind"] == "solid"]
        self.assertEqual(got["comp"][:3], ['Quote " and é', 1080, 1920])
        self.assertEqual([(x["in"], x["out"]) for x in solids], [(s["start"], s["end"]) for s in self.t["shots"]])
        self.assertEqual(sum(x["kind"] == "text" for x in got["layers"]), len(self.t["captions"]))
        self.assertEqual(got["compMarkers"], len(self.t["audio"]))
        push = solids[6]["scale"]
        self.assertAlmostEqual(push[1][1][0] / push[0][1][0], 1.03 ** (10.375 - 8.542), places=4)


HAVE_FFMPEG = shutil.which("ffmpeg") and importlib.util.find_spec("numpy")


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg or numpy not found")
class Analyser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        clip = Path(cls.dir.name, "clip.mp4")
        # 1.5s bars, 1.5s moving test card, 1s black/white swapping every frame, 2s red still. Cuts at 1.5, 3.0 and 4.0s.
        graph = ("smptebars=s=320x240:r=24:d=1.5[a];testsrc2=s=320x240:r=24:d=1.5[b];"
                 "color=black:s=320x240:r=24:d=1,geq=lum='if(mod(N,2),235,16)':cb=128:cr=128[c];"
                 "color=0x802020:s=320x240:r=24:d=2[d];[a][b][c][d]concat=n=4,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-crf", "10", str(clip)], check=True)
        out = Path(cls.dir.name, "out")
        cls.run_ = subprocess.run([sys.executable, str(ROOT / "scripts" / "analyze_reference.py"), str(clip), "--out", str(out)], capture_output=True, text=True)
        cls.report = json.loads((out / "report.json").read_text()) if cls.run_.returncode == 0 else None
        cls.sheets = sorted(p.name for p in (out / "sheets").glob("*.jpg"))

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_runs_without_audio(self):
        self.assertEqual(self.run_.returncode, 0, self.run_.stderr)
        self.assertIsNone(self.report["sound"])
        self.assertIn("overview.jpg", self.sheets)

    def test_finds_cuts_and_nothing_else(self):
        t = [x for x in self.report["change_times_s"] if x < 2.95]
        self.assertEqual(t, [1.5])
        self.assertAlmostEqual(self.report["pacing"]["longest_hold"]["length"], 2.0, delta=0.1)

    def test_counts_flashes(self):
        # Swapping every frame at 24 fps is 12 flashes a second.
        self.assertAlmostEqual(self.report["flash"]["worst_flashes_per_second"], 12, delta=0.5)
        self.assertIn("OVER", self.report["flash"]["verdict"])


if __name__ == "__main__":
    unittest.main()
