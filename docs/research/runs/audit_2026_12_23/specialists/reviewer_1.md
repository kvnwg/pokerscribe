Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Critic 1: fact check of REPORT.md and APPENDIX.md

23 December 2026, 09:55 to 10:20 UTC. Line numbers are those of REPORT.md as saved at 09:54 (340 lines) and
APPENDIX.md as saved at 09:40 (333 lines). [PENDING] lines and CAPITAL_GAPS were skipped. Figures are bb/100 ± one SE
unless they say otherwise. "A/" is the audit folder, "R/" is /home/user/pokerscribe.

**What I did.** Read the request, both drafts, the notes, the six reviewers' reports and the raw outputs of x6 to x15.
Recomputed the judged search run from its 210,000-hand raw rows (`critic1/judged.py`), the transfer check of the
practice-against-bots arm, the 122-session cost table, the 16-session cost split, the paid-run total and the roadmap
sums. Read the code behind "Where the records don't match the code". No held-out result was used to judge an agent.

**One slip of mine.** At about 10:06 UTC I ran `git fetch --dry-run` in R/. That is a network call, which my rules
didn't allow. No reference changed, but git kept one pack of downloaded objects
(`.git/objects/pack/pack-42271897...`). I left it alone, because deleting objects is riskier than keeping them.

---

## 1. Errors that change a conclusion

### 1.1 The add-on: four sentences are contradicted by the audit's own later run

| Line | Sentence |
| --- | --- |
| 10 | "At tables matched to real players it gained far less: +79 ± 23 at one kind and +11 ± 24 at the other." |
| 138 | "0 to +80 at tables matched to real players (M, lab), 0 among strong files" |
| 207 | "it costs nothing among strong players because it stays off" |
| 233 | "The add-on does the job everywhere, in about 500 lines" |

On a 512M lab file (`A/x14/s4/runA.jsonl`, `runBC.jsonl`, saved 10:05 UTC, after this draft):

| Table | Hands | Gain, hedged | Gain, no hedge | Gate open on |
| --- | --- | --- | --- | --- |
| Five average players matched to real hands | 68,030 / 82,108 | **-37.8 ± 7.7** | **-91.1 ± 8.5** | 95% of decisions |
| Five unlike players matched to real hands | 66,125 / 78,620 | -1.0 ± 6.7 | -21.9 ± 7.3 | 90% |
| Five copies of another training's file | 38,668 / 39,197 | -5.3 ± 2.7 | -4.9 ± 2.7 | 7.6% |

- The +79 and +11 came from about 9,000 hands each on a base file that itself lost 43 to 63 there. The better base wins
  +14 to +19 there by itself (`runBC.jsonl`, `s3/runB.jsonl`).
- The gate opens on 7.6% of decisions against another training's copies. The report's own test 1 (line 263) allows 1%.
- APPENDIX line 296 says to stop the project if step 2.1 "shows a clear loss at the matched tables". Step 2.1 is on the
  full-size file, so the rule hasn't fired, but this is the nearest evidence there is (z -4.9).
- "It acts only when every opponent still in the hand is at least 95% likely to be weak" (line 151) is true of the code
  and misleading: the choice is "our own file, or one of 300 random weak types". An average player isn't our file, so the
  gate calls them weak.
- What holds: the weak tables. Hedged, mixed +102.8 ± 7.8, stations +663 ± 23, nits +38.8 ± 3.9, tags +37.4 ± 5.5, lags
  +57.4 ± 6.5, maniacs +53.5 ± 9.3, fish247 +121.5 ± 7.3 (the last five on another 512M file). Raw mean about +174.
- **Affected:** line 10, C rank 1, line 207, D row 3, F2, J2 and phase 2.
- **Also not said:** B0's win rate was above file plus add-on at every table outside the simulator's formula where both were
  read on the small file, by 0.9 to 1.7 SE each (hedged where there is a hedged figure): five unlike +62 ± 16 against +17 ± 21 hedged (-10.5 ± 19.7 not), five average -1 ± 12 against -38.5 ± 22
  hedged (-82 ± 22 not), recs +170 ± 38 against +110 ± 56, recmix +128 ± 29 against +69 ± 35
  (`A/x12/b0-*-0.txt`, `A/x10/hq-*.txt`, `A/x11/h30-*.txt`, `A/x6/long-recs.txt`, T10 `r1-V-B0-rec*.txt`; the last two
  on other deals). On the 512M file the hedged add-on makes +14 ± 7 at five unlike, still behind B0's +62 ± 16 (other deals),
  so add-on test 4 (line 266) would fail there today.
