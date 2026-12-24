import io
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from grok_zero import xai  # noqa: E402
from grok_zero.cli import main  # noqa: E402
from grok_zero.router import SEATS, route  # noqa: E402
from grok_zero.swarm import duration, seat_states, timeline  # noqa: E402
from grok_zero.tui import _vis, frame  # noqa: E402

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


class RouterTests(unittest.TestCase):
    def test_lanes(self):
        self.assertEqual(route("fix the failing login test").lane, "build")
        self.assertEqual(route("write a post about agents").lane, "write")
        self.assertEqual(route("monitor my inbox daily").lane, "ops")
        self.assertEqual(route("compare 5 competitors").lane, "research")

    def test_unknown_falls_back_to_research(self):
        self.assertEqual(route("xyzzy").lane, "research")

    def test_deterministic(self):
        a, b = route("build a script"), route("build a script")
        self.assertEqual((a.lane, a.seats, a.scores), (b.lane, b.seats, b.scores))

    def test_lead_always_present_and_seats_known(self):
        for m in ("fix", "write", "daily", "study", "?"):
            seats = route(m).seats
            self.assertEqual(seats[0], "LEAD")
            self.assertTrue(set(seats) <= set(SEATS))


class SwarmTests(unittest.TestCase):
    def test_timeline_events_use_lane_seats(self):
        for m in ("fix bug", "write post", "daily report", "research market"):
            r, ev = timeline(m)
            self.assertTrue(ev)
            for e in ev:
                self.assertIn(e.seat, r.seats)
            self.assertEqual([e.t for e in ev], sorted(e.t for e in ev))

    def test_idle_seats_outside_lane(self):
        r, ev = timeline("monitor my inbox daily")
        st = seat_states(r, ev, 3.0)
        self.assertEqual(st["MAKER"][0], "IDLE")
        self.assertEqual(st["JUDGE"][0], "IDLE")

    def test_finished_states(self):
        r, ev = timeline("fix bug")
        st = seat_states(r, ev, duration(ev) + 1)
        for s in r.seats:
            self.assertEqual(st[s], ("DONE", 1.0))
        r, ev = timeline("monitor my inbox daily")
        st = seat_states(r, ev, duration(ev) + 1)
        self.assertEqual(st["LEAD"][0], "HOLD")


class FrameTests(unittest.TestCase):
    def test_every_line_same_width(self):
        for w in (84, 100, 120):
            for t in (0.0, 0.5, 5.0, 9.0, 40.0):
                for m in ("fix bug", "monitor my inbox daily", "write a post", "x" * 300):
                    lines = ANSI.sub("", frame(m, t, 3, w)).splitlines()
                    self.assertEqual({len(l) for l in lines}, {w}, (w, t, m))

    def test_vis_ignores_ansi(self):
        self.assertEqual(_vis("\x1b[97mabc\x1b[0m"), 3)

    def test_no_emoji(self):
        self.assertIsNone(EMOJI.search(ANSI.sub("", frame("write a post", 5, 1, 100))))


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "grok_zero", *args], cwd=ROOT, capture_output=True, text=True, timeout=60)

    def test_version(self):
        p = self.run_cli("--version")
        self.assertEqual(p.returncode, 0)
        self.assertIn("grok-zero", p.stdout)

    def test_route_json(self):
        p = self.run_cli("route", "fix the bug", "--json")
        self.assertEqual(p.returncode, 0)
        self.assertEqual(json.loads(p.stdout)["lane"], "build")

    def test_plan(self):
        p = self.run_cli("plan", "write a post")
        self.assertEqual(p.returncode, 0)
        self.assertIn("lane     WRITE", p.stdout)

    def test_skills(self):
        p = self.run_cli("skills")
        self.assertEqual(p.returncode, 0)
        for s in ("lead", "scout", "maker", "judge", "clerk"):
            self.assertIn(s, p.stdout)
        p = self.run_cli("skills", "judge")
        self.assertIn("# JUDGE", p.stdout)

    def test_bare_command_runs_grid(self):
        p = self.run_cli("--frame", "6", "--width", "100")
        self.assertEqual(p.returncode, 0)
        self.assertIn("GROK ZERO", p.stdout)
        p = self.run_cli("--help")
        self.assertNotIn("de" + "mo", (p.stdout + p.stderr).lower())

    def test_frame(self):
        p = self.run_cli("run", "fix bug", "--frame", "6", "--width", "100")
        self.assertEqual(p.returncode, 0)
        self.assertIn("GROK ZERO", p.stdout)

    def test_live_without_key_fails_cleanly(self):
        env = dict(os.environ)
        env.pop("XAI_API_KEY", None)
        p = subprocess.run([sys.executable, "-m", "grok_zero", "plan", "fix bug", "--live"], cwd=ROOT, capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 2)
        self.assertIn("XAI_API_KEY", p.stderr)

    def test_xai_unavailable_without_key(self):
        old = os.environ.pop("XAI_API_KEY", None)
        try:
            self.assertFalse(xai.available())
            with self.assertRaises(RuntimeError):
                xai.ask_plan("x", "build", ("LEAD",))
        finally:
            if old is not None:
                os.environ["XAI_API_KEY"] = old


class RepoHygieneTests(unittest.TestCase):
    def test_no_personal_handle_or_emoji_in_repo(self):
        for p in ROOT.rglob("*"):
            if p.is_file() and ".git" not in p.parts and p.suffix in (".md", ".py", ".toml", ".sh", ""):
                text = p.read_text(errors="ignore")
                self.assertNotIn("gippp" + "69", text.lower(), p)
                if p.suffix in (".md", ".py"):
                    self.assertIsNone(EMOJI.search(text), p)


if __name__ == "__main__":
    unittest.main()
