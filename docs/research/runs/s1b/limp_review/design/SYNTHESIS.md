# Item 10: the limp review's synthesis (DRAFT, 23 Dec 2026, $0)

**This is a draft. Still missing**, each with a marked gap in section 7 that says, written before
the result exists, what each outcome would change:

- **item 1, training length** (#297, its helpers #298 and #300): S, M and L2 trained on to 512M in
  the lab;
- **item 5, the remedies screen** (#302): whether a pot-size raise in pots of three or more (MW),
  a larger isolation raise (MI), the router (R) or the last-node rule (M_ln) closes the hole;
- **the x4 split** (`x4_split.py`), on Kevin's Mac: where Route L's +4.61 comes from.

**In since the first draft**: Mark 3's 4,096M passed its fresh formal test and is S1b's base
candidate (#311, open when this was written). Every chance and cost below is now measured against
it, and section 8 answers whether to test Route L's file against it.

Nothing here is launched, rented or paid. No gate, rule, B0 or LBR6 gate changes. Figures are
bb/100 ± one SE unless marked. The arithmetic is `synthesis.py` (output `results/synthesis.txt`).
The trees are S (only the small blind limps: Mark 3), M (any seat limps, merged: Route L) and L2
(`limited:co+btn+sb:2`). The files are R+ (Mark 3 at 1,024M, the old base), 4,096M (Mark 3 at
4,096M, the new base) and L4096 (Route L at 4,096M).

## For Kevin, in one page

**The question.** Should the next big blueprint let seats other than the small blind limp, and if
so, which seats?

**The short answer.** Keep S for now, and train no limping tree yet. Limping is worth a lot of
strength, but the trees that limp have a hole, and the hole is not really about limping: it is
about how every one of our trees plays pots with three or more players. Limping just walks into
more of those pots. A lab test due on the morning of 23 Dec (item 5) says which comes next:

- **A pot-size raise in those pots fills the hole**: train the limping tree with it, about $12.
- **A change to how the finished file is read fills it**: test Route L's file with that change,
  about $1.
- **Nothing fills it**: test Route L's file as it is, about $1. It passes about 1 time in 4.
- L2, the tree with fewer limps, stays on hold behind all of these (about $10), and needs two
  other checks (item 1 and the x4 split) to say it keeps enough of the limps' strength.

**Like you're five.** Our team plays well in most games but is clumsy in crowded ones (three or
more players). Letting everyone limp makes more crowded games, so a bully who hunts crowded games
beats us more often. L2 lets fewer players limp: fewer crowded games, so the bully wins less, but
it is just as clumsy once a crowded game happens. One move the team doesn't know (raising the size
of the pot in a crowded game) might cure the clumsiness. The lab is checking that now. Teaching the
move is better than avoiding the games, if it works.

**Should we test Route L's file again, now that Mark 3's 4,096M passed on fresh deals?** Yes, but
after the lab test reports, not before, and only if the lab finds no repair that needs training.

- *What it costs*: $0.67 to $1.40 (cap $3).
- *Its chance*: strength is safe (about 1.00). The menu exploiter (fcpa6) is the obstacle, 0.33.
  The off-menu exploiter (wide-T) is 0.74. All four conditions together: **about 0.24** (0.18 to
  0.32).
- *Don't expect the same flip.* Mark 3's fail was one noisy reading, and the fresh one put it near
  0. Route L's hole shows up in three separate lab trainings and we know what causes it.
- *Why wait a few hours*: the file doesn't change, so waiting costs nothing, and the lab may hand
  us a better version of the same file to test. One file should get one try, not several.
- *Why not wait longer*: search tables for Mark 3's 4,096M cost about $10. If Route L's file is to
  be tested at all, do it before buying those, or about 1 time in 4 they are bought for the wrong
  file.
- *The catch*: if it passes, the hole is still there (a pass allows it up to a size), and the rules
  would then make a repaired tree beat it on strength, which a repair alone may not do. So if the
  lab says the pot-size raise works, train that first and leave this test out.

**The numbers behind it.**

- **Limps are worth a lot.** L4096 beat Mark 3's file, trained exactly as long, by +4.61 ± 0.45
  (about 10 SE).
- **The hole is real.** The fcpa6 exploiter wins about +8.5 ± 3.1 more against L4096 than against
  the new base (limit 10 on the upper bound). In the lab all of it (110% for M) is in limped pots
  of three or more.
- **L2 dodges the hole, it doesn't fix it.** There L2 loses 2.03 ± 0.11 bb a hand and M
  1.82 ± 0.08; L2 just gets there less often (3.7 to 4.0% of hands against 9.2 to 9.3%).
- **The exploiter's pot-size raise does most of the damage** (M +3.99 ± 0.31 of +7.14; L2
  +1.92 ± 0.21 of +3.21). That shows which size hurts us. It does not show that adding the size to
  our own menu repairs anything; item 5 tests that by training it.
- **The test is one-sided.** fcpa6 copies the base's preflop, so it can never punish S's preflop.
  Exploiters that choose their own preflop find M no easier to beat than S overall in the lab
  (wide-T 29.9 ± 6.6 less, ABR6 10.3 ± 4.2 less).

**Cost and odds, if a training is ever triggered.** With Mark 3's 4,096M as the base there is no
need to train a new S beside the new tree, so the run is one tree instead of two: about **$12** for
MW and **$10** for L2 with every reading (slow case $17 and $14), at most $49 and $38 with the winner
trained on to 16,384M. The chance of passing everything is about **0.6** for MW if the size removes
half the hole and it keeps at least half of the limps' strength, and 0.6 to 0.8 for L2 on the same
strength.