- Line 10 also mixes versions. +166 is a raw win rate of the unhedged add-on. +79 and +11 are gains of the hedged one. The
  unhedged one read +52 ± 22 and **-23 ± 23** (line 166), so "0 to +80" in line 138 was never the measured range.

### 1.2 The big exam (S1b) is misdescribed, and the new one is looser where the report says stricter

- Line 9: "The next big test asks "can you beat B0 at tables of weak bots?" That is one skill". S1b has six gated
  conditions, each repeated: a seat among five B0, the four held-out tables against B0, **a seat among five Mark 3 at z
  2.5 or more**, and three attackers (`R/docs/research/ROADMAP.md:527-529`; `runs/s1b/launch/PLAN.md:132-139`). The project
  says the same of itself: "S1b's full gate ... already wider" (`GATE_PROPOSALS_2026-12-22.md`, "What is judged today").
- Line 9: "a bot can catch up with B0 on it by learning the recipe of those bots, while getting **worse** against strong
  players. I trained one that did exactly that". That bot lost 6.1 ± 0.8 among strong copies and gave fcpa6 28.8 ± 9.9
  more than its plain twin, so a bot like it would **fail** S1b's Mark 3 condition. It was read at the seven **tuning** tables, not the exam's four
  held-out ones. Line 202 "Today's seven exam tables" is wrong for the same reason.
- Line 298: "The new exam is stricter on strong opponents". Against S1b, which J1 asks to replace, it is looser. S1b
  requires a win of 2.5 SE among five Mark 3, twice. The new one accepts "No worse than 0.75 below" (line 181). It is
  stricter only than the rule for adopting a base file.
- The report leaves out that for a searching agent the new limits are **-3 and -3** (APPENDIX line 115), and that a
  searcher truly 3 better everywhere still passes only half the time (0.44 under today's base rule, **0.50** proposed, APPENDIX line 135).
  The agent the roadmap ends with is a searcher plus the add-on.
- Line 9: "a bot that is truly better everywhere would almost surely fail (E)", with line 231's "about 1 time in 700".
  These are two different cases. The 1 in 700 is a searcher already 3 ahead of **B0 and Mark 3 on every board**, at a
  searcher's small sizes. Same table: a plain file that far ahead passes **0.78**, a searcher 8 ahead 0.79
  (`A/stats/report.md`, 5.1). The argument that holds is 5.2: from today's place behind B0, a gain under about +16 can't
  pass. Use that one, and drop "1 time in 700" or say what it is.
- What survives: beating B0 at bot tables is one required condition, the project isn't near it, and training for it
  doesn't build general strength.

### 1.3 "More bet sizes ... Already answered" is contradicted by the project's newest result, which neither file mentions

- Line 147: "More training, more card groups, more bet sizes | Under 2 (M) | ... | Already answered". Line 234 puts bet sizes on the
  stop list.
- `R/docs/research/MANAGER.md:77-84` (merged 08:00 UTC today) and `origin/claude/limp-review-remedies`,
  `runs/s1b/limp_review/remedies_screen/README.md`: in pots of three or more, today's menu has **no raise but all in**
  (checked in `engine/crates/abstract_game/src/table.rs:142-150`). Adding one pot-size raise cut what the exploiter gains
  from the limping tree over the no-limp one in those pots from +6.87 ± 0.58 to +2.10 ± 0.58, and made **today's own tree** 2.55 ± 0.95 harder to exploit. Lab scale,
  two trainings an arm, registered before reading.
- Its limits: strength not shown (the no-limp arm -1.69 ± 1.21 at the bot tables), one attacker size, no gain yet against
  wide-T's other sizes. It is open, not answered. The project's own next training would be that tree (about $12).
- The 0.12 covers turn and river decisions only (`experiments.md:8340-8352`). "A perfect attacker already gains only 4 to
  5 on our own menu" can't see a missing size by construction. wide-T, which can, wins about 320.
- Line 232 (stop limps) and line 144 (C7) don't tell the owner that a repair for the limp hole was found today.

### 1.4 The outside team's search result is used for the wrong pots

- Line 140: "another team went from -15 to +9 by fixing the same two faults". Line 219: "Another team hit the same wall.
  ... In big pots, ours still does both things".
- Their own diagnosis (`A/literature/web/sharingan/gh_docs_RESULTS.md:3651`): flop loss by live players was two players -42
  ± 36, three -9 ± 22, four or more -0.4 ± 6 (thousandths of a big blind a hand, 95%), "so multiway flops are NOT the
  problem". Their loss was in **two-player** flops solved by sampling. Ours doesn't sample those.
- So the -15 to +9 is no evidence for a gain in our big pots. APPENDIX line 174 notes that the systems differ, but not this.
  The conversions in APPENDIX lines 168 to 172 are right.

### 1.5 "A perfect attacker gains less than 5" would fail today's best-tested base

- Line 143 and J5 (line 339), APPENDIX line 116 ("BR6's gain under 5"). BR6 against Mark 3's file read +4.67 ± 0.48 and +5.29
  ± 0.48, and with twice the attacker's training **+6.09 ± 0.49 and +5.56 ± 0.49** (`leaderboard.csv`, Mark 3 row;
  `runs/s1b/br6_mark3/results/README.md:25-35`).
