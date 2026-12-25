# Why is the outside bot ahead, and should we build on its file?

24 December 2026, $0, reading only. Our best file R4 is **1.41 ± 0.15** behind its file B (`full_size/RESULTS.md`, #346). Results are in
bb/100. Theirs are divided by 10 from their unit and have 95% ranges. Paths marked T are in their code at commit `6a11d9b`.

**In short:** more training explains it best of what is known, and we can do that ourselves. Building on B is allowed and possible, but
it's a week of work, and B can't be trained any further. Train our own file first.

**Corrected later on 24 December**, after the first real exam (#353). This page said that limps from every seat bring us closer to B. **They
didn't.** Among five of B, bb/100 over R+: R4 **+0.84 ± 0.25**, L4096 (limps from every seat) **-0.57 ± 0.32**. Also new: our adapter can't
see when B has no stored answer (`AS_BASE.md`), so "it always had one" was never shown. The rows below say so now.

## 1. Why are they ahead?

| | Theirs (B) | Ours (R4) | Best evidence |
| --- | --- | --- | --- |
| **Rounds**, counted alike (one pass a player) | 20 billion: 8.4 a stored situation. 600 core-hours | 4.1 billion: 3.0 a situation. 205 core-hours | **Ours: 4 times the rounds, +0.75 ± 0.12.** Theirs, bigger tree: 2.4 times, +0.38 ± 0.10 (T `docs/RESULTS.md:3543`) |
| Early rounds count less; bad moves skipped | First 3.5%; after 1.7% (T `docs/TRAINING.md:32`) | First 1.7%; after 0.9% | Nobody measured it |
| Average strategy after the flop | About 53 snapshots, none from the first 7% (T `sharingan-1/blueprint/src/snapshot.rs:3`) | Every visit | Ours, lab: no difference in matches (-0.01 ± 0.59), but BR6 wins 19 to 43 from snapshots and 4 to 6 from ours (`../phase8b/s1a/NO_WORSE.md`) |
| Numbers in the file | One byte a chance, nothing cut (T `compact.rs:19`, same folder) | Two bytes, nothing cut | Nobody measured it |
| Card groups | 169, then 200 a street. Flop, turn: spread of final strength. River: against 8 kinds of hands (T `sharingan-1/abstraction/src/tables.rs:8`) | 169, then 200. Flop, turn: which groups come next. River: the same | Recipes never compared. Ours cost us 0.26 ± 0.06 on turn and river |
| **Calling before the flop** | Every seat (T `arena/bench/src/bp.rs:65`) | Small blind only | **Didn't bring us closer.** Among five of B our tree with limps is about 1.4 behind R4, and 0.25 ± 0.12 behind it among all four strong files (first real exam, #353). The trial's +0.55 had only two strong files |
| **Bet sizes** | Opens to 2, 2.5, 3.5, 6 big blinds; then two sizes, then one. After the flop: half pot, pot; raises of a pot. All in always | Opens to 2.5; then one size. Two players: three sizes. **Three or more: one, and raises only all in** | Ours, lab: other trees gave 0 to 1.2 among strong files (the audit) |
| Unknown sizes | The nearer known size, by a formula | The same formula, with a draw | Theirs: an attacker won 2,601, after a repair 70 ± 15 (T `docs/RESULTS.md:3553`) |
| Playing | The stored chances. None stored: a rule on hand strength | The stored chances | Our matches counted no missing answer, but our adapter can't see one |

**The best candidate: rounds.** Five times the rounds is worth perhaps 0.4 to 0.8, so about half of the 1.4. **Limps are out:** they pay against weaker
players (+3.33 ± 0.15 over R4), not against B. The rest may be in the bet sizes, the card groups or the average. Nobody has tested which.

**Free test for rounds: about 9 hours on 4 cores.** One lab training (10 card groups, today's trainer), saved at 220 million rounds (3 a situation, as R4) and
at 1.1 billion: 7 hours. Then both files play strangers on the same deals. If five times the rounds brings less than 0.4, rounds aren't the answer.

**Free test for the tree: about 5 hours on each of four machines.** Repeat `../tree_choice/`: our chosen bigger tree (MWI) against the same with three openings, and
with two bet sizes in pots of three or more. Each about doubles the tree, so it must earn a clear gain. One machine alone can't see 0.3.

## 2. What would building on their file take?

**1. The licence.** The download page has one line, `license: apache-2.0`, and no licence or notice file. The code's repository has both ("Copyright 2026 Marko
Kraemer"). It lets us "reproduce, prepare Derivative Works of [...] and distribute the Work". Using or changing the file ourselves asks nothing. Passing it on, changed or
not, asks us (section 4) to "give any other recipients [...] a copy of this License", let changed files "carry prominent notices", and keep the copyright and `NOTICE` texts. The page
says about real-money sites: "Do not use it for that." *Unclear:* whether that one line covers the weights as firmly as the code, and whether a converted file is a
"Derivative Work" (treat it as one).

**2. What is in it.** Only the final chance of each move, under a scrambled key. **Nobody can train on from it**: that needs `blueprint.bin` and
`snapshots.sum` (T `docs/TRAINING.md:40`), and neither is on their pages. B again from nothing: 9.5 hours of 64 cores, $14 to $22 (it wants at least 85 GB), only to get B again.

**3. What our parts need from it:**

| | (a) Ask their program, as the exam does | (b) Our own reader |
| --- | --- | --- |
| Speed | Up to 0.6 ms of a core a question, one hand each | A look-up in memory |
| Matches, exam | Works today | Works |
| Council: thousands of questions a decision | Too slow: seconds | Works |
| fcpa6, wide-T: 1,200 hands at once | Perhaps $10 a test (rough guess) | Works |
| Search on turn and river, two players | Too slow | Should work |
| Search on the flop | No | **No.** Its tables take 118 GB for R+, and their tree has 43 times as many places where a turn starts |
| BR6 | No | **Not as it is.** It trains inside the whole tree |

**Not into our format.** Ours stores the whole tree: 28.4 billion situations for theirs (counted again on 25 December; 26.6 billion and 114 GB stood here, with a wrong size for the small blind's first raise), 121 GB. Their file holds only the 2.4 billion that training met,
28.3 GB. **Better: our own reader for the file as it is.** To write: the reader, their numbering of situations, their reading of unknown sizes, their rule for missing answers, and
their card groups in our format. The proof: the same chances as their program on a million questions, then #346's match again, the same to the last digit.

**4. The plan.** *Unnecessary:* the bigger tree's training (up to $25) and R4's search tables. *Harder:* the exam loses its stranger. Their bigger files can't replace it: they use the
same card groups, so they are relatives by our rule. And BR6's limit couldn't be read, so the owner would have to decide what takes its place.

**5. The price** (my estimates, except what is measured):

| | Build on B | Train our own further |
| --- | --- | --- |
| Work and money | 5 to 6 days of one session, $8 to $12 | 1 day. 20 billion rounds: $11 on today's tree, $15 on the bigger one |
| Gain among strong files | **+1.41 ± 0.15 over R4, measured** | +0.3 to +0.7 from rounds, a guess. Limps add nothing here |
| Later | No training. Their biggest file, about 0.7 better, could use the same reader | Can go on. Search, BR6 and the stranger stay |

**The three biggest risks.** (1) **Weaker players:** measured since: 0.68 ± 0.32 behind R4 at our weaker tables (`AS_BASE.md`). Against calling stations it has no stored answer for 34% of its decisions, at our tables for 0.2 to 0.3%. (2) **Attackers:**
its author's own attacker wins 231 ± 8 from the sister file SHARINGAN-1 (T `docs/TRAINING.md:91`), and ours haven't tried B. (3) **A file we can't improve**, on a licence that rests on one line.

**Recommendation.** Train our own bigger tree first, with about 20 billion rounds if the free test says that rounds still pay, and keep B as the stranger. If the new file is still more than about
0.7 behind B in the exam, build the reader, never the conversion. Before that, let B play our weaker tables by way (a), free, in a day: if it does badly there, drop the idea.

**What I don't know:** which difference really makes the 1.4 (part 1 compares, it doesn't test), what their card groups are worth, how B does against weaker players and our
attackers, how fast our reader would be, and whether the author would share the training state.
