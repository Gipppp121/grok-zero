<p align="center">
  <img src="assets/banner.png" alt="grok-zero" width="100%">
</p>

# grok-zero

A monochrome multi-agent grid for Grok Bot. One mission goes in, LEAD picks a lane, and up to five seats pass typed handoffs until a proof gate closes the work.

No dependencies. Python 3.9+. Runs offline. Add `XAI_API_KEY` only if you want a real Grok plan attached.

## The grid

```
                         mission
                            |
                            v
                   +-----------------+
                   |   ROUTER        |   keyword lane pick, deterministic
                   +-----------------+
                            |
          +---------+-------+-------+---------+
          |         |               |         |
     RESEARCH     BUILD           WRITE      OPS
          |         |               |         |
          v         v               v         v
   +--------------------------------------------------+
   | LEAD    SCOUT    MAKER    JUDGE    CLERK         |
   | owner   facts    build    gate     record        |
   +--------------------------------------------------+
          |                                   |
          v                                   v
   JUDGE proof gate                    CLERK log
   no proof = not done                 what was not tested
          |
          v
   LEAD closes, or holds for your approval
```

| Seat | Job |
| --- | --- |
| LEAD | Owns the mission, picks the lane, closes or holds for approval |
| SCOUT | Finds primary sources, drops duplicates, stays silent when nothing changed |
| MAKER | Builds or writes the smallest change that fixes the cause |
| JUDGE | Proof gate. Sends work back once with the exact reason |
| CLERK | Records what was done, what proves it, and what was not tested |

| Lane | Seats |
| --- | --- |
| RESEARCH | LEAD SCOUT JUDGE CLERK |
| BUILD | LEAD MAKER JUDGE CLERK |
| WRITE | LEAD SCOUT MAKER JUDGE CLERK |
| OPS | LEAD SCOUT CLERK |

## Quickstart

```bash
git clone https://github.com/Gipppp121/grok-zero.git
cd grok-zero
python3 -m grok_zero run
```

Or install the command:

```bash
pip install .
grok-zero run "fix the failing login test in the api repo"
```

## Commands

```
grok-zero run [mission]        live terminal grid, boot animation included
grok-zero run --frame 8        print one frame and exit
grok-zero run --speed 2        twice as fast
grok-zero route "<mission>"     lane, seats and scores (--json for machines)
grok-zero plan "<mission>"      the handoff timeline as plain text
grok-zero plan "<mission>" --live   also ask the xAI API for a plan
grok-zero skills [seat]         list seat skills or print one
grok-zero lanes                 lanes and the seats on each
```

## Live Grok plan

```bash
export XAI_API_KEY=...
grok-zero plan "compare 5 competitors for my landing page" --live
```

The key is read from the environment only. It is never printed or written to disk. Without a key the grid still runs end to end on its local timeline.

## What is real here

- The router, lanes, seat states, timeline and terminal renderer are real code with tests.
- The grid timeline is a deterministic simulation of the grid, so a screen recording looks the same on every take.
- The optional `--live` plan is a real call to the xAI API.
- No benchmarks are claimed.

## Tests

```bash
bash scripts/check.sh
```

Runs the unit tests plus a smoke pass over every command.

## Layout

```
grok_zero/
  router.py     keyword lane router
  swarm.py      mission timeline and seat states
  tui.py        black and white terminal grid
  xai.py        optional xAI API client
  cli.py        command line
skills/         LEAD SCOUT MAKER JUDGE CLERK
tests/          unit tests
scripts/        check.sh, make_banner.py
assets/         banner, Grok Bot logo
```

## License

MIT, copyright 2026 Gipppp121.

Not affiliated with xAI.