**Two things I had wrong in the first draft.** I said Route L's file "can't pass the gate as
written" (0.07 on fcpa6): I had treated one noisy reading as exact, and the fair figure is about a
third. And I said long-trained files of every kind fail wide-T about half the time: Mark 3's fresh
reading (+0.78 ± 3.52) does not support that.

**What needs your decision** (section 13): that S stays and no limp tree is trained until items 1
and 5 and the x4 split report; one try for Route L's file if the lab leaves it as the best option
(cap $3); the split itself on your Mac ($0); whether to keep Route L's checkpoints past 16 Jan
2027; and, only if L2 is triggered, its one rare spot that loses about 2 bb/100 to a best responder
and that no gate sees.

---

## 1. Claims checked: correct, incorrect or unsupported

**The outside claims** (the external review's four power figures, checked by item 6; the outside
review of 22 Dec, recorded in `../../../../RECHECK_2026-12-22.md`):

| Claim | Verdict | Evidence |
| --- | --- | --- |
| C1: a true +4 passes fcpa6 at 20,000 deals about 43% of the time | **Correct** | 0.427 with Route L's SD (item 6) |
| C2: fcpa6 needs about 50,000 deals for 80% at +4 | **Correct**, on its assumption of no training spread, which the three replicates support | 49,817 deals |
| C3: wide-T needs about 36,000 deals at +10 and 55,000 at +12 | **Correct** with Route L's SD | 35,156 and 54,931; with the training spread (an upper bound) about 80,000 at +10 |
| C4: strength needs about 110,000 hands a table, read twice, at +2 | **Correct** on the SD it used | 106,357; the gate's own direct comparison needs 85,449 |
| "The multiway menu is a suspect, not a finding" | **Correct** | The pot-size raise carries the edge (item 2); repair untested until item 5 |
| Our "training is nearly used up" was too strong | **Correct** | Last doublings +0.92 ± 0.46 (Mark 3) and +0.18 ± 0.47 (Route L): 95% intervals +0.02 to +1.82 and -0.74 to +1.10 |
| An exploiter's win against five copies is shared by them | **Correct** as arithmetic; it does not explain the excess away | One M among four S adds +7.82 ± 1.85, as much as five copies (+5.77 ± 1.43; item 4, R6) |

The outside review's gate suggestions (varied opponents, both seatings, a fixed reference, fcpa6
as a diagnostic) are proposals, not claims of fact; they are Kevin's (`GATE_PROPOSALS_2026-12-22.md`,
none adopted). Section 13 lists how each would bear on this decision, without recommending any.

**The project's own earlier claims**, as the review leaves them:

| Claim | Verdict | Evidence |
| --- | --- | --- |
| "Limps make the agent more exploitable" | **Unsupported** as overall exploitability; **correct** as a local leak | fcpa6 is blind to S's preflop; wide-T and ABR6 with their own preflop find M less exploitable (item 4) |
| L2 "removes about 55% of the excess" (this lane's ALTERNATIVES) | **Correct as a number, incorrect as a fix** | By frequency, not by playing those pots better: H1 holds on four seeds (item 2) |
| "More training won't close the hole" | **Unsupported** (weak evidence) | It compared a k200 file against R+ with a k10 file against S; item 1 tests it |
| The judged S (+8.72 ± 1.23 over R+) is the searcher's strength | **Correct as read, but not the searcher to carry** | It ran the defective multiway setting (`miters=6976/33984/4096`); S_off and S_fix on Mark 3 unmeasured |
| S_pf adds strength | **Incorrect** at full scale | S_pf minus S -0.75 ± 0.56; its case is robustness (lab wide-T -85 ± 7), not strength |
| "Restricting limps is the only remedy that can pass today's gates" (this lane, item 9) | **Unsupported**, superseded | Item 5 trains a menu remedy that could pass |
| "The 2,048M repeat passes with P about 0.9 at 120,000 hands" (this lane, item 7) | **Incorrect** in outcome | +0.79 ± 0.33, z 2.40 (#307). See below |
| "Wide-T exploitability drifts up with training, about +5 a doubling" (this lane, item 7) | **Unsupported** at full scale | Mark 3's 4,096M read +0.78 ± 3.52 on 3.7 times the deals (#311); pooled with A0 for planning +2.9 ± 3.1, against +10 predicted |
| "Long-trained files of every kind fail wide-T about half the time" (this document's first draft) | **Incorrect** | It was built on A0's +10.32. A fresh S at 4,096M now passes with about 0.95 |
| "Route L's file can't pass the gate as written", fcpa6 0.07 (this document's first draft) | **Too strong** | It took +9.27 as exact. With that reading's own SE (3.38) the chance was 0.27 against R+, and is 0.33 against the new base (section 8) |

**This lane's forecast that failed.** Item 7 took the first 2,048M reading (+1.73 ± 0.51) as the
truth. That reading was looked at because it had cleared a bar, so it was likely high (the
winner's curse); the repeat read +0.79 ± 0.33. Pooled only for planning (never for a decision),
the two give about +1.07 ± 0.28. Every probability in this document therefore uses stated
scenarios; where one borrows a reading, it is a reading that was not picked for clearing a bar
(x4 at z about 10; the exploiter readings, all read at once), and the scenario says which. The
first draft then made the opposite slip with the exploiters: it stated its scenarios but gave them
no uncertainty of their own. Every chance below now carries the SE of the evidence behind it.

## 2. What the free experiments established

From items 2 to 4 and 6 (this review), with the earlier diagnosis (#282) and remedies:

1. **The limped multiway leak is real.** LBR6's winnings are real chips; its model errs the same
   way against S as against M (R5: M - S summed over a hand +7.8 ± 4.3, z 1.83); copying the
   target's own preflop doubles it (e2 +11.45 against e1 +5.77 for M); one limping file among four
   non-limpers is enough (R6). (Item 4.)
2. **Limping itself causes the excess, not merging.** E (every limp unmerged) is as exploitable as
   M (M - E -0.18 ± 0.59); 98% is in unraised limped pots. (#282.)
3. **L2 avoids it and does not fix it.** Per hand in limped pots of three or more, L2 loses as
   much as M (+0.21 ± 0.13 more, four seeds); frequency explains M's whole extra loss. (Item 2,
   H1.)
4. **The raise carries the multiway edge, not the first bet.** Without the pot-size raise the
   exploiter loses +3.99 ± 0.31 of +7.14 (M), +1.92 ± 0.21 of +3.21 (L2); swapping its pot-size
   first bet for our sizes costs it +0.01 ± 0.23 and +0.25 ± 0.15. In those pots our trees' only
   raise is all in, so any real raise is read as all in, and after a call the blueprint checks and
   calls to the end. S has the same gap in its own multiway pots. (Item 2; the code, remedies
   PREREG section 2.)
5. **Sensitivity is not repair.** Even without either pot size the exploiter keeps +3.14 ± 0.36
   (M) and +1.03 ± 0.25 (L2) there, which is strategy error (undertraining, buckets or both). No
   training with the size has been read yet. (Item 2.)
6. **A second, smaller source: the isolation raise.** A 3.3 to 3.7bb isolation raise is read as
   2.5bb, and the pot that follows is a quarter too small: +4.58 and +5.62 (M), +2.31 and +2.31
   (L2) bb/100 in those hands. (Item 2.)
7. **Excluded lines.** S's habit of reading others' limps as opens is cheap (at most 1.65 bb a
   time, close to M's 1.25 in the same spots). L2 has one bad gap: the small blind completing
   behind cutoff and button limps, 31.1 ± 5.2 bb each time, worst case 2.07 ± 0.57 bb/100 against
   a best responder, 0.17% of hands, not material at the tuning tables. (Item 3.)
8. **No translation bug.** Every exact reading keeps players, seat, pot and stacks right. (Item 3.)
9. **Deeper stacks make it worse** (200bb: L2 +5.17 and +5.62 against +2.49 and +3.72 at 100bb).
   (Item 2.)
10. **fcpa6's view is one-sided.** It plays the incumbent's preflop: it charges a candidate for
    postflop leaks in pots a different preflop creates and cannot credit a harder-to-exploit
    preflop. wide-T and ABR6 see the other side; for L2 the exploiters disagree (wide-T
    -6.86 ± 6.33, ABR6 +7.85 ± 3.81 and +4.32 ± 3.81). (Item 4.)
11. **The full-scale re-read has the lab's shape.** L4096 minus Mark 3's 4,096M on A0's deals:
    fcpa6 +8.02, wide-T +1.57 (item 4). With 4,096M's fresh readings taken in, +8.5 ± 3.1 and
    +5.3 ± 8.1 (section 8).
12. **The old exploiter sizes were too small.** An equally robust file failed at least one at
    20,000 / 6,000 deals with chance 0.49; at 100,000 / 22,000 / 150,000 a truly better file
    passes the whole gate with 0.81 for about $0.99 a gate. Kevin adopted those sizes (22 Dec).
    (Item 6.)
13. **At 64M the lab can't rank the trees on strength** (L2 - S -0.63 ± 1.79 and -0.92 ± 1.75;
    M - S -1.90 ± 1.84 and -0.79 ± 1.82); limps' strength appears only from 256M in the
    crossover. (Item 2; crossover.)
14. **Training two arms at once saves no compute** (efficiency 1.046 and 1.072), so arms are
    interleaved on one machine. (`BENCH.md`.)

15. **Mark 3's 4,096M is the base** (m4r, #311; a paid test, not one of this review's): over R+
    +1.93 ± 0.39 and +1.55 ± 0.39, fcpa6 +0.00 ± 1.27 (bound 2.49), wide-T +0.78 ± 3.52 (bound
    7.68). The stations table gives 79% and 95% of the gains; it is behind R+ against maniacs
    (pooled -2.35 ± 0.68, reported to Kevin there).

What they did **not** establish: whether a menu change repairs the leak (item 5); whether the leak
shrinks with training (item 1); what share of Route L's +4.61 L2 would keep (the x4 split); how
any of this carries to a searching agent.

## 3. The strongest explanation of the exploiter gap

Three things multiply:

1. **A menu gap in every tree's multiway pots.** After the flop with three or more players the
   trees' only raise is all in. A pot-size raise is read as all in; the blueprint's abstract hand
   then ends while the real one goes on, and it checks and calls down. The exploiter's pot-size
   raise accounts for most of its edge there (finding 4). Heads-up after a limp, the isolation
   raise is under-read (finding 6).
2. **Exposure.** Limping trees reach flops of three or more two to three times as often in the
   lab's self-play (S 8.2%, L2 16.9%, M 23.0%; item 4, R0), and four times as often in the
   diagnosis's count of hands (16% against 4%). L2's smaller excess is this factor alone
   (finding 3).
3. **A one-sided measuring stick.** fcpa6 plays the base's preflop, so it meets every candidate's
   multiway postflop play at the base's rates of entry and never charges S for its weaker preflop
   (finding 10).

Explanations ruled out or weakened: an LBR6 modelling artefact (R5's calibration is the same
against S and M); merging (E equals M); a translation bug (the audit); the need for a table of
copies (R6); card buckets as the main cause (k10 at 64M shows +7.51 ± 1.00, Route L at k200 and
4,096M +9.27 ± 3.38: about the same). Still open: how much of what remains without the pot sizes
is undertraining (item 1), and whether training with the size removes it (item 5).

So the gap is real and local, its main lever is a size our menu lacks in pots of three or more,
and the gate's fcpa6 condition sees it (about half of what an exploiter with the candidate's own
preflop finds: e1 against e2) while seeing none of S's own weakness.

## 4. Uncertainty and risks

- **Lab scale.** Most mechanism figures are at 64M on k10 tables, before limps show any strength
  (from 256M in the crossover). The per-hand loss may shrink with training (item 1).
- **Few trainings.** Two to four per arm. L2's overall excess moved from +1.80 ± 1.36 to
  +4.41 ± 1.38 between seeds; the limped multiway figures are steadier.
- **Sensitivity is not repair** (finding 5): the remedy may fail, move the hole (wide-T's flag) or
  cost strength.
- **The tuning tables reward beating weak bots.** Most of Mark 3's gain with training comes from
  the calling stations (98% of the 2,048M repeat's, 79% and 95% of 4,096M's two). Route L's +4.61
  has not been split by table; the x4 split reports it.
- **The exploiters judge blueprints, not the agent.** Search on top is unmeasured by any
  exploiter at full scale; the judged searcher ran a defective multiway setting.
- **L4096's wide-T excess is barely known** (+5.3 ± 8.1): it rests on one reading at 6,000 deals.
- **A repair may not be promotable.** The gate asks for strength over the base by 2.5 SE. A change
  that only closes a hole gains little at the tables, so once a leaky limping file is the base, its
  repaired twin could fail on strength (section 8).
- **Not identical trainers.** Mark 3 was trained with pruning on the older layout, Route L without
  (`../../blueprint2/PLAN.md`, t6: about 0, no interval excludes 0). The difference sits inside
  +4.61 and inside any new tree's edge over Mark 3's 4,096M.
- **L2's rare gap** (finding 7) is a cost no gate condition sees.
- **ABR6 is not in the gate** (S0.2's 3-player Leduc check failed 3 of 5), so its view of L2
  (worse than S) is evidence, not a rule.
- **Planning values are scenarios.** The share of x4 that L2 keeps, MW's speed and MW's strength
  cost are unknown; every probability below states its scenario.
- **Forecast risk.** Two of this lane's forecasts have been wrong (section 1). The taus for wide-T
  and strength are upper bounds, and the conditions are taken as independent.

## 5. S, L2, M and the remedies, ranked

As candidates to replace Mark 3's 4,096M, by the strength they could bring **and** pass the gate
with. Chances are at the formal sizes against that file (section 11).

| Option | Strength over the base | Both exploiters | All four conditions | Cost to find out | Status |
| --- | --- | ---: | ---: | ---: | --- |
| **MW** (M plus a pot-size raise in pots of 3+) | Up to +4.61 if the size costs nothing; unknown | 0.62 if it removes half the hole | 0.57 to 0.62 keeping half of x4 or more | $12 | **Pending item 5** |
| **M_ln** (L4096's file, last-node read rule) | L4096's, if the rule costs nothing | as MW for the share it removes | as MW | about $1 | **Pending item 5** |
| **L2** | Unknown share of +4.61 (the x4 split) | 0.66 to 0.78; ABR6 worse than S in the lab, wide-T better; the rare gap | 0.61 to 0.71 keeping half of x4; 0.66 to 0.78 keeping more | $10 | Held; triggers in section 6 |
| **M as trained** (L4096) | +4.61 ± 0.45 | 0.24 | **0.24** (0.18 to 0.32) | about $1 | Section 8 |
| R (router: S, but M's play after others' limps) | Only the value of playing others' limps | X3 is S's by construction | not estimated | about $1 | Pending item 5 |
| **S** (Mark 3's 4,096M) | 0 (the reference) | | | $0 | **The base** |
| A fresh S or SW | about 0 | 0.95 | 0.05 or less: nothing to win at the tables | $6 to $10 beside another arm | Only for the architecture question |
| MI, L2W | Unknown | | | | Pending item 5 |

**The ranking**, conditional because the deciding results are not in:

- **If a play-time fix answers (M_ln):** M_ln, then MW, L2, M as trained, S.
- **If only MW answers:** MW, then L2, M as trained, S.
- **If nothing answers:** M as trained (one cheap try), then L2 if its triggers hold, then S.

S stays the base in every case until a candidate passes its gate.

## 6. The recommended configuration

1. **Now ($0):** S stays the tree, and Mark 3's 4,096M is the base. No limp training is launched
   before items 1 and 5 and the x4 split report.
2. **When item 5 reports**, by its result:
   - **Branch A (MW answers, no play-time fix does):** train MW alone, fresh, to 4,096M, and judge
     it against Mark 3's 4,096M. L4096 is not tested first (section 8 says why).
   - **Branch A' (M_ln answers):** test L4096 with the last-node rule, no training, about $1. If it
     fails and MW also answers, branch A.
   - **Branch B (no remedy answers):** test L4096 as it is (section 8). If it fails and L2's
     triggers hold, train L2 alone (L2W if item 5's L2W "adds to L2").
   - **Branch C (none of these passes or triggers):** the limp work stops (section 12).
3. **The searcher's leaf tables on 4,096M** (about $10, then the searcher check) are bought after
   the L4096 question is settled, whichever way: tested, or put aside by branch A.
4. **Selection stage: 4,096M**, fixed by m4r (section 7.3).

**One arm, not two.** The first draft trained a fresh S beside the new tree. The base is now a
finished S file at the same training length with formal readings, and rule `final` judges a
candidate against the base, so a second S arm changes no promotion decision. It would only sharpen
the architecture question (it removes the trainer difference in section 4), for $6 to $10. The same
holds for SW: if the size helps every multiway pot, that is a robustness gain with little to win at
the tables, so SW would pass today's strength condition about 1 time in 20.

**L2 at full scale is held, not planned.** What would justify it, all of: no remedy answers on M
(item 5's outcomes b to e, or j; for b, after Kevin's trade-off call); L4096's own test is failed or
declined; item 1 does not find that L2 grows less than M; the x4 split's kept share (the part of
x4's limp parts on L2's tree) is at least 0.5, or between 1/3 and 0.5 with item 1's outcome a; and
Kevin accepts L2's rare gap (section 13).

## 7. The gaps: what each pending result would change (written before any of them)

### 7.1 Item 1, training length (#297): **[GAP: result not in]**

Its rules (`PREREG_LENGTH.md`, section 9) give, for M, L2 and L2 - M: the gap at each rung
(ahead, behind, no clear difference, within 2), growth from 64M (grows, shrinks, no clear
change), L2's growth against M's (less, more, no clear difference), still rising at the top, and
the exploiter excess X3 (falls, rises, no clear change).

| Outcome | Changes |
| --- | --- |
| a. L2's growth no less than M's, and X3(L2) stays below X3(M) | Supports L2 (one of its conditions) |
| b. L2 grows less than M (rule 3: less) | L2 is off: it trades strength for exploitability. Limps go through a remedy or L4096, or stop |
| c. M's X3 falls with training | The leak is partly undertraining. Adds a cheap test: Route L's file on to 8,192M from its checkpoint, read at the formal sizes (about $13 central, $19 slow), so the checkpoints must outlive 16 Jan |
| d. X3 rises with training (M or L2) | Any limp tree needs a fix: L2W, not L2; L2 ranks below S otherwise |
| e. M doesn't grow (replication fails) | The ladder can't speak to scale; decisions rest on the full-scale facts (x4, its split, m4r); no change to the default |
| f. Still rising at 512M, or no clear result | No change |

It also reads the maniacs table at four lengths, which bears on m4r's finding there, not on limps.

### 7.2 Item 5, the remedies screen (#302): **[GAP: result not in]**

Its rules (`remedies_screen/PREREG.md`, section 6): closes the hole (X3(Y) ≤ 0.5 X3(M) and D3 < 0
at z ≤ -2.5, both seeds), keeps M's strength (not below 0 at z ≤ -2; at 64M this rules out only a
large loss), no new hole off the menu (a wide-T flag), answers = closes + keeps + no flag; B
general if De(SW) < 0 at z ≤ -2.5; the fc6 falsification at 0.75 / 0.25.

| Outcome | Changes |
| --- | --- |
| a. MW answers | Branch A. The 0.5 bar is enough for fcpa6: a remedy must remove about 43% of M's excess to pass it with 0.80 at 100,000 deals |
| a'. ... and B is general (SW) | The size belongs in every future tree's menu; an SW arm beside MW is optional ($6), since it is unlikely to pass on strength |
| b. MW closes but doesn't keep strength | MW's strength cost against L2's is a trade-off for Kevin (safeguard 1); branch B becomes eligible |
| c. MW closes with a wide-T flag | Revise: the size moved the hole; no full-scale MW; a different size set first |
| d. MW doesn't close | The menu is not the main cause; branch B |
| e. fc6 falsifies B (X3_fc(M) ≥ 0.75 X3(M)) | As d, whatever MW shows |
| f. MI answers | The iso size joins the trained arm only after a $0 lab check of the combination; no untested combination at full scale |
| g. R answers | A full-scale router (Mark 3's 4,096M routed to L4096) can be gated with no training, about $1; it keeps only the value of playing others' limps, which the x4 split measures |
| h. M_ln answers | Branch A': L4096 with the last-node rule, gated with no training, about $1 |
| i. L2W adds to L2 | Branch B's training uses L2W |
| j. Nothing answers | Branch B |

If both g and h answer, only one of them is tested: h if the x4 split says most of x4 is in our own
limps, g if it is in playing others'.

### 7.3 Mark 3's 4,096M on fresh deals (m4r): **result in (#311)**

It passed all four conditions (finding 15). By the table written before the result:

| Outcome, as written | What it changed |
| --- | --- |
| Passes wide-T: selection at 4,096M | Done (section 6) |
| Passes all four: Mark 3's 4,096M becomes the base candidate and rule 2's comparator; its searcher needs its own leaf tables | Done: every chance and cost here is against it |
| Fails wide-T; fails strength or fcpa6 only | Did not happen |

### 7.4 The x4 split (on Kevin's Mac, $0): **[GAP: not run]**

`x4_split.py` reports L2's kept share = kept / (kept + lost) over x4's limp parts, by its fixed
groups (PREREG amendment 2), per table and by who limped. It assumes L2 would play like L4096 where
its tree has the line and like Mark 3 where it doesn't, so it is a guide, not a measurement of L2.

| Outcome | Changes |
| --- | --- |
| Share ≥ 0.5 | Supports L2 (one of its conditions) |
| Share between 1/3 and 1/2 | Weak support: L2 needs item 1's outcome a as well |
| Share < 1/3 | L2 is off: most of the limps' value is in UTG and HJ limps or third limpers |
| Most of x4 in hands where only bots limped | The value is in playing others' limps: the router (item 5 g) is the cheapest test |
| One table gives over three quarters of x4 | The limps' value is mostly against one bot type; reported with gate proposal 1 |

## 8. Should L4096 get a fresh formal test against Mark 3's 4,096M?

**Recommendation: yes, once, cap $3; after the remedies screen reports, before the searcher's leaf
tables are bought, and not if the screen's answer is a repair that needs training (MW).** Priced
only; nothing is planned to launch from here. Its cost is inside the small-run rule, but testing a
file again after it failed is Kevin's decision, as m4r was.

### The chance, condition by condition

| Condition | What we expect of L4096 against 4,096M | Bar for a reading | Chance |
| --- | --- | --- | ---: |
| Strength, twice (150,000 hands a table) | +4.61 ± 0.45 (Route L's own reading, 120,000 hands a table) | over +1.01 | 1.00 |
| fcpa6 (100,000 deals) | **+8.5 ± 3.1** | under +7.04 (bound under 10) | **0.33** |
| wide-T (22,000 deals) | +5.3 ± 8.1 | under +11.16 (bound under 20) | 0.74 |
| **All four** | | | **0.24** |

- **Where the expected values come from.** L4096 read +9.27 ± 3.38 and +11.89 ± 8.64 over R+ on
  A0's deals, 4,096M +1.25 ± 2.84 and +10.32 ± 6.59 on the same deals. The fresh reading put 4,096M
  near 0 on both, so A0's deals were unkind to it, and part of that carries over to L4096's reading
  on the same deals. How much depends on how closely the two readings' errors move together, which
  isn't in the repository: the range is 0.18 (not at all) to 0.32 (closely), with fcpa6 at 0.30 to
  0.34 and wide-T at 0.58 to 0.93.
- **If the true fcpa6 excess were known**: +5 passes with 0.91, +6 0.75, +7 0.51, +8 0.26, +9 0.10.
- **Why Mark 3's flip should not be expected again.** Its wide-T fail was one reading 1.6 SE from 0,
  with no cause established. L4096's fcpa6 excess has the lab's three trainings behind it (+7.41,
  +7.61, +5.77) and a known mechanism (section 3), so 0.33 may be generous.

### The cost

M4's own test took 24 minutes and about $0.60. The readings are the same (10.5 vCPU-hours, plus
about 1 for a reported arena reading); L4096's file is 2.5 times as big, so fewer readings fit in
memory at once: **$0.67 to $1.40, cap $3**. Afterwards, only if it passes, its own leaf tables:
about $29, against about $10 for Mark 3's.

### Before or after the remedies screen?

| | Before | After |
| --- | --- | --- |
| Cost of the order | None saved: the file is fixed and its odds don't change | A few hours |
| If M_ln answers | One try is already spent on the unpatched file | Test the patched file instead: fcpa6 about 0.9 if the rule removes half the hole, against 0.33 |
| If MW answers | A pass (0.24) makes a leaky file the base. MW must then beat it by 2.5 SE at the tables, though closing a hole wins little there | Train MW against Mark 3's 4,096M, where it has up to +4.61 to show |
| If nothing answers | The same test | The same test, now the cheapest way left to the limps' strength |

**Before the leaf tables**, because a pass would change the base: bought first, they are bought for
the wrong file about 1 time in 4 ($2.4 expected on the $10 tables, $6.9 with the searcher check).

**The other view of the MW case, for Kevin**: strength ranks above exploitability in his priorities,
and $1 for a 0.24 chance of +4.61 is cheap beside $12 for a 0.6 chance of up to as much. If he
prefers that order, he should decide first what a repaired tree must beat afterwards.

### What each result would mean

- **Pass (about 0.24)**: L4096 is the base candidate by the rule. It is not repaired: its true
  fcpa6 excess would still be about +5.5. Its search tables cost three times as much. Whether to
  carry it, and what a repair must then beat, is Kevin's decision.
- **Fail (about 0.76)**: that file is done. No extension, no third reading (a file exactly at a
  limit passes one try 1 time in 40, two tries about 1 in 20). The reading still pays: fcpa6's
  excess to ±1.5 instead of ±3.1, which says how much a remedy has to remove.

### If Kevin says yes: how it is read

A readings-only configuration like m4r's (`final` in `tools/s1b_bp2/make_config.py` already takes
Mark 3's 4,096M as the base, but writes the old sizes, which are raised to the formal ones); not `final-l4096.json`, which is against R+ at the old sizes and goes
on to build leaf tables. Both files play the same fresh decks and deals; fcpa6 plays the base's
preflop. m4r's deals are not reused, because 4,096M was chosen for passing on them. Rule `final`,
read once, bars unchanged. Seeds from the manager. With M_ln, the read rule is new to this pipeline,
so a dry run comes first.

## 9. If a training is triggered: the pre-registered design

Updated from `DESIGN_DRAFT.md`, which this replaces where they differ. **Changed since the first
draft and for Kevin's approval with the cap**: one arm, judged against Mark 3's 4,096M.

| | The arm: MW, L2 or L2W |
| --- | --- |
| Menu | `six-lean`; MW and L2W with item 5's B2 lists (a pot-size raise in pots of 3+) |
| Limp rule | merged (MW) or `limited:co+btn+sb:2` (L2, L2W) |
| Everything else | k200 (Route L's sha256s); external-sampling linear MCCFR, linear [7,000,000, 280,000,000], regret floor -3,100,000, compact scale 100; dense, the full average, no pruning; read `never-all-in+near-all-in` |
| Stage files | 1,024M, 2,048M, 4,096M |
| Seed | fresh, allocated at launch |

- **Comparators (no training)**: Mark 3's files at the same stages (1,024M is R+), and Route L's as
  the M reference, reported only.
- **Optional second arm**, only for the architecture question: S or SW, interleaved on the same
  machine (`BENCH.md`), about +$6.
- **Machine**: one c4a-highcpu-64 Spot.

**Readings**, paired, the same decks and deals for every file:

| Reading | At 1,024M and 2,048M | At 4,096M |
| --- | --- | --- |
| The arm against Mark 3's file of the same stage, seven tuning tables, replayed 6 times | 60,000 hands a table (screening) | **150,000**, and a repeat on fresh decks |
| The arm against Route L's file of the same stage, reported | 60,000 | 150,000 |
| One seat among five of the base (the arena), reported | | 3,000,000 deals |
| LBR6-fcpa6 De against the base, `--by-line`, fcpa6 on the base's preflop | 20,000 deals | **100,000** |
| LBR6-wide-T De against the base, `--by-line` | 6,000 | **22,000** |
| Self-play counts (limp rates, flops of 3+) | yes | yes |
| ABR6; BR6 | reported only, if S0.2's gate has passed; BR6 on the selected file | |
| Per table, seat, line, players at the flop, who limped | every figure | every figure |

Both files of every exploiter comparison are read on fresh deals (about $0.07 more than reusing
m4r's rows). The per-line rows need a small change to `job.py`, which doesn't pass `--by-line` yet.

**Rules** (fixed before launch):

- **Calibration stop** (first 30 minutes): speed under 0.6 of central, memory over the machine's
  limit less a margin, or a checkpoint over 300 s.
- **Futility** at 1,024M and 2,048M: stop if y + 2.5 SE < -2.0 against Mark 3's file of the same
  stage. Exploiters reported, not a stop.
- **Selection** at 4,096M: rule `final` against the base (y and its repeat ≥ 2.5 SE, De + 1.96 SE
  < Te on both exploiters). Otherwise the base stays.
- **No second chance**: a file that fails a condition is not read again; a later stage file of the
  same arm is a new candidate only under a rule written before it.
- **The architecture call** ("limps are better than no limps") is kept apart from the file. One
  training can't make it: SE_arch = sqrt(SE_eval² + 2 sigma_t²), sigma_t from the crossover. A
  second seed is asked for only if the file passes and Kevin wants the claim about the tree.
- **Held-out validation**, once, on the selected file (`HELD_OUT_TABLES`), reported.

**Safeguards.**

- *Trade-offs (1)*: one arm and one seed (no claim about the tree, only about the file); the
  trainer difference with Mark 3 (about 0 by t6); no search in the experiment (unmeasured); L2's
  rare gap (about 2 bb/100 against a best responder, seen by no gate condition: **to Kevin**); MW's
  speed and strength cost (assumed; measured by the calibration and the readings).
- *Free check (2)*: items 1 and 5's lab readings against the tuning tables and both exploiters;
  plus a k10 run of the exact arm spec to 64M against both, if it differs from the screen's.
- *Coverage (3)*: strength on the seven tuning tables (rule bots), held-out tables once; fcpa6
  covers the menu's lines at the base's preflop; wide-T covers off-menu sizes and its own preflop,
  limps behind limps included. Not covered: search, people.
- *Independent review (4)*: over $10, so a fresh session reviews the plan and the job code first
  (L2 alone is at the line; reviewed all the same).
- *Dry run*: a local dry run at k10 of the changed job, including a resume.

## 10. Cost: minimum, expected, maximum

Training rates from Route L's record (M 278,917 to 318,572 iterations a second, S / M 1.37) and
`PLAN.md`'s S speeds; readings at m4r's rate for the tables (5.0 vCPU-hours for two reads, faster
since #291) and item 6's for the exploiters; c4a-highcpu-64 at $1.60 an hour. MW's speed is an
assumption (M's times 1.10, slow 1.25) until item 5 or the calibration measures it.

| | MW alone | L2 alone | MW + SW | L2 + S |
| --- | ---: | ---: | ---: | ---: |
| **Now** | $0 | $0 | $0 | $0 |
| Minimum once launched: calibration stop / futility at 1,024M | $1.6 / $2.6 | $1.6 / $2.1 | $1.6 / $4.0 | $1.6 / $3.4 |
| **Expected**: to 4,096M, central | **$12.0** (7.5 h) | **$10.1** (6.3 h) | $18.4 | $16.1 |
| The same, slow | $16.7 (10.5 h) | $13.9 (8.7 h) | $26.4 | $22.2 |
| The winner on to 16,384M, central / slow | +$22.8 / +$32.0 | +$17.1 / +$23.6 | +$22.8 / +$32.0 | +$17.1 / +$23.6 |
| **Maximum** (slow, with the continuation) | **$48.8** | **$37.5** | $58.5 | $45.8 |
| Suggested cap, to 4,096M | $20 | $17 | $32 | $27 |

The continuation is a separate cap later. If a pass always led to it, the expected total would be
about $26 for MW and $22 for L2 (chance 0.6 and 0.7, central). A second seed costs about the first
training again. The chance of any launch depends on items 1 and 5, which this draft does not guess.

**The whole path by branch**, central: B's first step $1 (section 8); A' $1; A $12; B with L2 after
a failed L4096 test $11.

Smaller steps: Route L's file on to 8,192M, read at the formal sizes, $13.4 central and $19.2
slow (only after item 1's outcome c); the x4 split $0 on Kevin's Mac.

## 11. Pass probabilities

Item 6's model with its final inputs (SD a deal 478 fcpa6, 669 wide-T, 156 strength; tau 1.16,
5.04, 0.66), against Mark 3's 4,096M, at the formal sizes. A reading passes fcpa6 below 7.04, wide-T
below 11.16 and strength above 1.01. Trees not trained yet carry the evidence's SE and the spread
between trainings.

| Candidate (scenario) | fcpa6 | wide-T | Both |
| --- | ---: | ---: | ---: |
| M as trained (L4096; section 8) | 0.33 | 0.74 | 0.24 |
| A fresh S (0 and 0) | 1.00 | 0.95 | 0.95 |
| L2 at the lab's share of M's excess, 0.47 (first two replicates) | 0.90 | 0.87 | 0.78 |
| L2 at 0.57 (all three replicates) | 0.79 | 0.84 | 0.66 |
| MW removing 25% / 50% / 75% of M's fcpa6 excess, none of its wide-T | 0.58 / 0.87 / 0.99 | 0.71 | 0.41 / 0.62 / 0.70 |

| All four conditions, if the tree keeps this share of x4 | 0 | 25% | 50% | 75% | 100% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strength over the base, read twice | 0.05 | 0.46 | 0.92 | 1.00 | 1.00 |
| L2 (0.57 to 0.47) | 0.03 to 0.04 | 0.30 to 0.36 | 0.61 to 0.71 | 0.66 to 0.78 | 0.66 to 0.78 |
| MW removing half the hole | 0.03 | 0.28 | 0.57 | 0.62 | 0.62 |

What moved since the first draft: against R+ with wide-T scenarios of +10 to +12, L2 was put at 0.28
to 0.49 and wide-T was the limit for every arm. With 4,096M's fresh reading wide-T is a smaller
worry, and fcpa6 (for M) and the share of strength kept (for L2 and MW) decide.

## 12. Abandon, revise and expand

- **Abandon limps outside the small blind** (S stays; limp work stops; Route L's files kept as
  the reference): before any training, if no remedy answers, L4096 fails or is declined, and L2's
  triggers don't hold; after a run, if the arm is stopped for futility, or y ≤ 0 at 4,096M, or it
  fails an exploiter by more than one SE of its Te.
- **Revise**: the arm ahead on strength but failing an exploiter by less than one SE of Te (a remedy
  arm, or a later stage file as a new pre-registered candidate; never a re-read); MW closes but
  costs strength or flags wide-T (item 5 b, c); X3 rises with training (item 1 d: the fix becomes
  a condition for any limp tree).
- **Expand**: the arm selected, so the curve rule (ROADMAP 2.10) decides the continuation to 16,384M
  under its own cap; a second seed if Kevin wants the claim about the tree; a second remedy (MI's
  isolation size) only if the arm is selected and the isolation lines stay material in its readings.

## 13. Decisions for Kevin

1. **Agree that S stays and no limp tree is trained** until items 1 and 5 and the x4 split report.
   $0.
2. **One formal test of Route L's file against Mark 3's 4,096M, cap $3**, asked for when item 5
   reports and only in the branches section 8 names (as it is if nothing answers, with the
   last-node rule if that answers, not if MW is the answer). Chance about 0.24 as it is.
3. **The order of the searcher's leaf tables**: after decision 2 is settled, so they are built on
   the file that stays the base.
4. **The x4 split on your Mac** (the files are there; $0; the manager runs it). An administrative
   dependency, recorded once here. Optional beside it, also $0 there: the exact SE of L4096 minus
   4,096M from A0's and Route L's rows (the difference itself is known, +8.02 and +1.57). It would
   narrow the 0.18 to 0.32 range but not change the recommendation.
5. **Route L's checkpoints** (two of 88 GB, about $10 a month with the stage files) are due for a
   decision on 16 Jan 2027. They matter only for item 1's outcome c (the $13 continuation). The
   stage file L4096 itself is needed for decision 2.
6. **Only if L2 triggers: its rare gap.** About 2 bb/100 (2.07 ± 0.57) against a best responder,
   seen by no gate condition: over the line of safeguard 1, so yours before L2 is adopted.
7. **Only if a branch triggers: its cap and the one-arm design** (sections 9 and 10), with the four
   safeguards.
8. **The gate proposals** (#309, none adopted) bear on this decision as follows; no recommendation
   is made here. Proposal 4 (fcpa6 as a diagnostic) would leave M as trained to wide-T alone (0.74);
   proposal 1 (varied opponents) would judge limp files beyond the rule bots; proposal 3 (a fixed
   reference) would keep a repaired tree's comparator from moving to a leaky one, the problem in
   section 8's MW case.

## 14. What changed from this lane's earlier drafts

- **Since this document's first draft (commit df7d35a)**: the base is Mark 3's 4,096M; its own
  mistakes on L4096's odds and on wide-T are corrected (section 1); section 8 is new; the design is
  one arm instead of two; the strength readings are priced at the rate since #291; the exploiters'
  deals are fresh for both files instead of reusing m4r's; expected cost $12.0 and $10.1 instead of
  $29.1 and $26.4 (with their second seeds).
- `DESIGN_DRAFT.md` planned S against L2 next; it is **held**, with the triggers in section 6.
- `ALTERNATIVES.md`'s rank 1 (the 2,048M repeat, P about 0.9) failed; its rank 3 (more deals) was
  adopted by Kevin; "restricting limps is the only remedy that can pass" is superseded by item 5.
- `FALLBACK.md`'s wide-T drift is not supported at full scale (its outcome note).
- The judged S's defective multiway setting and S_pf's null at full scale are recorded (section
  1); neither changes the limp recommendation, but both mean no searcher result is assumed here.
