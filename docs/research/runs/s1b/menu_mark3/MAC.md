# Mark 3's menu error on Kevin's Mac (candidate (c)): the fallback

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP S0-min item 5 on Mark 3 itself, for candidate (c)
(more bet sizes, `ROADMAP.md` section 9, (c)(i)): about 300 of Mark 3's turn and river decisions,
each solved against the rich reference menu, and the bots' and LBR6-wide-T's sizes before the
turn. The method, the reading and the stand-in's figures are S0's (`../../s0/menu_error.md`, "On
Mark 3", written before any Mark 3 data); this file adds the seeds, the Mac's commands and what
was checked. $0: nothing rented.

## The cloud job first, the Mac as the fallback

`bank menu` now takes `--shard K/N` (`engine/crates/bank/README.md`, "Shards"), so the same
measurement runs as one job on the 64-core machine in about 2.4 hours under Kevin's small-run
rule (`README.md` in this folder, the plan; `LAUNCH.md`, its brief). Its merged shards are this
file's unsharded run, to the bit but for the solves' seconds. This file stays for two cases:
- the cloud run doesn't go ahead: the whole measurement by hand on the Mac (the brief below,
  half a day to a day of 4 cores, up to two);
- the cap stopped the cloud run before the end: "Finishing a run the cap stopped", at the end,
  solves only what is left, from the run's own results.

The Mac has Mark 3, the k200 tables and the binaries' toolchain (S0's brief ran there), and the
memory this needs: the harvest maps the file, each solve takes at most about 1.3 GiB.

## What runs

| Step | What | Seeds | Time on the Mac, expected |
| --- | --- | --- | --- |
| Harvest | Mark 3 against the training set's five lineups (S0's), 200,000 hands each, one in 20 of its on-tree turn and river decisions kept, the bots' actions before the turn tallied (`bank harvest --sample 20 --classes on-tree --tally`) | 1,302,681 to 1,302,685 | about 5 minutes (S0's harvest of the same hands: 264 s) |
| Tally | the bots' actions before the turn against Mark 3's menu (`menu_error/tally.py`) | | seconds |
| LBR6-wide-T | 200 deals to time it, then 2,000 deals, with `stats.by_size` (`menu_error/lbr6_sizes.py`): where its sizes off fcpa's gain. The figure itself is the screen's (+344.1 ± 3.5, 50,000 deals); this run is for the sizes | 1,302,688 (200), 1,302,687 (2,000) | minutes |
| Menu error | `bank menu --per t2=100` (4 threads) and, beside it, `--per r2=100` then `r2=100,r3=100` (2 threads), sample seed 1,302,686, then `--summary` over both | 1,302,686 | about half a day to a day, up to two if Mark 3's spots solve slower than the stand-in's |
| Bucket error, for (d)(i) | `bank buckets` on the same solved spots with the k200 tables (`engine/crates/bank/README.md`, "The card-bucket error"): what tying the hands of a bucket to one action of the menu costs at the decision, and the check that the recorded play agrees inside every bucket | | seconds |

