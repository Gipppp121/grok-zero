<p align="center">
  <img src="assets/banner.png" alt="grok-zero" width="100%">
</p>

# grok-zero

**STOP PAYING $200/MO FOR GROK ULTRA**

The $0 Grok Ultra stack: 5 legit ways to run Grok for free, 6 Grok Ultra mode prompts, and a 5 agent monochrome terminal grid. One open source repo, pure Python, zero dependencies, MIT.

Site: https://grok-zero.space.fast/

## Quickstart

```bash
git clone https://github.com/Gipppp121/grok-zero.git
cd grok-zero
python3 -m grok_zero free      # the $0 free Grok access stack
python3 -m grok_zero ultra     # the 6 Grok Ultra modes
python3 -m grok_zero run       # the 5 agent live terminal grid
```

Or install the command:

```bash
pip install .
grok-zero free
grok-zero ultra deepsearch
grok-zero run "fix the failing login test in the api repo"
```

## $0 free Grok access stack

`grok-zero free` prints the legit ways to use Grok without paying:

| # | Way | What you get |
| --- | --- | --- |
| 01 | Grok Free on grok.com, the apps and X | limited chat, web and X search, voice, limited images |
| 02 | Grok Build on the Free plan | limited coding agent requests |
| 03 | xAI Console starter credits | promotional API credits when a promotion is running |
| 04 | OpenRouter free endpoints | open models as `:free` variants, for drafts and tests |
| 05 | Local open weights | Grok 1 and Grok 2 weights on Hugging Face, or smaller open models offline |

Free offers change often. Check each provider's own page. No resold accounts, no shared logins.

## 6 Grok Ultra modes

Each mode is a system prompt in `modes/`. Print one with `grok-zero ultra <mode>` and paste it into Grok as your first message, into Custom Instructions, or send it as the system message in an xAI API call.

| Mode | Command | What it changes |
| --- | --- | --- |
| GROK ULTRA | `grok-zero ultra ultra` | answer first, specific, no filler |
| RAW ANALYST | `grok-zero ultra raw-analyst` | verdict first, argues back, gives odds |
| DEEPSEARCH | `grok-zero ultra deepsearch` | researches first, every claim with a source |
| CODE ARCHITECT | `grok-zero ultra architect` | smallest design that works, done means proven |
| QUANT DESK | `grok-zero ultra quant` | estimates with ranges, formula and sensitivity |
| X THREAD ENGINE | `grok-zero ultra x-engine` | hooks, threads and posts worth saving |

`grok-zero ultra --all` prints all 6. Pipe one straight to your clipboard or a file:

```bash
grok-zero ultra architect > architect.txt
```

These prompts change how Grok answers. They do not unlock paid plans or change Grok's rules.

## The 5 agent grid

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

## Commands

```
grok-zero free                 the legit $0 free Grok access stack
grok-zero ultra [mode]         list the 6 Grok Ultra modes or print one prompt
grok-zero ultra --all          print all 6 mode prompts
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

- The free stack lists official free tiers and public resources. Limits are set by each provider.
- The 6 modes are plain text prompts. You can read every line before you use it.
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
  cli.py        command line, including free and ultra
modes/          6 Grok Ultra mode prompts
skills/         LEAD SCOUT MAKER JUDGE CLERK
tests/          unit tests
scripts/        check.sh, make_banner.py
assets/         banner, Grok Bot logo
```

## License

MIT, copyright 2026 Gipppp121.

Not affiliated with xAI.
