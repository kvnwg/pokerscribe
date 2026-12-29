# play: a table for one person and our bots

The engine part of the app's play table (`app/play`, `docs/PLAY_TABLE.md`). Six players, 100 big blinds each, full again
every hand, blinds 50 and 100, play chips. Offline: nothing here knows a network, a screen or a mouse.

The arena plays a hand from start to end. A person takes their time, so `Table` plays one move at a time and says in
between what the person may see. The rules come from `nlhe`, the bots from the names the arena knows, the weak players from
`exam`.

| File | What it does |
| --- | --- |
| `src/table.rs` | `Table`: deal, the bots' moves, the person's move, the advice, and `seen()`, the picture as JSON |
| `src/seats.rs` | `open`: names to players. A strategy file is opened once, whoever uses it, and read from the disk |
| `src/bin/small_bot.rs` | `small-bot DIR`: makes a small strategy file in minutes, for `tools/play/make_bot.sh` |
| `src/bin/watch_record.rs` | `watch-record`: plays hands between bots and writes them down, for the page on which they are watched. Also the council with a searcher in one seat, and tables of the folk (`docs/research/runs/watch_bot/README.md`) |
| `src/bin/heads_up_page.rs` | `heads-up-page`: packs a heads-up strategy file and dealt hands for a page in the browser, and measures the file (`docs/research/runs/heads_up_page/README.md`) |
| `tests/as_the_exam.rs` | The council here plays move for move as in the exam's own arena |
| `tests/table.rs` | Turns, rules, chips, and that nobody's cards are seen too early |

**Who can sit down.** Every name of `search::agents` (`blueprint:FILE?tables=DIR`, `council:FILE?...`, `both:COUNCIL|SEARCHER`, `plcp:FILE?tables=DIR`), and one
of the exam's weak players as `KIND:SEED/TABLE#CHAIR` (`learned:1316605/7#0`, chair 0 to 5). Only the tuning seeds, 1,316,601 to
1,316,700: a held-out table is refused.

**The council remembers.** It is a player with a memory over the whole session, one in each chair it holds, and it knows the
others by their chairs. The adviser ("What would our bot do here?") is a council of its own in the person's chair. It is asked
at every decision of the person's, shown or not, because a council's account of a player also counts the hands in which it was
ready to act. So its answer is the one of a council that had sat there from the first hand. The bot that thinks too (`both:`) keeps the same
account at every decision, and thinks only when somebody asks.

**The same as in the exam.** `Order::Arena` moves the button as `arena::play_sessions` does, and the seeds are the arena's
formulas. With them two tests play whole sessions both ways: one council among weak players, and five councils around a person
whose moves a weak player makes. Every move and every chip is the same. For a person, `Order::Clockwise` moves the button the
usual way round.

**All-in luck.** `result.fair` is each player's result with the cards after the last bet averaged out, by the arena's own
scorer. It is free.

```bash
cd engine && cargo test --release -p play
```
