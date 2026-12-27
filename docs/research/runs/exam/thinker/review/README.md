# The reviewer's own checks of the exam for a bot that thinks

What they found: `../REVIEW.md`. All $0. Seeds 1,319,401 to 1,319,420 ("exam-thinker-review" in `docs/research/seeds.json`). Written without a look at `engine/crates/exam/tests/forks.rs`, which was read afterwards.

| File | What it does | How to run it |
| --- | --- | --- |
| `lemma.py` | A small three-handed game, every deal and move counted out: the sum over the changed moves against the plain difference, in every case of the plan, and three versions broken on purpose | `python3 lemma.py` (1 second) |
| `notes.py` | The same game twice in a row, with a bot that takes notes: a council against its file, and a searcher on a council against the council | `python3 notes.py` |
| `rows.py`, `tail.py` | The helpers' real rows: how few hands carry the noise, what looking less often at small pots costs | `ROWS=folder python3 rows.py`; the rows are `docs/research/runs/exam/thinker/results/part-*/*-2.jsonl` on `claude/better-reading-1` and `claude/exam-four-1` |
| `null.py` | A bot with no edge in a made-up whole exam, hands drawn from those rows, also turned round | `ROWS=folder python3 null.py` (minutes) |
| `exams.py`, `worst.py` | The plan's two tables reckoned again, with the other inputs beside them; a file's gain that carries bad thinking | `python3 exams.py`, `python3 worst.py` |
| `rule9.py` | The row of rule 9 read again from its raw numbers | `python3 rule9.py ROWS.jsonl.gz` |
| `engine/crates/exam/examples/forks_review.rs` | Made-up bots through the plan's own program, against played chips in large numbers | `cargo run --release -p exam --example forks_review -- CASE SEED NUMBERS HANDS PAIRS WHOLE_FROM` |
| `lab_rows.sh`, `verdict.py` | Two bad bots on a lab file of the reviewer's own (`../lab.sh` with 6 and 3 million iterations), at every table and against the attackers, and the plan's rules on what came out | the variables at its top; `python3 verdict.py ROWS 0` |
| `kit_verdict.py` | The same figures given to the third draft's own judge (`kit/kit.py` on `claude/exam-thinker-1`) | `python3 kit_verdict.py KIT_FOLDER` |
| `third.py` | The third draft's table of chances reckoned again, with the cases it leaves out | `python3 third.py` (seconds) |
| `spread.py` | How sure the third draft's spreads are | `python3 spread.py FOLDER`: `results/noise/*.jsonl` there, and `results/part-4/both-*.jsonl` as `part4-*.jsonl` |
| `known.py` | Whether the known figure of today's best over R+ may be added, at the tables and for fcpa6, whose figure was read at an early look | `python3 known.py` |
| `lean.py` | Forks minus chips over every run with chips in numbers, the reviewer's and the author's | `python3 lean.py` |
| `exact_rows.sh`, `exact.py` | The council with something under it, on the third draft's program: two bots that must play alike must read alike to the last digit | the variables at its top; `python3 exact.py ROWS` |
| `attacker_his.patch` | For measuring only: lets the attacker fcpa6 play another file before the flop than the bot's own | `git apply` in a copy |
| `beliefs.patch` | For measuring only: that, and where the really dealt hand ranks among the hands the program believes in | the same |
| `probe_kit.py` | The closed kit's judge (`dbe2b7b1d`) with parts missing, half played or late, and with settings changed after the rows were there | copy it to `tools/exam/tests/` of that commit, then `python3 tools/exam/tests/probe_kit.py` from its root |
| `kit_headline.patch` | The two mends of the page's first line, with their tests | `git apply` on `dbe2b7b1d` |
| `same_digits.sh` | Old engine against new, digit by digit, at the exam's tables | the variables at its top |
| `who_speaks.rs` | How often a council that knows nobody says something else than its file, and whether the turned table explains it | copy it to `engine/crates/search/examples/`, then `cargo run --release -p search --example who_speaks -- BOT SEED HANDS` |
| `seat_and_reader.rs` | The bot in its chair, with notes it took itself, against the reader who has those notes in his hands, at every decision | copy it to `engine/crates/search/examples/` of `3a7d45b9c` or later, then `cargo run --release -p search --example seat_and_reader -- BOT SEED SESSIONS HANDS OLD` |

`big/` holds what the made-up bots gave (`rank-*` with the ranks), `lab/` everything else: `reading.txt` (the bad bots, table by table), `rows.jsonl.gz` (their raw sums by table number, without the single hands), `kit_verdict.txt`, `third.txt`, `spread.txt`, `lean.txt`, `exact.txt`.

`exams.py`, `worst.py` and `null.py` are about the first draft (`a80fb802`), `third.py` and `spread.py` about the third (`3107756a`).

`next/` is about the next exam's program (27 December 2026): `plan.txt` the rule, written before the first deal, `bad_bot.sh` what was played, `rows.tar.xz` its rows, `judge.py` the table; `finer_sorting.patch` (on `e672ba8e0`) and `.txt` what finer sorting of the weak players' bets does; `luck.py` how often luck alone gets past 2.5 errors, `choices.py` every choice dealt out.
