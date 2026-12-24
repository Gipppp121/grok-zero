"""Strict black and white terminal grid. ANSI only, no dependencies."""
from __future__ import annotations

import re
import shutil
import sys
import time

from .router import SEATS
from .swarm import duration, seat_states, timeline

ESC = "\x1b["
RESET = ESC + "0m"
WHITE = ESC + "97m"
LIGHT = ESC + "38;5;252m"
GREY = ESC + "38;5;245m"
DIM = ESC + "38;5;240m"
BOLD = ESC + "1m"
INV = ESC + "7m"

SPIN = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
GLYPH = {"RUN": None, "DONE": "■", "WAIT": "□", "IDLE": "·", "HOLD": "◧"}
KIND = {"wake": "WAKE", "work": "WORK", "handoff": "HAND", "gate": "GATE", "done": "DONE", "hold": "HOLD"}

LOGO = [
    "  ▄▄▄▄▄▄▄▄▄▄  ",
    "▄████████████▄",
    "█████ ██ █ ███",
    "████▄▄██▄▄████",
    "▀████████████▀",
    "  ▀▀▀▀▀▀▀▀▀▀  ",
]


def _w() -> int:
    return max(84, min(shutil.get_terminal_size((110, 34)).columns, 120))


_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def _vis(s: str) -> int:
    return len(_ANSI.sub("", s))


def _pad(s: str, n: int) -> str:
    return s[:n] + " " * max(0, n - len(s))


def _bar(p: float, n: int, tick: int, running: bool) -> str:
    fill = int(round(p * n))
    cells = []
    for i in range(n):
        if i < fill:
            # a moving highlight travels across the filled part while running
            cells.append("▓" if running and (i + tick) % 7 == 0 else "█")
        else:
            cells.append("░")
    return "".join(cells)