- The statistics reviewer proposed 5 as a limit on the **excess over the anchor** (`A/stats/report.md`, 7.2 rule 3).
- The same data make "gains only 4 to 5" (lines 234, 301, APPENDIX 29 and 184) 4.7 to 6.1.

### 1.6 J3 says the adoption rules stay strict. Two of them get looser

- Line 337: "Adopting a new version keeps its strict rules". The proposed rule drops the separate repeat (APPENDIX line 117), and
  its false-pass chance is 0.1% against 0.004% (APPENDIX line 128). The reviewer calls it "easier to pass than today"
  (`A/stats/report.md`, 8.1). CLAUDE.md requires that "the result repeats on fresh seeds".
- Line 99: "Reviews stay for runs over $25". CLAUDE.md's fourth safeguard is $10. J doesn't ask for that change.

### 1.7 The faster trainer is compared with the slower of the project's two memory layouts

- Lines 11 and 94: "37 to 80 times less computing". The trainer reviewer's notes, on the same runs: production used the index
  layout; "Against the dense layout divide by 1.92 (cloud, k200) or 1.6 (k10)" (`A/training/notes.md`, 09:50). That gives
  **19 to 42 times**, and "Perhaps 3 to 5 times at full length (E)" becomes about 1.6 to 2.6.
- The dense layout is built, tested and a setting. The project measured it at 1.92 times in one bench (it needs 35.5 GB;
  `A/training/report_part3.md`, item 1). It isn't in the B table at all.
- The same reviewer: "Not quote 37 to 80 times as the saving for a real run. Those are the first 0.1% of Mark 3's training"
  (`report_part6.md`). One thread, one seed.

### 1.8 "Small lab runs ... get big effects right" (line 80) isn't true of this audit

- The add-on at the five-unlike table read +78.5 ± 22.6 on the 2M file and -1.0 ± 6.7 on the 512M file, same version: a gap
  of 3.4 SE. At the average table +10.8 ± 23.6 became -37.8 ± 7.7 (2.0 SE). Both files are small lab files.
- The process reviewer's wording is "directions right and sizes wrong". Their example: Route L's pre-launch check read the
  fcpa6 excess at +1.20 ± 2.97, full size read +9.27 ± 3.38, over the limit (`experiments.md:10017`, `:10425`; 1.8 SE apart).
- In fairness, others did transfer: search +13.4 to +8.7, merged limps +3.5 to +4.6, odd bet sizes +19.0 to +21.8.
- Nearly every new gain in the report (add-on, play-outs, trainer, practice with bots) is from lab files, so this line matters.

### 1.9 "About three times faster" counts hours, not the thing the report calls the limit

- Line 12: "The real limit is working time", and the only saving claimed there is 1.5 times (line 91). The three times is
  242 h down to 80 h (line 126) by removing lab waiting, the stop and laptop time.
- The process reviewer attacks this themselves: "Faster compute returns results faster, and reading them takes working time. With
  12 sessions the project would stop sooner, not later" (`A/process/report.md`, 5.1).
- My reasoning, not a measurement: the report should say how much work a decision costs after the cuts, or claim 1.5
  to 3.

---

## 2. Smaller errors