Three-way rivers are rare (the stand-in's harvest found 58), so `r3=100` will likely solve all
there are, about 60: the 300 become about 260. On the stand-in all 12 three-way references were
unsettled (value drift 0.3% to 10.2% of the pot); expect the same here. A sharper reference needs
more solver stages (`multi_stages`, not a flag today); at 0.12 such decisions a hundred hands, it
is not proposed now.

**Reading** (S0's, item 4, fixed before any Mark 3 data): the menu error by group and the sizes
it credits place S1b's wider menu; a size credited with a large share of a frequent group's error
is a candidate; sizes the bots use off the menu that LBR6-wide-T profits from at the same street
are candidates before the turn. Sizes of the out-of-distribution list (0.15, 0.9 and 2.5 pots;
opens of 2.75 and 7 times) are never chosen from these figures.

**For (d)** (proposed to the manager, 3 Dec, before any data): weighted as the menu error, a
bucket error under 1 bb/100 leaves (d) ranked on its prior, and (ii) (lab runs with
multiway-aware buckets) isn't built; over 1 bb/100, (ii) goes to Fred and Kevin as a build.

**Coverage**: the training set only (ROADMAP 2.6: the arena's `random`, `minraise`, `raise`,
`mixed`, `tag`, and LBR6-wide-T). Choosing sizes is tuning, so no development, held-out, sealed or
out-of-distribution opponent is used, and LBR6-wide-H isn't run.

**Checked at $0 in a cloud container** (3 Dec 2026): every command of the brief from step 1's
`ls` on, taken from this file and run under zsh with a stand-in home (the lab's 16M file in
Mark 3's place, k10 tables in k200's, `caffeinate` a pass-through, sizes cut: 1,500 hands a
lineup, 4 and 6 deals, river spots in place of the turns' sample). The harvest wrote only on-tree
spots (2 to 9 a lineup) and the five tallies; `tally.py`, both wide-T runs and `lbr6_sizes.py`
printed their tables; both background `bank menu` processes ended with their `DONE` line; the
summary read both files; the zip left out `L?.jsonl`. Before that, the same commands under bash:
`bank menu --per r2=2` (107 s) and a turn process beside it (`--per t2=1 --threads 2`). The
check command first had `tail -2 a b`, which fails with two files; it is `tail -n 2` now.

---

## The brief

For Kevin to run by hand in Terminal on his Mac (zsh, `~/pokerscribe`). Every command starts
with `cd ~/pokerscribe && `, so it works from any folder. Nothing in it plays on any poker site:
Mark 3 plays only the simulator's bots and LBR6.

- Keep the Mac **plugged in with the lid open** for every long step (`caffeinate -i` doesn't stop
  lid-close sleep: S0's wide-T was lost that way). Close other apps first.
- Everything goes to `~/mark3-menu`. Never delete `~/phase8/six-lean-1`, `~/abstraction` or
  `~/mark3`.
- If a command prints an error, stop and send the manager what it printed.

**0. Disk.**
```
cd ~/pokerscribe && df -h ~
```
`Avail` should show at least 4 GB (the harvest's files take about half a GB).

**1. Update and build.** A few minutes.
```
cd ~/pokerscribe && git checkout main && git pull --ff-only && test -z "$(git status --porcelain --untracked-files=no)" && ls docs/research/runs/s1b/menu_mark3/MAC.md && echo UPDATE OK
cd ~/pokerscribe && caffeinate -i cargo build --release --manifest-path engine/Cargo.toml -p bank -p lbr6 --bins && echo BUILD OK
cd ~/pokerscribe && ls -l ~/phase8/six-lean-1/strategy-1024000000.bps ~/abstraction/k200 && mkdir -p ~/mark3-menu
```
`UPDATE OK`, `BUILD OK`, then the file at 5881958696 bytes and `flop.abs`, `river.abs`,
`turn.abs`. Otherwise stop and send the manager what it printed.

**2. The harvest.** About 5 minutes. One line a lineup, `L1` to `L5`, each like `200000 hands
in ... s: ... decisions on the turn or river; kept [...]`:
```
cd ~/pokerscribe && M=$HOME/mark3-menu && i=0 && for bots in tag,mixed,tag,mixed,random mixed,mixed,mixed,mixed,mixed tag,mixed,raise,tag,mixed tag,mixed,minraise,tag,mixed tag,tag,tag,tag,tag; do i=$((i+1)); if [ -s $M/L$i.done ]; then echo "L$i there already"; continue; fi; caffeinate -i engine/target/release/bank harvest --agent $HOME/phase8/six-lean-1/strategy-1024000000.bps --tables $HOME/abstraction/k200 --load map --hands 200000 --seed $((1302680+i)) --bots $bots --sample 20 --classes on-tree --tally $M/L$i.tally.json --out $M/L$i.jsonl 2> $M/L$i.err && tail -1 $M/L$i.err > $M/L$i.done && echo "L$i $(cat $M/L$i.done)" || { echo "L$i FAILED"; tail -5 $M/L$i.err; break; }; done
```
`L5` printed and no `FAILED`: go on. Interrupted: run it again (it skips the lineups done).

**3. Before the turn.** Seconds, then minutes.
```
cd ~/pokerscribe && python3 docs/research/runs/s0/menu_error/tally.py ~/mark3-menu/L?.tally.json > ~/mark3-menu/tally.md && head -5 ~/mark3-menu/tally.md
cd ~/pokerscribe && caffeinate -i engine/target/release/lbr6 --against blueprint:$HOME/phase8/six-lean-1/strategy-1024000000.bps --tables $HOME/abstraction/k200 --load map --settings wide-t --deals 200 --seed 1302688 --threads 4 --out ~/mark3-menu/wide-200.json > ~/mark3-menu/wide-200.out 2>&1; tail -1 ~/mark3-menu/wide-200.out
```
The second prints nothing until its end, then a line `LBR6 wide-t against ... (6 players, 200
deals, 1200 hands): ... hands/s on 4 threads`. Write down its hands a second. If it hasn't ended
after 30 minutes, stop it (Ctrl-C) and send the manager that. Then the 2,000 deals (ten times as
long):
```
cd ~/pokerscribe && caffeinate -i engine/target/release/lbr6 --against blueprint:$HOME/phase8/six-lean-1/strategy-1024000000.bps --tables $HOME/abstraction/k200 --load map --settings wide-t --deals 2000 --seed 1302687 --threads 4 --out ~/mark3-menu/wide.json > ~/mark3-menu/wide.out 2>&1; tail -1 ~/mark3-menu/wide.out
cd ~/pokerscribe && python3 docs/research/runs/s0/menu_error/lbr6_sizes.py ~/mark3-menu/wide.json > ~/mark3-menu/wide-sizes.md && head -6 ~/mark3-menu/wide-sizes.md
```

**4. The menu error.** Two processes in the background, together about half a day to a day
(up to two). Start both, one after the other:
```
cd ~/pokerscribe && M=$HOME/mark3-menu && C=$M/L1.jsonl,$M/L2.jsonl,$M/L3.jsonl,$M/L4.jsonl,$M/L5.jsonl && nohup caffeinate -i sh -c "engine/target/release/bank menu --candidates $C --per t2=100 --seed 1302686 --threads 4 --out $M/menu-t.jsonl --solved $M/solved-t.jsonl && echo TURNS DONE" >> $M/menu-t.out 2>> $M/menu-t.err &
cd ~/pokerscribe && M=$HOME/mark3-menu && C=$M/L1.jsonl,$M/L2.jsonl,$M/L3.jsonl,$M/L4.jsonl,$M/L5.jsonl && nohup caffeinate -i sh -c "engine/target/release/bank menu --candidates $C --per r2=100 --seed 1302686 --threads 2 --out $M/menu-r.jsonl --solved $M/solved-r.jsonl && engine/target/release/bank menu --candidates $C --per r2=100,r3=100 --seed 1302686 --threads 2 --out $M/menu-r.jsonl --solved $M/solved-r.jsonl && echo RIVERS DONE" >> $M/menu-r.out 2>> $M/menu-r.err &
```
Check on them now and then (each solved spot adds a line: its seconds, its id, the value drift
and the menu error):
```
cd ~/pokerscribe && tail -n 2 ~/mark3-menu/menu-t.err ~/mark3-menu/menu-r.err && wc -l ~/mark3-menu/menu-?.jsonl && pgrep -fl "bank menu"
```
- The two-player rivers come first and are quick (seconds to minutes each); turns take minutes
  to hours each; three-way rivers 5 to 15 minutes each.
- Done: `~/mark3-menu/menu-t.out` ends with `TURNS DONE` and `menu-r.out` with `RIVERS DONE`.
- To use the Mac for something else, stop both (`cd ~/pokerscribe && pkill -f "bank menu"`)
  and later start both again with the same two commands: they skip every spot already solved and
  redo only the one each was in.
- Stop and send the manager the `tail` above if a process ends without its `DONE` line, or if
  one of the two `.err` files gets no new line for 8 hours.

**5. The summaries and the zip.** Seconds.
```
cd ~/pokerscribe && M=$HOME/mark3-menu && engine/target/release/bank menu --summary $M/menu-t.jsonl,$M/menu-r.jsonl > $M/summary.txt 2>&1; head -12 $M/summary.txt
cd ~/pokerscribe && M=$HOME/mark3-menu && engine/target/release/bank buckets --solved $M/solved-t.jsonl,$M/solved-r.jsonl --tables $HOME/abstraction/k200 --out $M/buckets.jsonl > $M/buckets.txt 2>&1; tail -3 $M/buckets.txt
cd ~/pokerscribe && python3 -c "import json, os; from tools.s1b_menu.job import count_kinds; M = os.path.expanduser('~/mark3-menu'); print(json.dumps({f'L{i}': count_kinds(f'{M}/L{i}.jsonl') for i in range(1, 6)}))" > ~/mark3-menu/kinds.json && cat ~/mark3-menu/kinds.json
cd ~/pokerscribe && git rev-parse --short HEAD > ~/mark3-menu/commit.txt && (cd ~/mark3-menu && zip -q -r ../mark3-menu-results.zip . -x 'L?.jsonl') && ls -l ~/mark3-menu-results.zip
```
`kinds.json` counts each lineup's kept spots by kind (`t2`, `r2`, `r3`), for the weighting into
bb/100 (`README.md`, "Reading"). The `buckets` line ends with `the check: ... 0 of them played
unlike`; any other number (and a line saying the tables are not the blueprint's) means the wrong
tables: send the manager
`buckets.txt` with the zip. Send `~/mark3-menu-results.zip` to the manager (in Finder: Go, Home). It holds everything but
the harvest's candidate files, which stay in `~/mark3-menu` until the manager says otherwise.

## Finishing a run the cap stopped

Only when the cloud run (`LAUNCH.md`) ended without `"event":"done"` and Kevin says to finish it
here. Its results are in `~/s1b-menu/results` (`LAUNCH.md`, step 6): the harvest, the tally, the
LBR6 runs and every shard that finished. Nothing is harvested or sampled again: the same
unsharded command as step 4, given the run's results as its output, counts the spots already
solved and solves only the places left, in the same order, so the result is the one the run
would have given. Build first (step 1's first two commands), keep the Mac plugged in with the
lid open, then:

```
cd ~/pokerscribe && R=$HOME/s1b-menu/results && M=$HOME/mark3-menu && mkdir -p $M && ls $R/s1b-menu-L?.jsonl | wc -l && ls $R/s1b-menu-part-*[0-9].jsonl 2>/dev/null | wc -l
cd ~/pokerscribe && R=$HOME/s1b-menu/results && M=$HOME/mark3-menu && if [ -s $R/s1b-menu-menu.jsonl ]; then cp $R/s1b-menu-menu.jsonl $M/menu.jsonl && cp $R/s1b-menu-solved.jsonl $M/solved.jsonl; else cat $R/s1b-menu-part-*[0-9].jsonl > $M/menu.jsonl && cat $R/s1b-menu-part-*-solved.jsonl > $M/solved.jsonl; fi && wc -l $M/menu.jsonl $M/solved.jsonl
cd ~/pokerscribe && R=$HOME/s1b-menu/results && M=$HOME/mark3-menu && C=$R/s1b-menu-L1.jsonl,$R/s1b-menu-L2.jsonl,$R/s1b-menu-L3.jsonl,$R/s1b-menu-L4.jsonl,$R/s1b-menu-L5.jsonl && nohup caffeinate -i sh -c "engine/target/release/bank menu --candidates $C --per t2=100,r3=100,r2=100 --seed 1302686 --threads 4 --out $M/menu.jsonl --solved $M/solved.jsonl && echo MENU DONE" >> $M/menu.out 2>> $M/menu.err &
```
The first prints `5`, then the number of shards that finished (if `0`, skip the second and run
the third: it solves the whole sample from the run's harvest); the second the lines of both
files (equal). Check on it with `tail -n 2 ~/mark3-menu/menu.err && wc -l ~/mark3-menu/menu.jsonl`;
it can be stopped and started again like step 4's (it skips every spot solved). Done:
`~/mark3-menu/menu.out` ends with `MENU DONE`, the last lines of `menu.err` reading `t2: 100 of
100`, `r3: N of 100` (all there are) and `r2: 100 of 100`. Then:
```
cd ~/pokerscribe && M=$HOME/mark3-menu && engine/target/release/bank menu --summary $M/menu.jsonl > $M/summary.txt 2>&1; head -12 $M/summary.txt
cd ~/pokerscribe && M=$HOME/mark3-menu && engine/target/release/bank buckets --solved $M/solved.jsonl --tables $HOME/abstraction/k200 --out $M/buckets.jsonl > $M/buckets.txt 2>&1; tail -3 $M/buckets.txt
cd ~/pokerscribe && git rev-parse --short HEAD > ~/mark3-menu/commit.txt && (cd ~/mark3-menu && zip -q -r ../mark3-menu-results.zip .) && ls -l ~/mark3-menu-results.zip
```
Send `~/mark3-menu-results.zip` to the manager with the cloud run's report (`LAUNCH.md`, step 8):
the weighting reads the kept spots from the run's `s1b-menu-kinds.json`.
