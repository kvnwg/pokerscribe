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
| `lab_rows.sh` | Two bad bots and a quick searcher on a lab file of the reviewer's own (`../lab.sh` with 6 and 3 million iterations), at every table and against the attackers | the variables at its top |
| `attacker_his.patch` | For measuring only: lets the attacker fcpa6 play another file before the flop than the bot's own | `git apply` in a copy |

`big/` and `lab/` hold what came out.