| Line | Sentence | What the evidence says |
| --- | --- | --- |
| 21 | "I recomputed the main results from the raw files and they match the records." | Only the judged search run (APPENDIX line 11; I repeated it and it matches). R4, Route L and BR6 are marked R, "not re-derived"; their raw rows aren't in the repository |
| 24 | "Reading odd bet sizes better was worth +21.8 ... four times more training +1.9 (M)" | +21.8 is at bot tables; among copies +0.22 ± 0.29. +1.9 is the better of two readings (+1.93, +1.55), 79% and 95% of it from stations, and the statistics review puts it at t 1.1 for new weak tables (`A/stats/report.md`, 3.2). The new file is **behind** at maniacs in all four readings, -2.35 ± 0.68 (`experiments.md`, 23 Dec). Neither file says so |
| 28 | "That one table is most of the gap." | More than all of it: without stations S is +1.6 a table **ahead** of B0 |
| 30 | "aren't really new" | True of the seven style numbers. Each also does something the tuning bots never do: over-bets, tiny bets, traps, changing style (`tools/simulate.py:108-128`) |
| 31 | "A ten-minute check would have caught it." | True of the solve-quality check (`A/search/report.md`, 6C, an estimate, unlabelled). Reads as if it meant the match among copies just quoted, which took 3,000 deals, about 8 core-hours an arm |
| 32 | "64% of the code we merged isn't used by the best bot or its tests (M, my labels)" | 9% went to the best agent or its gate, so 91% isn't used by it. 64% is what **nothing** uses yet; 27% informed a "no" (`A/process/report.md`, 4). The labels are the process reviewer's |
| 35 | "Real numbers are from 218,797 online hands" | From 2009, at tables of 2 to 10 seats, 62,684 of them six-handed (`DATASET.md`). Only the appendix gives the year; neither gives the seats |
| 43 | "Our bot is closer to real people than any bot it's graded against." | Not than the exam's own `regular` bot on betting: 37% when checked to (real 36%, ours 45%). It fails on raises, 1% (`experiments.md:476-487`). The report never says the project built such a bot |
| 47, 233 | "about a tenth of the money" | Stations only (9%). 21% at the mixed table (`A/search/report.md`, 3) |
| 47 | "It took 248 computer hours to gain +0.92." | 62.9 hours made that reading. The rest tested safety (`A/process/data/l3_results.md:66-150`) |
| 53 | "both ended up where we are (their own numbers)" | They read +8.7 ± 2.7 (95%) and +5.7 for search **among copies**. Ours is +8.7 at bot tables, and unknown among copies (line 81) |
| 60 | "It now matches good two-player bots" | One bot, Slumbot: +33 ± 19 and +13.5 ± 36.7 thousandths of a big blind a hand |
| 68 | Row 1 as a mismatch | True in the code, but the record says so itself: "`make_config --searcher S\|S_pf` still writes it, so no config from it may be launched" (`launch/PLAN.md:75-76`) |
| 70 | "The best agent can be rebuilt from the project" | I found no record that says this (MANAGER, README, ROADMAP, EVALUATION, CLAUDE.md). It isn't in APPENDIX section 11 |
| 119 | "The six-player search plan $599 ... the plan for the big exam $294" | Session titles, not plans. The first **built the searcher**: 213 commits, 1 to 6 December, about 38,000 lines in `engine/crates/search`, plus lab runs and launches. The second: 130 commits, 3 to 9 December (`git log --all --grep=<session id> --numstat`). As written it reads as $893 of planning |
| 12, 238 | "Four fifths of their cost is re-reading themselves" | Re-reading 50% **and storing** 32%, in the 16 dearest sessions. Line 122 says it right |
| 139, 181 | Strong files "from **other** trainings" | There is one besides Mark 3's own run (APPENDIX line 281), and it failed both attackers. A new training ($1 to $11) is needed first. The report doesn't say so |
| 145, 203 | "+8 ± 14 and 0 ± 12. Nothing" | Those errors allow up to +36. The conclusion now has better support: 400,000 hands a table, four other-recipe tables, mean **-1.1 ± 1.8** (T10 `pair_r1.txt`; recmix alone -8.9 ± 3.8). Quote that |
| 151 | "It takes about 8 milliseconds a decision." | From another prototype ("8 to 15 ms when learning", `A/search/report.md:166`). This version's runs took 20 to 34 ms a decision, everything included |
| 158, 207 | "a kind it had never seen" | The model was widened after failing at these same two tables. Line 294 says so; the table and line 207 don't. "not yet a test on an unseen form" (search reviewer) |
| 185 | "stopping points fixed in advance" with 3.3 SE | Fine for files. See 1.2 for searchers |
| 204, 205 | "five strong players", "29 ± 10 more" | Five copies of the lab's plain file, itself 34 behind B0. The lower-noise figure beside it is +15.9 ± 7.4, and wide-T +8.1 ± 14.6 |
| 216 | "At four of our seven tables, its guess of their cards is worse than no guess at all." | Four on every street, five on turn and river: lags -0.57 and -1.20 (APPENDIX line 158) |
| 221 | "more thinking won't help" | An estimate, unlabelled. APPENDIX line 304 plans 32,768 to 200,000 iterations there |
| 231 | "Ours starts about 15 behind on the hardest question" | The plain file on 4 December, not the searcher |
| 232 | "About 40 machine-days" | No basis in any table. The limp rows add to about 28 container-days, counting the crossover ladder; all free runs together are 45. "Machine" elsewhere in the report is the rented 64-core one |
| 259 | "The old plan had the final exam in late January to late February" | No date for it anywhere in `docs/research`. The nearest basis is the process reviewer's estimate that it wouldn't be read by 20 January (section 6). Mark it E |
| 259 | "that exam alone would have cost about $130 to $250" | Only if it passes strength and all attackers run. A failed one costs **$41**, expected $64 to $97 at a true +10 (`launch/PLAN.md:261-274`), and the audit expects failure |
| A12 | "No held-out table was used to judge an agent." | No new run was made there, but line 231 and APPENDIX line 137 rest on the 4 December held-out reading (-14.9 ± 3.5) |
| A42 | "24 to 192 times" | Play-outs accumulate, up to 360 (x6 `main.rs`, `choose`) |