def boot_frame(step: int, width: int) -> str:
    lines = ["", ""]
    shown = min(len(LOGO), step)
    for i, row in enumerate(LOGO):
        lines.append(" " * ((width - len(row)) // 2) + (WHITE + row + RESET if i < shown else ""))
    title = "G R O K   Z E R O"
    sub = "monochrome agent grid for Grok Bot"
    lines.append("")
    lines.append(" " * ((width - len(title)) // 2) + (BOLD + WHITE + title + RESET if step > len(LOGO) else ""))
    lines.append(" " * ((width - len(sub)) // 2) + (GREY + sub + RESET if step > len(LOGO) + 1 else ""))
    bar_n = 36
    p = min(1.0, step / (len(LOGO) + 6))
    lines.append("")
    lines.append(" " * ((width - bar_n) // 2) + LIGHT + _bar(p, bar_n, step, True) + RESET)
    return "\n".join(lines)


def frame(mission: str, now: float, tick: int, width: int | None = None, live_plan: str | None = None) -> str:
    width = width or _w()
    inner = width - 2
    r, events = timeline(mission)
    states = seat_states(r, events, now)
    seen = [e for e in events if e.t <= now]
    done = bool(seen) and seen[-1] is events[-1]

    def row(content_plain: str, colored: str | None = None) -> str:
        body = colored if colored is not None else content_plain
        vis = _vis(body)
        if vis > inner:
            body = content_plain = content_plain[:inner]
            vis = len(content_plain)
        return DIM + "│" + RESET + body + " " * (inner - vis) + DIM + "│" + RESET

    out = []
    clock = f"{int(now // 60):02d}:{now % 60:04.1f}"
    head = " GROK ZERO "
    right = f" {clock} "
    fill = inner - len(head) - len(right) - 2
    out.append(DIM + "┌─" + RESET + BOLD + WHITE + head + RESET + DIM + "─" * max(0, fill) + RESET + GREY + right + RESET + DIM + "─┐" + RESET)

    m = "mission  " + mission
    out.append(row(m, GREY + "mission  " + RESET + WHITE + mission[: inner - 10] + RESET))
    lane = f"lane     {r.lane.upper():<10} seats    {' '.join(r.seats)}"
    out.append(row(lane, GREY + "lane     " + RESET + WHITE + f"{r.lane.upper():<10}" + RESET + GREY + " seats    " + RESET + LIGHT + " ".join(r.seats) + RESET))
    out.append(DIM + "├" + "─" * inner + "┤" + RESET)

    bar_n = max(16, inner - 44)
    hdr = "  seat    state   " + _pad("progress", bar_n) + "        handoffs"
    out.append(row(hdr, DIM + hdr + RESET))
    for i, seat in enumerate(SEATS):
        st, p = states[seat]
        glyph = SPIN[(tick + i * 2) % len(SPIN)] if st == "RUN" else GLYPH[st]
        hands = sum(1 for e in seen if e.seat == seat and e.kind in ("handoff", "gate"))
        plain = f"{glyph} {seat:<6}  {st:<6}  {_bar(p, bar_n, tick, st == 'RUN')}  {int(p * 100):>3d}%   {hands:>2d}"
        if st == "IDLE":
            col = DIM
        elif st == "RUN":
            col = WHITE + BOLD
        elif st == "DONE":
            col = LIGHT
        else:
            col = GREY
        bar = _bar(p, bar_n, tick, st == "RUN")
        colored = (
            col + f"{glyph} {seat:<6}  {st:<6}  " + RESET
            + (WHITE if st in ("RUN", "DONE") else GREY) + bar + RESET
            + GREY + f"  {int(p * 100):>3d}%   {hands:>2d}" + RESET
        )
        out.append(row(plain, colored))

    out.append(DIM + "├" + "─" * inner + "┤" + RESET)
    log_rows = 9
    log = seen[-log_rows:]
    title = " event log"
    out.append(row(title, DIM + title + RESET))
    for k in range(log_rows):
        if k < len(log):
            e = log[k]
            ts = f"{e.t:05.1f}"
            plain = f" {ts}  {e.seat:<6} {KIND[e.kind]:<5} {e.text}"
            last = k == len(log) - 1 and not done
            colored = (
                DIM + f" {ts}  " + RESET + (WHITE + BOLD if last else LIGHT) + f"{e.seat:<6}" + RESET
                + " " + (INV + WHITE if e.kind in ("gate", "hold") else GREY) + f" {KIND[e.kind]:<4} " + RESET
                + " " + (WHITE if last else LIGHT) + e.text + RESET
            )
            out.append(row(plain[:inner], colored))
        else:
            out.append(row(""))

    out.append(DIM + "├" + "─" * inner + "┤" + RESET)
    if done:
        held = any(e.kind == "hold" for e in events)
        status = "WAITING FOR APPROVAL" if held else "MISSION CLOSED"
    else:
        status = "RUNNING" if seen else "BOOT"
    mode = "xai plan attached" if live_plan else "local grid, no key needed"
    foot = f" {status:<22} {mode:<28} q quit   r rerun"
    out.append(row(foot, (INV + BOLD if done else WHITE) + f" {status:<22}" + RESET + DIM + f" {mode:<28} q quit   r rerun" + RESET))
    out.append(DIM + "└" + "─" * inner + "┘" + RESET)
    return "\n".join(out)


def run_grid(mission: str, speed: float = 1.0, boot: bool = True, live_plan: str | None = None, stream=None) -> None:
    stream = stream or sys.stdout
    tty = stream.isatty()
    width = _w()
    if tty:
        stream.write(ESC + "?25l" + ESC + "2J")
    try:
        if boot:
            for s in range(len(LOGO) + 7):
                if tty:
                    stream.write(ESC + "H")
                stream.write(boot_frame(s, width) + "\n")
                stream.flush()
                time.sleep(0.11 / speed)
            time.sleep(0.3 / speed)
        r, events = timeline(mission)
        total = duration(events) + 2.0
        t0 = time.monotonic()
        tick = 0
        while True:
            now = (time.monotonic() - t0) * speed
            if tty:
                stream.write(ESC + "H")
            f = frame(mission, now, tick, width, live_plan)
            if not tty:
                stream.write("\n")
            stream.write(f + "\n")
            stream.flush()
            tick += 1
            if now >= total:
                break
            time.sleep(1 / 15)
    except KeyboardInterrupt:
        pass
    finally:
        if tty:
            stream.write(ESC + "?25h" + RESET)
            stream.flush()
