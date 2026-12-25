# Handover: the council, two frozen versions

24 December 2026, evening. For the session that goes on from here. Read this, then `FROZEN.md`, `FROZEN_PAYS.md`, `FOR_THE_EXAM.md` and, where you need it, `PLAN.md`. $0 spent. The code is on main (last change to it: 97198bb2).

## Where it stands

- **Two versions are frozen, neither is adopted.** The first one, *with* memory, hedge 0.3 (`FROZEN.md`), wins +16.4 at the weak kinds, and five of them at a table lose +18.4 ± 4.3 to somebody who has our file and fakes weakness. **The safer one**, "pays first"
  (`FROZEN_PAYS.md`), wins +12.2 and loses +1.6 ± 1.0. It passed its three bars and the blind reading.
- **The owner decides** which of them sits the exam and which is ever used: `PLAN.md`, "The owner's choice, both versions side by side".
- **Any change to a move of the council needs a new freeze.** Tests tie the frozen names to the versions that were measured.

## What is open

1. The owner's word. The exam's lines for both versions are in `docs/research/runs/exam/outside/`.
2. Not tried: a faker on the outside bot's file, and an attacker better than fcpa6.
3. A credit that grows with the hands played would close the trick of leaving and coming back. Not built, and a new version if it is.

## The lab

It lives in the session's container and is gone with it. To make it again, build `blueprint`, `abstraction-build`, `search` and the
council's examples `lab`, `warm`, `faker` and `lone` in `engine/`, then:

```
echo 1 > /proc/sys/vm/overcommit_memory; echo never > /sys/kernel/mm/transparent_hugepage/enabled
abstraction-build build --out k200 --buckets 200
abstraction-build build --out kb10 --buckets 10 --seed 1317120 --river-feature equity --turn-histogram equity
blueprint train --spec SPEC --dir RUN --until N --every-minutes 6000 --threads 4
```

The spec, with the abstraction and the seed changed for each file:

```
{"players":6,"stack_bb":100,"menu":"six-lean","abstraction":"k200","training":{"seed":1317115,"threads":4,
 "compact_scale":100.0,"regret_floor":-3100000.0,"linear":[20000,800000],"dense":{},"every_hand":true}}
```

| File | Seed | State |
| --- | --- | --- |
| Our own, 200 card groups (`k200`) | 1,317,115 | 16 million rounds, an hour and a half, 6 GB on the disk. More doesn't fit in 15 GB of memory |
| The stranger, 10 card groups (`kb10`) | 1,317,116 | 6 million rounds, 7 minutes, 0.3 GB |

**The runs.** `O` is `tables=k200&read=never-all-in+near-all-in&map=1`, `F` our file.

```
A='salt=1&home=seat,salt=1&home=seat&notes=off&gate=off'
go() { lab --file "$F?$O" --arms "$A" --table "$2" --tables $3 --seed $4 --sessions $5 --hands 300 --price 60 --threads 4 --out p6/$1.csv; }
go formula formula 1316620 1317141 500; go amateur amateur 1316620 1317142 500; go learned learned 1316620 1317143 500
go strangers "file:STRANGER?tables=kb10&read=never-all-in+near-all-in&map=1" 1316620 1317144 200
go change_formula change:formula 1316621 1317151 150; go change_amateur change:amateur 1316621 1317152 150
go change_learned change:learned 1316621 1317153 150
python3 read.py --choice p6/*.csv
gifts --file "$F?$O" --who "formula,amateur,learned,file,limps:1,limps:1:20,file:STRANGER?tables=kb10&read=never-all-in+near-all-in&map=1" \
  --tables 1316618 --seed 1317119 --sessions 200 --hands 300 --price 100 --shown 400 --threads 4 --out hands.csv
python3 shown.py hands.csv
```

**The safer version's runs** are the scripts in `pays/`, run from the lab's folder with the programs in `p7/`: `p7.sh weak|strangers` (bars 1 and 3), `p7b.sh acts|strikes|alone|fakers|wise` (bar 2), `p7c.sh` (one council among weak players). `pays.py --bars` and
`--attack` read them. The blind reading: `blind/README.md`.

## Good to know

- **The readers.** `read.py` for the lab's rows (all versions, `--sets` for part 2, `--choice` for part 6). `attack.py` for LBR6's: a folder of
  strategies on the same deals, `--strikes` and `--short` for the two-step attack. `hedge.py` for the heavier hedge, `shown.py` for the shown cards.
- **The two-step attack.** `warm` plays the acting hands and writes the councils' notes, `search lbr6 --against` strikes at councils with
  `frozen=NOTES@SESSION@HANDS`, one council a place. The price is what 100 sessions lose. For a player who mostly plays our file, take `--weak file`
  on the same cards off.
- **Players with a memory can't be priced as they are.** `lab` plays out hands with fresh players. For the kind of pull request 339, whose players have moods, each
  play-out has to start from a copy of the player as they were (done once: `blind/lab.patch`).
- **Notes files written before the cap don't load any more**: a line holds one number more.
- The weak tables: `exam::tables::table(kind, seed, number)`, seeds 1,316,601 to 1,316,700 only.
- `cargo test --release -p council` runs the crate's tests. `cargo test council` is a name filter and skips most of them.
- `tests/common/toy.rs` is the strategy the stored hands were played on. If it changes, they no longer fit.
- One oddity of the prototype is kept: every learned type uses the bet sizes of the first library file.
- Seeds: the table at the end of `PLAN.md`.
- **Notes files of a version with an account** carry it as a last number, and the frozen version doesn't load them. `cut -d' ' -f1-538` takes it off.
- **A strike at five open councils takes about two minutes** for 600 deals on 4 threads. Count with that before planning a list.
