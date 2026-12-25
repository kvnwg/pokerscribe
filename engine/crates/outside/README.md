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

## Its file, read by us

`plcp:FILE?tables=DIR` plays the bot's published strategy file without the bot (`src/plcp/`): the same answers as its server on 2.1 million
decisions. It is a `Strategy` like our own files, so the exam, `outside-lbr6`, `council:plcp:...` and `outside-match` seat it.
Proofs, speed and the commands of `outside-reader`: `docs/research/runs/outside_bot/READER.md`.

**The same file in 4.2 GB instead of 28.3** (`src/plcp/small.rs`): `outside-small make` writes it, `outside-small check` compares every entry. Same name, same
answers; the reader sees from the first bytes which kind it is. Proofs, speed and how to get it: `docs/research/runs/outside_bot/SMALL.md`.

## The attackers against it

`outside-lbr6` is `lbr6` with one more kind of opponent, `outside:127.0.0.1:PORT`. An attacker asks for the chances of all the
hands the bot may hold, and the bot answers one hand a question. So each hand is asked once in a situation, and the answers are kept.

```bash
./target/release/outside-lbr6 check "127.0.0.1:8391?suits=on" 400 1316933     # first: are these the seat's chances?
./target/release/outside-lbr6 --against "outside:127.0.0.1:8391?suits=on" ...   # the rest as in lbr6
```

- **`?suits=on`** asks once for hands that differ only in the names of the suits. That is four times faster, and right only if the
  bot treats suits alike. `check` tests it. It is off by default.
- **`check`** plays deals among four test bots, and at each of the bot's decisions compares what the seat gets with what an
  attacker reads.
- **An unusable answer** is counted, and the run ends with an error.

The tests (`tests/stand_in.rs`, `tests/attackers.rs`) use a stand-in server, so they need no download.
`examples/stand_in_server.rs` is that server by itself, for trying things by hand.
