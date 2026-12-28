# quick: the bot an assistant made in two hours, as a library

The sealed bot is `docs/research/runs/week_bot/bot` and stays as it is. This crate is its code with switches, to find out what is good in it: `docs/research/runs/quick_bot/README.md` has the questions, the plan and the results.
It isn't our best bot, no version of it is adopted, and nothing uses it unless it is named.

- **By name, anywhere** (`search::agents`): `quick:FILE?groups=GROUPS[&river=on|off][&clean=SHARE]`. Without options it plays as the sealed bot. `cut:SHARE:NAME` (`lbr6::cut`) is its rule "no rare moves" for any other bot.
- **For attackers**: one answer holds every hand (`Brain::every`). `search lbr6 --against quick:...` reads it. A river of two costs about 40 ms for all hands together, everything else less than 0.1 ms.
- **Training**: `quick groups`, `quick train`, `quick export` (`src/bin/quick.rs`). `Recipe::default()` is the sealed bot's. It runs on four threads that share one table without locks, so two runs with one seed differ a little.
- **Tests**: `cargo test --release -p quick`, on made-up card groups. That it plays as the sealed bot is checked by `docs/research/runs/quick_bot/programs/check`, which needs the real files.
