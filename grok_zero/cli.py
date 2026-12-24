"""grok-zero command line."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, xai
from .router import LANES, SEATS, route
from .swarm import timeline
from .tui import frame, run_grid

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MISSION = "write a post about the grok bot agent grid"


def _skills_dir() -> Path:
    for p in (ROOT / "skills", Path(__file__).resolve().parent / "skills"):
        if p.is_dir():
            return p
    return ROOT / "skills"


def cmd_route(args) -> int:
    r = route(args.mission)
    if args.json:
        print(json.dumps({"mission": r.mission, "lane": r.lane, "seats": list(r.seats), "scores": r.scores}, indent=2))
    else:
        print(f"lane   {r.lane.upper()}")
        print(f"seats  {' '.join(r.seats)}")
        print("scores " + "  ".join(f"{k}={v}" for k, v in r.scores.items()))
    return 0


def cmd_plan(args) -> int:
    r, events = timeline(args.mission)
    print(f"mission  {r.mission}")
    print(f"lane     {r.lane.upper()}")
    print(f"seats    {' '.join(r.seats)}")
    print()
    for e in events:
        print(f"{e.t:05.1f}  {e.seat:<6} {e.kind:<8} {e.text}")
    if args.live:
        if not xai.available():
            print("\nlive plan skipped: XAI_API_KEY is not set", file=sys.stderr)
            return 2
        print("\nxai plan")
        print(xai.ask_plan(r.mission, r.lane, r.seats))
    return 0


def cmd_run(args) -> int:
    mission = args.mission or DEFAULT_MISSION
    live_plan = None
    if args.live and xai.available():
        r = route(mission)
        try:
            live_plan = xai.ask_plan(r.mission, r.lane, r.seats)
        except RuntimeError as e:
            print(f"live plan skipped: {e}", file=sys.stderr)
    if args.frame is not None:
        print(frame(mission, args.frame, int(args.frame * 15), args.width, live_plan))
        return 0
    run_grid(mission, speed=args.speed, boot=not args.no_boot, live_plan=live_plan)
    return 0


def cmd_skills(args) -> int:
    d = _skills_dir()
    files = sorted(d.glob("*.md"))
    if args.name:
        for f in files:
            if f.stem.lower() == args.name.lower():
                print(f.read_text())
                return 0
        print(f"no skill named {args.name}", file=sys.stderr)
        return 1
    for f in files:
        first = next((l for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")), "")
        print(f"{f.stem:<8} {first.strip()}")
    return 0


def cmd_lanes(args) -> int:
    print(f"seats  {' '.join(SEATS)}")
    for lane, spec in LANES.items():
        print(f"{lane:<9} {' '.join(spec['seats']):<30} {', '.join(spec['words'][:6])}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="grok-zero", description="Monochrome multi-agent grid for Grok Bot.")
    p.add_argument("--version", action="version", version=f"grok-zero {__version__}")
    sub = p.add_subparsers(dest="cmd")

    d = sub.add_parser("run", help="live terminal grid (default)")
    d.add_argument("mission", nargs="?")
    d.add_argument("--speed", type=float, default=1.0, help="playback speed, 2 = twice as fast")
    d.add_argument("--no-boot", action="store_true", help="skip the boot animation")
    d.add_argument("--frame", type=float, help="print one frame at this second and exit")
    d.add_argument("--width", type=int, default=110)
    d.add_argument("--live", action="store_true", help="attach a plan from the xAI API when XAI_API_KEY is set")
    d.set_defaults(fn=cmd_run)

    r = sub.add_parser("route", help="show which lane and seats a mission gets")
    r.add_argument("mission")
    r.add_argument("--json", action="store_true")
    r.set_defaults(fn=cmd_route)

    pl = sub.add_parser("plan", help="print the handoff timeline")
    pl.add_argument("mission")
    pl.add_argument("--live", action="store_true", help="also ask the xAI API for a plan (needs XAI_API_KEY)")
    pl.set_defaults(fn=cmd_plan)

    s = sub.add_parser("skills", help="list seat skills or print one")
    s.add_argument("name", nargs="?")
    s.set_defaults(fn=cmd_skills)

    l = sub.add_parser("lanes", help="list lanes and their seats")
    l.set_defaults(fn=cmd_lanes)

    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv:
        argv = ["run"]
    elif argv[0].startswith("--") and argv[0] not in ("--help", "-h", "--version"):
        argv = ["run"] + argv
    args = p.parse_args(argv)
    if not getattr(args, "fn", None):
        p.print_help()
        return 0
    return args.fn(args)
