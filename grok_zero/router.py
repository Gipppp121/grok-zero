"""Keyword router: picks one lane and the seats that run a mission.

Deterministic on purpose. The same mission text always produces the same
route, so a recorded run looks identical every take.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SEATS = ("LEAD", "SCOUT", "MAKER", "JUDGE", "CLERK")

LANES: dict[str, dict] = {
    "research": {
        "words": ("research", "compare", "competitors", "market", "find", "sources", "study", "analyze", "analyse", "read"),
        "seats": ("LEAD", "SCOUT", "JUDGE", "CLERK"),
    },
    "build": {
        "words": ("build", "code", "fix", "implement", "refactor", "script", "api", "test", "deploy", "bug", "repo"),
        "seats": ("LEAD", "MAKER", "JUDGE", "CLERK"),
    },
    "write": {
        "words": ("write", "post", "article", "thread", "draft", "copy", "email", "script for", "headline", "readme"),
        "seats": ("LEAD", "SCOUT", "MAKER", "JUDGE", "CLERK"),
    },
    "ops": {
        "words": ("schedule", "inbox", "calendar", "monitor", "routine", "remind", "report", "daily", "weekly", "track"),
        "seats": ("LEAD", "SCOUT", "CLERK"),
    },
}


@dataclass
class Route:
    mission: str
    lane: str
    seats: tuple[str, ...]
    scores: dict[str, int] = field(default_factory=dict)


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def route(mission: str) -> Route:
    mission = (mission or "").strip()
    words = set(_tokens(mission))
    scores: dict[str, int] = {}
    for lane, spec in LANES.items():
        score = 0
        for w in spec["words"]:
            parts = w.split()
            if len(parts) == 1:
                score += sum(1 for t in words if t == parts[0] or (len(parts[0]) > 3 and t.startswith(parts[0])))
            elif w in mission.lower():
                score += 1
        scores[lane] = score
    best = max(LANES, key=lambda l: (scores[l], -list(LANES).index(l)))
    if scores[best] == 0:
        best = "research"
    return Route(mission=mission, lane=best, seats=tuple(LANES[best]["seats"]), scores=scores)