## 3. "Where the records don't match the code", checked at the current commit

| Row | Verdict |
| --- | --- |
| Faulty search setting still written | True: `tools/s1b_launch/make_config.py:70`. The record already says so (above) |
| Pooling tables that share cards | **True.** `tools/compare.py:225` seeds by deal only; `tools/battery.py:168` pools `(table, deck)` as independent; `ROADMAP.md:217` and `:2077` say "Fixed". No setting, no test |
| Best agent can be rebuilt | No such record found |
| Leaderboard | True: five versions, last changed 2 December (cbd6328b) |
| Appendix extra: simulator bots in the arena "Continues" | True: `ROADMAP.md:1684` |
| Appendix extra: hand strength | True: `tools/simulate.py:841`, to the power 2.2 |
| Appendix extra: 08:10 launch | True: `experiments.md:9964` says 08:10; its own finish times (15:25, 15:51) fit 14:29 |

## 4. The owner's request against the report

| Asked for | State |
| --- | --- |
| Memory use, processing bottlenecks, parallel efficiency | **Missing.** Known and unreported: the trainer waits on memory (hash look-ups 34%), dense layout 1.92 times, nobody has measured 64 threads against one (`A/training/report_part3.md`) |
| Caching, checkpointing, reuse of results, incremental evaluation | **Missing**, but for B0's stored results in APPENDIX 0.4 |
| Overfitting and bias | **Thin.** About 60 comparisons on the same seven tables, a bias of +1 to +2.4, and an error for the choice of tables five times the printed one (4,096M: ± 0.28 over deals, ± 1.57 over new tables) are in `A/stats/report.md` 3.2 and 3.5 and in neither file |
| Architecture and modularity | **Thin.** One phrase in APPENDIX 0.4. The architecture review's findings aren't there |
| Decisions already waiting | **Missing.** The four gate proposals of 22 December (`GATE_PROPOSALS_2026-12-22.md`) aren't named, though the new exam takes three and rejects the fourth |
| Development time in the roadmap | Calendar dates only, no session time a step |
| Why existing decisions were made | Thin: a few lines under "Old assumptions" |
| "What would a researcher criticize", "from scratch", twelve months in three, where to spend double | Present |
| Tables B, C, D, E, F with the asked columns | Present |
| Measured against estimated | Mostly done. Unlabelled estimates: lines 31, 80, 221, 236, 259 |

## 5. Claim by claim

Every factual claim in REPORT.md a decision could rest on, by line: **H** holds as written, **C** the number is right but a caveat,
label or comparison is missing, **N** not supported as worded, **U** I couldn't check it (it needs a log that is off limits to me).

**149 claims: 90 hold, 36 are right in value but need a caveat or label, 21 aren't supported as worded, 2 unchecked.**

