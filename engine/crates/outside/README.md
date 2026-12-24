# outside: an outside bot at our table

Seats a poker bot that somebody else made in the [arena](../arena/README.md). The bot runs as its own
program on the same machine and answers over HTTP. This crate only asks it for moves and checks the
answers. None of the bot's code is here.

The one bot it speaks to so far is Poker Sharingan (`POST /v1/act` of its `sharingan-serve`). Steps,
versions, the rule check and the results: `docs/research/runs/outside_bot/README.md`.

```bash
cargo build --release -p outside
./target/release/outside-match --strategies OURS.bps,outside:127.0.0.1:8391 --deals 10000 --seed 1
```

`outside-match` is `blueprint table-match` with two more kinds of name: `outside:127.0.0.1:PORT`
(its stored strategy alone; `?search=on` lets it search) and `bot:NAME` (the arena's test bots).

- **It never sees a hidden card.** The question is built from the arena's `View`, which can't reach
  them. A test changes every hidden card and finds the same question.
- **It never leaves the machine.** Any address but this machine's own is refused.
- **Nothing is repaired quietly.** At every decision the bot's list of legal moves must be ours to the
  chip. A refused question or a bad answer is counted, with examples, and shows as an illegal move too.
- **Where it is won and lost.** The line also has `by_street`: each agent's hands and chips by the
  street of its last decision in the hand. The match's own figures don't change.
- **It repeats.** The bot's random number comes from the match seed.
- **Several servers.** `outside:127.0.0.1:8391-8398` shares the seats out over eight servers of the same bot. The result
  is the same.
- **For the exam** (`outside::seat`): inside one session the same question is asked once and its answer kept. It can't be
  used with `?search=on`, where an answer isn't fixed. `asked` in the counts is what the bot was really asked.

The tests (`tests/stand_in.rs`) use a stand-in server, so they need no download.
