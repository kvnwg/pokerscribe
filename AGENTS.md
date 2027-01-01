# For coding helpers other than Claude (ChatGPT's Codex and others)

This is Kevin's poker bot. **Read [CLAUDE.md](CLAUDE.md) first: its rules count for you too.** This page says only what is different for you.

## How to hand in work

1. Work on a branch of your own and open a pull request. Never push to `main` or to a branch that starts with `claude/`, and don't merge: the project's manager tests the change first.
2. One idea a pull request. Begin its text with a few plain sentences that a person without a technical background understands: what changed, why, how you tested it, what you don't know.
3. **A new behaviour is off unless it is named.** Our bots are long names made of words (`KEY=VALUE`); add a word, and a test that the bot without it plays exactly as before. The council's words are in [`engine/crates/council/src/agent.rs`](engine/crates/council/src/agent.rs), those of the thinking in [`engine/crates/search/src/over.rs`](engine/crates/search/src/over.rs).

## What you can't see here

- **The real playbook isn't in this repository.** It is a file of 750 MB and stays private. So you can't play our best bot itself.
- You can make a small bot of your own in about 15 minutes ([docs/PLAY_TABLE.md](docs/PLAY_TABLE.md)) and try your change with it. What it wins there says little about the real bot: many ideas that won with a small file lost with the real one. Give your figure with its error, say that it is the small bot's, and claim no more.
- The manager then plays your change with the real playbook: the same cards for both versions, clearly better (2.5 standard errors), and again on fresh cards.

## Never

- Change a frozen bot (the `FROZEN_*.md` pages under `docs/research/runs/`, `docs/research/baseline_tuning.json`), or loosen, skip or delete a test.
- Add anything that plays on a poker site, reads one without permission, or hides that a bot plays.
- Put names, email addresses, keys, cloud project names or notes on a real player into this repository. It is public.

## Build and test

```
cd engine && cargo test --release
```

```
python -m pip install -r requirements-dev.txt && python -m pytest
```

The checks on GitHub run both on every pull request and take 30 to 60 minutes.

## Where to begin

- Our best bot, word by word: [`FROZEN_NEXT.md`](docs/research/runs/exam/told/FROZEN_NEXT.md), and the exam that it passed: [`RESULTS.md`](docs/research/runs/exam/told/RESULTS.md).
- How it reads weak players: [`engine/crates/council/README.md`](engine/crates/council/README.md). How it thinks a hand through: [`engine/crates/search/README.md`](engine/crates/search/README.md).
- **The review of 31 December 2026** ([REPORT.md](docs/research/runs/review_2026_12_31/REPORT.md)): what is shown and what isn't, the ten biggest limits, and what comes next, in order.
- **What has been tried already, before you build an idea:** `python3 tools/waiting.py`, [the brainstorm](docs/research/runs/brainstorm/README.md) and [every experiment](docs/research/experiments.md).
- **Where the most is left to win: strong players.** [The map of strong tables](docs/research/runs/strong_map/README.md) says where, and [leaning on several files](docs/research/runs/lean_on_several/README.md) is the best thing found so far.