| Line | Claim | Verdict | Note |
| --- | --- | --- | --- |
| 9 | The exam asks one question, beating B0 at weak tables | N | six gated conditions (1.2) |
| 9 | Training never teaches punishing weak bots | H | self-play only |
| 9 | After the flop the bots almost never raise, real players 10% | C | read at the seven tuning tables, not at the exam's own; its regular bot reads 1% |
| 9 | A bot truly better everywhere would almost surely fail (E) | C | true from today's place behind B0; the 1 in 700 is a different case (1.2) |
| 9 | A bot can catch up with B0 on the exam while getting worse; I trained one | N | it would fail the exam's Mark 3 seat; read on tuning tables |
| 10 | The add-on acts only when opponents look weak | C | true of the code; opens on 90 to 95% of decisions among average players |
| 10 | +166 against B0's +43 | C | right; other deals, unhedged version, stations is 54% of it |
| 10 | +79 ± 23 and +11 ± 24 at matched tables | N | right on the 2M file, overturned on 512M (1.1) |
| 11 | 37 to 80 times less computing early (M, lab) | C | right against the slower layout only (1.7) |
| 11 | The advantage shrinks with length | H | training/notes.md |
| 12 | About three times faster (E) | C | hours only (1.9) |
| 12 | Rented machine ran 14% of the time | H | 91.5 of 655 h |
| 12 | About $5,800 of AI against $173 of computers | H | 4,995 + 773; the paid rows re-added to 173.01 |
| 12 | Four fifths is re-reading | C | re-reading and storing |
| 21 | Matches exact answers on test games | H | phase 3 and 4 records |
| 21 | Recomputed the main results from raw files | N | one of them |
| 22 | +2.5, 254, $3.32 | H | br6_mark3/results/README.md |
| 23 | About $173 since 26 November | H | re-added |
| 24 | +21.8 for reading odd sizes | C | bot tables; +0.22 among copies |
| 24 | Search +8.7 | H | recomputed: +8.72 ± 1.23 |
| 24 | Four times more training +1.9 | C | better of two readings; behind at maniacs |
| 28 | 51 ± 7 behind B0 at stations | H | recomputed: -51.25 ± 7.13 |
| 28 | That table is most of the gap | C | more than all of it |
| 30 | Five base styles inside the tuning range | C | each also does something new |
| 31 | The faulty search setting ran in an $11 test | H | RECHECK, correction 1 |
| 31 | Lost 24.9 ± 7.4 among copies | H | route_l/free_check/diag |
| 31 | A ten-minute check would have caught it | C | the solve-quality check, yes; the check just quoted took 8 core-hours an arm |
| 32 | 64% of code not used by the best bot or its tests | N | 91%; 64% is used by nothing yet |
| 33 | 35 failed runs, none about strength; one of six faults caught | H | architecture review |
| 39 | Real players 36% and 10% | H | recomputed from DATASET.md counts |
| 35 | 218,797 online hands | C | 2009, 2 to 10 seats |
| 40 | Bots 2 to 61% and 0 to 3% | H | x10/shares.txt |
| 41 | Our lab bot 45% and 14% | H | x10/shares.txt |
| 43 | Closer to real people than any bot it is graded against | C | not on betting, against the project's own regular bot |
| 47 | L3 acts only in two-player pots after the flop | H | adapt.rs |
| 47 | About a tenth of the money at stations | H | 9% |
| 47 | 248 hours to gain +0.92 | C | 63 hours for that reading |
| 48 | Finished 30 November, checked 17 December, $0.45 | H | experiments.md |
| 48 | $21 of search work on the weaker file | H | 9.85 + 11.18 |
| 49 | No strong outside six-player bot measured; a free one exists | H | literature review |
| 53 | Two teams, same design | H | literature review |
| 53 | Both ended up where we are | N | their gains are among copies, ours isn't |
| 53 | No reviewed method beats it with six players | H | as the literature review reports it |
| 57 | Trains only against copies of itself | H | mccfr.rs |
| 58 | Nine times longer, 0.5 | H | 1.83e11 against 2e10; +5.09 thousandths a hand |
| 58 | Four times longer, 1.5 to 1.9 | H | experiments.md |
| 60 | Matches good two-player bots | C | one bot, Slumbot |
| 60 | $180 to $420 a run | H | literature review (E there) |
| 68 | Launch tool still writes the faulty setting | C | true; the record already says so |
| 69 | Pooling error not fixed in the code | H | compare.py:225, battery.py:168 |
| 70 | Record says the best agent can be rebuilt | N | no such record found |
| 71 | Leaderboard stops on 2 December | H | cbd6328b |
| 77 | Training closed 2 of 15, search 9 | H |  |
| 78 | Trigger read once at 0.44 | H |  |
| 79 | Among copies flatters bots that assume copies | H | purification, +2.49 against BR6 +254 |
| 80 | Lab runs get big effects right | N | often, but a +79 vanished on the better lab file (1.8) |
| 81 | Search among copies unknown | H | multiway_fix/RESULTS.md |
| 82 | $43 saved, 5 to 9 days lost (E) | H | process review |
| 90 | 60-hour stop; L3 seven days sooner (E) | H | process review |
| 91 | 1.5 times more work (E) | H | basis in APPENDIX 10 |
| 92 | 300 times less computing for bot tables (M, lab) | H | 270 to 390 |
| 92 | Full scorecard in 25 minutes for $1 (E) | H | process review |
| 93 | 5 to 9 days (E) | H |  |
| 94 | 3 to 5 times at full length (E) | C | 1.6 to 2.6 against the dense layout |
| 95 | Minutes instead of $11; rivers only | H | search review 6 |
| 96 | $134 to $50 to $100 (E) | H | stats review 6 |
| 97 | 2 to 9 hours a run (E) | H | process review |
| 98 | 43 minutes to 12 (E) | H | process review |
| 99 | Reviews stay for runs over $25 | C | a proposal that changes a rule ($10 today) without saying so in J |
| 100 | 2.4 times fewer hands (M, lab) | H | 1/0.41 |
| 106 | 10,582 of 10,583 fixed decisions | H | architecture review |
| 107 | False passes 2.2% to 2.8% | H | stats review 6 |
| 117 | 122 sessions, $4,995 | H | re-added: 4,995.41 |
| 118 | My own session $773 | U | its log is off limits to me |
| 119 | The search plan $599, the exam plan $294 | N | session titles; the first built the searcher |
| 120 | Limp work about $730 | C | 707 to 733 without the crossover ladder and reviews; 1,072 with them |
| 122 | 81% and 19% | H | recomputed: 81.2 and 18.9 |
| 122 | 125 wake-ups at about $2 | U | same log |
| 126 | 100, 60 and 20 of 242 hours; 80 left | H | process review 5.3 |
| 138 | +50 to +800 at very weak tables | H | and it holds on 512M: +37 to +663 |
| 138 | 0 to +80 at matched tables | N | -23 measured in the same table; -37.8 on 512M |
| 138 | 0 among strong files | N | -5.3 ± 2.7 among another training's copies |
| 140 | River fix about +1 (E) | H | search review |
| 140 | Another team, -15 to +9, same two faults | N | theirs was in two-player flops (1.4) |
| 141 | +6.7 ± 1.5 and +6.7 ± 1.7 | H | x7 |
| 143 | Attacker under 5; $1.70 a file | N | today's base reads 4.7 to 6.1; $1.70 is per run on two files |
| 144 | +3 to +7 at tables with limpers | H | +3.5 lab, +4.6 and +7.5 full size |
| 145 | 0 at new kinds, -6 among strong | C | now -1.1 ± 1.8 over four tables |
| 147 | More training and card groups under 2, answered | H |  |
| 147 | More bet sizes, already answered | N | contradicted by the multiway raise screen (1.3) |
| 151 | 95% likely to be weak | C | one of 300 random types, or our own file |
| 151 | About 8 milliseconds | N | another prototype's figure |
| 157 | Calling stations +833 ± 81 | H | x6 |
| 158 | Loose amateurs +296 ± 63 | H | x6 |
| 158 | A kind it had never seen | C | true of its types; the model was widened after failing at these tables |
| 159 | +252 ± 43 | H | x6 |
| 160 | +197 ± 24 | H | x6 |
| 161 | +155 ± 33 | H | x6 |
| 162 | +104 ± 10 | H | x6 |
| 163 | +62 ± 32 | H | x6 |
| 164 | +50 ± 16 and +42 ± 24 | H | x6 |
| 165 | +52 ± 22 | H | x10; overturned on 512M |
| 166 | -23 ± 23 | H | x10 |
| 167 | +6 ± 7 | H | x6 |
| 168 | +8 ± 30 | H | x9 |
| 169 | 0, never switched on | H | x6 |
| 181 | Exam limits 0.75 and 2 | C | -3 and -3 for searchers, not said |
| 185 | 3.3 standard errors | H | stats review 7.2 |
| 191 | Faulty search passes today, fails the new rule (E) | H | stats review 7.3 |
| 192 | Passes 99%, fails | H |  |
| 193 | Fails, fails | H |  |
| 194 | 37%, nearly always | C | files; a searcher truly +3 goes from 0.44 to 0.50 |
| 198 | Same computing time, one hand in ten | C | 764 against 908 seconds |
| 202 | +45 ± 4; -34 ± 4 to +3 ± 5 | H | T10 raw files |
| 202 | Today's seven exam tables | N | tuning tables |
| 203 | +8 ± 14 and 0 ± 12, nothing | C | right conclusion, too loose a test; better figures exist |
| 204 | -6.1 ± 0.8 | H | r1-one-V-among-E.json |
| 205 | 29 ± 10 | C | lower-noise figure +15.9 ± 7.4 left out |
| 207 | Costs nothing among strong players, it stays off | N | open on 7.6% among another training's copies |
| 215 | 13 ± 5%, 4 ± 1%, 0.4 seconds | H | 15 real spots |
| 216 | Worse than no guess at four of seven tables | C | five on turn and river |
| 217 | Reads a limp as a raise | H | table_play.rs:906-954 |
| 219 | In big pots ours still does both things | H | six.rs, compute_ranges |
| 219 | 6 to 50 times less thinking | H | 200,000 over 33,984 and 4,096 |
| 221 | More thinking won't help on the turn | C | an estimate, unlabelled |
| 221 | About 20 milliseconds | H | 420 s for 23,527 decisions |
| 223 | The paid test uses the small river setting | H | searcher_check/PLAN.md |
| 231 | About 1 time in 700 (E) | C | searcher's sizes |
| 231 | Ours starts about 15 behind | C | the plain file on 4 December |
| 232 | About 40 machine-days | N | 28 container-days with the crossover |
| 233 | Does the job everywhere | N | (1.1) |
| 234 | Only 4 to 5 on our own menu | C | 4.7 to 6.1 |
| 234 | 0.12 and 0.26 | C | turn and river only |
| 235 | -0.75 ± 0.56; 85 ± 7 | H | recomputed; experiments.md |
| 239 | Half the noise and most of the training gain | H | 51%; 79% and 95% |
| 240 | 2,900 words a dollar | H | process review |
| 241 | $10 tables rebuilt for every base | H | searcher_check/PLAN.md |
| 259 | Total $60 to $145 (E) | H | sums to 56 to 143 |
| 259 | Old exam in late January to late February | C | no date in the project's records; an estimate without its label |
| 259 | That exam $130 to $250 | C | $41 if it fails |
| 283 | Runs out around 27 December (E) | H | process review |
| 294 | -17 ± 87 and -124 ± 77 | H | search review |
| 296 | 230 ± 170 for 50 hands; +583 ± 116 | H | x8 |
| 297 | 18% of decisions, +8 ± 30 | H | x9 |
| 298 | Stricter on strong opponents | N | looser than S1b (1.2) |
| 299 | +62 ± 16 and -1 ± 12 | H | x12 |
| 301 | +69 to +115 | H | x7 |
| 302 | 75 to 45 times | H | training/notes.md |
| 337 | Adopting keeps its strict rules | N | (1.6) |

Appendix tables checked against the raw files as well: sections 2, 3, 4, 5 (back-test), 6 and 10 match, apart from lines 29, 42,
68 (the hedge was chosen after seeing the unhedged result, said there but not in the report), 116, 137 and 184 above.

## 6. How to repeat the main checks

- Judged search run: `python3 critic1/judged.py critic1/judged/s1b-r0s-judged/results`.
- Add-on on 512M: `A/x14/s4/runA.jsonl` rows 1 to 4, `A/x14/s4/runBC.jsonl` rows 7 and 8, `A/x14/s3/runA.jsonl`.
- Transfer of practice: `git show origin/claude/audit-pop-scratch-c:scratch/pop/results/T10/pair_r1.txt`; the mean of
  real-average, real-five, recs and recmix is -1.15 ± 1.76.
- Multiway raise: `git show origin/claude/limp-review-remedies:docs/research/runs/s1b/limp_review/remedies_screen/README.md`.
- What the dear sessions produced: `git log --all --grep=01UoYu8sR7a3M5MM3D3nFdXg --numstat` (213 commits).
- Cost split: `A/process/ai_parts.tsv` at $4, $20, $0.20, $8 and $5 a million: 49.6% read, 31.6% stored, 18.6% output, 0.3% input.
