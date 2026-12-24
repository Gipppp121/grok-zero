"""Deterministic mission timeline shared by the terminal grid and the tests.

The timeline is a simulation of the grid, not a model call. When XAI_API_KEY
is set, the optional client in grok_zero.xai can ask a real Grok model for
the plan; the grid, routing and gates stay the same.
"""
from __future__ import annotations

from dataclasses import dataclass

from .router import Route, SEATS, route

# (seat, kind, text) in order. kind: wake | work | handoff | gate | done | hold
SCRIPT: dict[str, list[tuple[str, str, str]]] = {
    "research": [
        ("LEAD", "wake", "mission accepted, lane RESEARCH"),
        ("LEAD", "handoff", "brief -> SCOUT: find primary sources only"),
        ("SCOUT", "work", "collecting sources, dropping duplicates"),
        ("SCOUT", "handoff", "12 sources -> JUDGE"),
        ("JUDGE", "gate", "source check: 9 kept, 3 dropped as unsourced"),
        ("JUDGE", "handoff", "verified set -> CLERK"),
        ("CLERK", "work", "writing the one page brief"),
        ("CLERK", "done", "brief.md written, every claim linked"),
        ("LEAD", "done", "mission closed"),
    ],
    "build": [
        ("LEAD", "wake", "mission accepted, lane BUILD"),
        ("LEAD", "handoff", "spec -> MAKER: smallest change that fixes the cause"),
        ("MAKER", "work", "reading files before editing"),
        ("MAKER", "handoff", "patch + command output -> JUDGE"),
        ("JUDGE", "gate", "proof gate: tests must pass, no skipped cases"),
        ("JUDGE", "handoff", "approved patch -> CLERK"),
        ("CLERK", "work", "writing the changelog line"),
        ("CLERK", "done", "patch recorded with its proof"),
        ("LEAD", "done", "mission closed"),
    ],
    "write": [
        ("LEAD", "wake", "mission accepted, lane WRITE"),
        ("LEAD", "handoff", "brief -> SCOUT: pull facts and numbers"),
        ("SCOUT", "handoff", "facts -> MAKER"),
        ("MAKER", "work", "drafting, verdict first, no filler"),
        ("MAKER", "handoff", "draft v1 -> JUDGE"),
        ("JUDGE", "gate", "edit gate: cut every sentence that says nothing"),
        ("JUDGE", "handoff", "draft v2 -> CLERK"),
        ("CLERK", "done", "final.md saved"),
        ("LEAD", "done", "mission closed"),
    ],
    "ops": [
        ("LEAD", "wake", "mission accepted, lane OPS"),
        ("LEAD", "handoff", "watch list -> SCOUT"),
        ("SCOUT", "work", "checking for changes since last run"),
        ("SCOUT", "gate", "nothing new: staying silent, nobody gets woken"),
        ("SCOUT", "handoff", "2 changes -> CLERK"),
        ("CLERK", "done", "digest written, 1 item waits for approval"),
        ("LEAD", "hold", "approval needed before anything is sent"),
    ],
}

STEP_SECONDS = 1.6


@dataclass
class Event:
    t: float
    seat: str
    kind: str
    text: str


def timeline(mission: str) -> tuple[Route, list[Event]]:
    r = route(mission)
    events = [Event(round(i * STEP_SECONDS, 2), seat, kind, text) for i, (seat, kind, text) in enumerate(SCRIPT[r.lane])]
    return r, events


def seat_states(r: Route, events: list[Event], now: float) -> dict[str, tuple[str, float]]:
    """Return {seat: (state, progress 0..1)} at time ``now``."""
    out: dict[str, tuple[str, float]] = {}
    seen = [e for e in events if e.t <= now]
    finished = bool(seen) and seen[-1] is events[-1]
    active = seen[-1].seat if seen else None
    for seat in SEATS:
        if seat not in r.seats:
            out[seat] = ("IDLE", 0.0)
            continue
        mine = [e for e in seen if e.seat == seat]
        if not mine:
            out[seat] = ("WAIT", 0.0)
            continue
        total = sum(1 for e in events if e.seat == seat)
        prog = len(mine) / total
        if finished:
            held = seat == "LEAD" and any(e.kind == "hold" for e in events)
            out[seat] = ("HOLD" if held else "DONE", 1.0)
        elif seat == active:
            out[seat] = ("RUN", max(prog, 0.15))
        else:
            out[seat] = ("WAIT", prog)
    return out


def duration(events: list[Event]) -> float:
    return events[-1].t + STEP_SECONDS if events else 0.0
