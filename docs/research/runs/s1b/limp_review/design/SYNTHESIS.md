# Item 10: the limp review's synthesis (23 Dec 2026, $0)

**Closed on 24 December 2026: everything it waited for is in, and the answer is in [`../README.md`](../README.md).** By section 9.1's rule, written before the results, the pick is MWI. The text below stays as it was written on 23 December: a draft, with its open
items and the prices of that day. What item 1 changes in it is listed in `../../blueprint2/limp_remedies/length/README.md`.

**This is a draft. Still missing**, each with what its outcomes would change written before the
result exists:

- **the remedies' next rung** (#302, `RUNG.md`): part A (does the repair hold against other raise
  sizes; both fixes together, MWI) and part B (strength at 256M). Section 9 says which tree each
  outcome picks;
- **item 1, training length** (#297, its helpers #298 and #300), at 512M (section 7.1);
- **the x4 split** (`x4_split.py`): it can't run on Kevin's Mac (disk), so it is priced as an
  add-on to a later paid reading (section 7.4).

**In since the last draft**: item 5, the remedies screen (#302, at 686de763; section 7.2). A
pot-size raise in pots of three or more closes the hole it was built for.

Nothing here is launched, rented or paid. No gate, rule, B0 or LBR6 gate changes. Figures are
bb/100 ± one SE unless marked. The arithmetic is `synthesis.py` (output `results/synthesis.txt`);
the trees' full-scale sizes are in `results/sizes_k200.md`.

| Name | What it is |
| --- | --- |
| S, M, L2 | who may limp: only the small blind (Mark 3); anyone, merged (Route L); cutoff, button and small blind, at most two |
| SW, MW, L2W | the same with a pot-size raise added in pots of three or more |
| MWI | MW with isolation raises that grow with the limpers |
| R | the router: Mark 3's file, with Route L's answering after an opponent limps |
| R+, 4,096M, L4096 | files: Mark 3 at 1,024M (the old base), Mark 3 at 4,096M (**the base**), Route L at 4,096M |

## For Kevin, in one page

**The question.** Should the next big blueprint let seats other than the small blind limp, and if
so, which seats?

**The short answer.** Yes, probably, if it is also taught the move it was missing. Don't pay yet:
two free lab checks finish first (about the night of 24 Dec). If they hold up, the training worth
paying for is one tree: everyone may limp, with the pot-size raise (MW), or with both fixes (MWI).
About **$17 to $19**. Until then Mark 3's 4,096M file stays the base.

**Like you're five.** Our team was clumsy in crowded games, and limping makes more crowded games. A
bully won by using one move we had never been taught. In the lab we taught the team that move, and
the bully now wins far less, even though we still go to just as many crowded games. So we don't
have to avoid them. Two things to check before we pay for the big version: is the team only ready
for that one move, or for similar ones too? And does it still win as much as before?

**What the lab found** (small trainings, two each):

- **The raise closes most of the hole.** What the exploiter gains in pots of three or more fell from
  +6.87 to +2.10 ± 0.58, on both trainings.
- **It is a real repair.** The tree meets those limped pots as often as before (9.1% of hands) and
  loses about half as much in each.
- **The hole was never only about limps.** The same raise makes the no-limp tree 2.55 ± 0.95 harder
  to exploit too.
- **There is a second hole the raise doesn't touch**: when someone limps and gets raised by an
  unusual amount. Raises that grow with the number of limpers cut it by more than half (one
  training, looked at after the fact). MWI has both fixes.
- **Not shown yet**: that limps keep their strength with the raise. No limping tree beats S in
  trainings this short.

**Should we still spend $1 testing Route L's file as it is? No, not now.** I said to do it only if
the lab found no repair that needs training, and it found one. That file has a 1 in 4 chance, and
if it passed, its own repaired version would have to beat it at the tables, where a repair wins
little. It comes back only if the repair fails the next checks.

**What about the router** (Mark 3's file, with Route L's answering when an opponent limps)? It needs
no training and costs about $1 to read. But today's exploiter tests **never limp first**, so they
would play it exactly like Mark 3's file and pass it without testing the new part. It needs an
exploiter that limps beside them (I propose one in section 8.2). In the lab that exploiter won
+1.23 ± 0.44 more from the router than from S. I would not buy it now: at best it is a small gain,
and MW does the same job.

**Cost and odds.**

| Tree | To 4,096M, central / slow | At most, trained on to 16,384M | Passes everything, if it keeps half the limps' strength | ... three quarters or more |
| --- | --- | ---: | ---: | ---: |
| MW | $18.8 / $25.6 | $69.6 | 0.64 | 0.70 |
| **MWI** | **$17.4 / $23.7** | $65.7 | 0.64 | 0.70 |
| L2W (the cheap fallback) | $10.3 / $13.9 | $37.5 | 0.77 | 0.84 |

L2W passes more easily but gives up the limps from the first two seats, so it can win less.

**A mistake of mine to correct.** I priced MW at $12.0 yesterday. That assumed a 128 GB machine, and
MW needs about 181 GB when it saves its file. On the machine that fits it is $18.8.

**What needs your decision** (section 13): nothing today. Next, when the lab checks are in: the
training's cap ($28 for MWI, $31 for MW, $17 for L2W); before that, Route L's checkpoints (due 16
Jan 2027) and whether a tree with an unproven strength cost may be trained at all.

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
| "The multiway menu is a suspect, not a finding" | **Correct when made**; now a finding at lab scale | The pot-size raise carries the edge (item 2), and training with it removes most of it (item 5) |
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
| "Restricting limps is the only remedy that can pass today's gates" (this lane, item 9) | **Incorrect** at lab scale | MW, with every limp kept, leaves fcpa6 +0.81 ± 1.05 over S in total (item 5) |
| "The 2,048M repeat passes with P about 0.9 at 120,000 hands" (this lane, item 7) | **Incorrect** in outcome | +0.79 ± 0.33, z 2.40 (#307). See below |
| "Wide-T exploitability drifts up with training, about +5 a doubling" (this lane, item 7) | **Unsupported** at full scale | Mark 3's 4,096M read +0.78 ± 3.52 on 3.7 times the deals (#311); pooled with A0 for planning +2.9 ± 3.1, against +10 predicted |
| "Long-trained files of every kind fail wide-T about half the time" (this document's first draft) | **Incorrect** | It was built on A0's +10.32. A fresh S at 4,096M now passes with about 0.95 |
| "Route L's file can't pass the gate as written", fcpa6 0.07 (this document's first draft) | **Too strong** | It took +9.27 as exact. With that reading's own SE (3.38) the chance was 0.27 against R+, and is 0.33 against the new base (section 8) |
| "MW costs $12.0 to 4,096M" (this document's second draft) | **Incorrect** | Priced on a 128 GB machine; MW's export needs about 181 GB. $18.8 on the machine that fits (section 10) |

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
5. **Sensitivity is not repair, so it was tested.** Even without either pot size the exploiter keeps
   +3.14 ± 0.36 (M) and +1.03 ± 0.25 (L2) there, which is strategy error (undertraining, buckets or
   both; item 2). Finding 16 has the training that tests the repair.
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

16. **The pot-size raise on our own menu repairs most of the leak** (item 5; lab, two trainings).
    The excess in flops of three or more (X3) falls from +6.87 ± 0.58 (M) to +2.10 ± 0.58 (MW), and
    from +3.78 to +0.09 ± 0.55 for L2 (L2W). Reach is unchanged (9.08% against 9.15%); the loss a
    hand falls from 0.77 to 0.42 bb. In limped pots +3.85 ± 0.28 of +7.04 is left. SW is 2.55 ± 0.95
    less exploitable than S, so the fix isn't about limps.
17. **A second hole, in limp-raised pots** (item 5, after the fact, one training, wide-T): over S,
    M +56.1 ± 4.6, MW +58.8 ± 4.6, MI +22.3 ± 3.4. It doesn't show in wide-T's total, because M
    gives up less elsewhere (M -13.0 ± 9.4 in all).

What they did **not** establish: whether the repair holds against raises of other sizes, and what it
costs in strength (item 5's rung); whether the leak shrinks with training (item 1); what share of
Route L's +4.61 L2 would keep (the x4 split); how any of this carries to a searching agent.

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
4,096M +9.27 ± 3.38: about the same). Item 5 confirms the first factor by training: with the size on
the menu the loss a hand halves at the same exposure. Also ruled out by it: checking and calling
down after the misread (M_ln, which plays on, changes those pots by -0.07 ± 0.07). Still open: how
much of what is left is undertraining (item 1), and whether the repair is the missing training or
the misread size (`SPLIT.md`, registered on #302).

So the gap is real and local, its main lever is a size our menu lacks in pots of three or more,
and the gate's fcpa6 condition sees it (about half of what an exploiter with the candidate's own
preflop finds: e1 against e2) while seeing none of S's own weakness.

## 4. Uncertainty and risks

- **Lab scale.** Most mechanism figures are at 64M on k10 tables, before limps show any strength
  (from 256M in the crossover). The per-hand loss may shrink with training (item 1).
- **Few trainings.** Two to four per arm. L2's overall excess moved from +1.80 ± 1.36 to
  +4.41 ± 1.38 between seeds; the limped multiway figures are steadier.
- **The repair may be specific to its size.** MW was taught a raise of one pot, which is exactly
  fcpa6's raise. Against wide-T's other sizes, on one training, it is no better than M in flops of
  three or more (X3 +11.61 ± 4.05 against +12.42 ± 4.29; the difference -0.81 ± 4.76 says little
  either way). The gate's fcpa6 condition can't tell a general repair from a learned answer.
- **The raise may cost strength.** Its three arms all sit below S at 64M (MW -2.02 ± 1.29, L2W -1.46 ±
  1.25, SW -1.69 ± 1.21), none clearly. MW could be 4 behind M and the screen would not have seen it.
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

| Rank | Option | Strength over the base | Both exploiters | All four conditions | Cost to find out | Status |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 1 | **MWI** (M, the raise, growing isolation raises) | Up to +4.61 if the fixes cost nothing; unknown | 0.70, taking MW's fcpa6 for it | 0.64 to 0.70 keeping half of x4 or more | $17.4 | Lab training conditional on part A |
| 2 | **MW** (M and the raise) | as MWI | 0.70 | 0.64 to 0.70 | $18.8 | **Answers the screen**; part A and B running |
| 3 | **L2W** (L2 and the raise) | Unknown share of +4.61 (item 1's preliminary 256M: L2's lead over S is about 0.6 of M's) | 0.84; the rare gap | 0.77 to 0.84 | $10.3 | **Answers the screen**; the cheap fallback |
| 4 | R (router: 4,096M, L4096 after an opponent's limp) | Only the value of opponents' limps | 1.00, untested | about 0.6 on the lab's reading | about $1 | Passes the screen as written; section 8.2 |
| 5 | **S** (Mark 3's 4,096M) | 0 (the reference) | | | $0 | **The base** |
| 6 | M as trained (L4096) | +4.61 ± 0.45 | 0.24 | 0.24 | about $1 | Falls away while a repair is alive; section 8.1 |
| 7 | SW (S and the raise) | about 0; unknown | 0.95 | 0.04 | $9.7 | A more robust S, but today's gate asks for strength |
| | L2, MI, M_ln | | | | | Dropped: L2W beats L2 (-3.69 ± 0.56); MI alone fails the hole's rule; M_ln is worse than M |

MWI is above MW because it costs less, needs less memory, searches cheaper ($28 of leaf tables
against $37) and closes both holes if its lab training repeats what MW and MI do apart. That is an
expectation, not a reading. By expected gain at the tables MWI and MW lead (0.70 of up to +4.61
against L2W's 0.77 of about half that); per dollar they are about level with L2W.

S stays the base in every case until a candidate passes its gate.

## 6. The recommended configuration

1. **Now ($0):** Mark 3's 4,096M is the base. Nothing is trained or bought for limps until the
   rung's parts A and B are in; item 1's 512M bears only on L2W.
2. **Then one tree**, picked by section 9's table: MWI if it reads well, else MW, else L2W, else none.
   One arm and one seed, judged against Mark 3's 4,096M.
3. **The searcher**: its plan (`../../searcher_check/PLAN.md`) recommends reading strength on R+
   first, which needs no new leaf tables, "once #302 is read". That fits this one: leaf tables on
   4,096M ($7.64) would be lost if a new tree becomes the base, so they wait for the tree to be
   settled.
4. **Selection stage: 4,096M**, fixed by m4r (section 7.3).
5. **L4096's retest is off** while a repair is alive (section 8.1). **The router** is not bought now
   (section 8.2).

**One arm, not two.** The base is a finished S file at the same training length with formal readings,
and rule `final` judges a candidate against the base, so a second arm changes no promotion decision.
SW beside MWI (+$9) would answer "do limps still pay once everyone has the raise?", which the lab's
part B answers for $0.

## 7. What each pending result changes

### 7.1 Item 1, training length (#297): **[GAP: the registered reading, at 512M, not in]**

Its rules (`PREREG_LENGTH.md`, section 9) give, for M, L2 and L2 - M: the gap at each rung
(ahead, behind, no clear difference, within 2), growth from 64M (grows, shrinks, no clear
change), L2's growth against M's (less, more, no clear difference), still rising at the top, and
the exploiter excess X3 (falls, rises, no clear change). The table was written before item 5
reported; the right column now applies to the trees with the raise.

| Outcome | Changes |
| --- | --- |
| a. L2's growth no less than M's, and X3(L2) stays below X3(M) | L2W is a full alternative to MWI and MW, at 0.6 of the cost |
| b. L2 grows less than M (rule 3: less) | L2W is only the last fallback: it gives up strength that grows with training |
| c. M's X3 falls with training | What the raise leaves may shrink by itself at 4,096M. No change of tree |
| d. X3 rises with training (M or L2) | The lab's 64M repair may be too small at 4,096M: part B's "still closed" must hold before any training |
| e. M doesn't grow (replication fails) | The ladder can't speak to scale; decisions rest on the full-scale facts (x4, m4r) |
| f. Still rising at 512M, or no clear result | No change |

A preliminary look on #297 (256M, three seeds, not the registered reading, and nothing is decided on
it): M ahead of S by +2.18 ± 0.27 and growing, L2 by +1.29 ± 0.39 with no clear growth. It points to
b.

### 7.2 Item 5, the remedies screen (#302): **result in, at lab scale**

Two trainings an arm, 64M, 10 buckets. By the table written before the result:

| Outcome, as written | Happened? | Figure |
| --- | --- | --- |
| a. MW answers | **Yes** | X3 +2.10 ± 0.58 against M's +6.87 ± 0.58 (0.31 of it, bar 0.5); D3 z -7.6, both seeds; strength against M -1.28 ± 1.39 (z -0.92); no wide-T flag |
| a'. ... and B is general (SW) | **Yes** | SW less exploitable than S: De -2.55 ± 0.95, z -2.69 |
| b. MW closes but doesn't keep strength | No | but the screen can only see a large loss |
| c. MW closes with a wide-T flag | No | X3 for wide-T +11.61 against M's +12.42 (one seed) |
| d. MW doesn't close | No | |
| e. fc6 falsifies B | No | without its bets and raises the exploiter keeps 0.18 of the excess: they are the source |
| f. MI answers | **No**, but | X3 +5.65 ± 0.55 (0.82 of M's): fails this hole's rule. It cuts the second one (below) |
| g. R answers | **Yes, as written** | X3 +3.67 ± 0.29 of M's +13.14 ± 0.65 against an exploiter that limps like M; strength over S +1.04 ± 0.85. Section 8.2 says why "as written" isn't enough |
| h. M_ln answers | No | worse than M: +0.74 ± 0.17 for the exploiter |
| i. L2W adds to L2 | **Yes** | X3 -3.69 ± 0.56, z -6.5; +0.09 ± 0.55 over S; strength kept (-0.03 ± 1.33 against L2) |
| j. Nothing answers | No | |

In total, not only in pots of three or more (which is what the gate's fcpa6 condition reads), MW is
+0.81 ± 1.05 over S and L2W -0.56 ± 1.00, against M's +5.33 ± 1.04. **Limps still have a cost**:
against SW, the no-limp tree with the same raise, MW is +3.36 ± 1.04 and L2W +2.00 ± 1.00. The gate
doesn't see that, because its base (Mark 3's file) has no such raise.

**What stays open.**

- **(i) The repair off its own size is unproven.** MW was tested against exactly the raise it was
  taught. Against wide-T's other sizes, on seed 1, its X3 is no lower than M's (+11.61 against
  +12.42). Part A reads it on seed 2 with twice the deals.
- **(ii) A second hole.** In pots limped and then raised, wide-T wins over S: M +56.1, MW +58.8, MI
  +22.3 (after the fact, one seed). MWI is trained only if seed 2 repeats MI's part.
- **(iii) No limping arm beats S in strength at 64M** (M -0.74 ± 1.29, MW -2.02 ± 1.29, L2W
  -1.46 ± 1.25). The case for limps rests on the longer lab trainings and on Route L's +4.61, both
  without the raise.

### 7.3 Mark 3's 4,096M on fresh deals (m4r): **result in (#311)**

It passed all four conditions (finding 15): selection is at 4,096M, and that file is the base
candidate and rule 2's comparator. The other outcomes written down did not happen.

### 7.4 The x4 split: **[GAP: not run, and not on the Mac]**

It needs both full-scale files and 1,400 shards beside them, and the Mac doesn't have the disk. **As
part of a later paid reading it costs about $0.40 to $0.60**: 4 to 11 minutes of replay on 64 cores
(840,000 hands at 20 to 50 a second a process, a rate measured on lab files) and about 10 minutes to
fetch the files. `x4_split.py` runs as it is; it needs the Python bindings on the machine and a dry
run first.

What it would still decide: the part from pots only opponents limped is the router's strength at
full scale, before paying to read it; and L2's kept share is L2W's.

| Outcome | Changes |
| --- | --- |
| Pots where only opponents limped give +1.0 or more | The router is worth its reading (strength chance 0.8 or more) |
| ... less than +0.7 | It is not (0.3 or less) |
| L2's kept share ≥ 0.5 | Supports L2W as an equal of MWI and MW |
| L2's kept share < 1/3 | L2W is off: most of the limps' value is in UTG and HJ limps or third limpers |
| One table gives over three quarters of x4 | The limps' value is mostly against one bot type; reported with gate proposal 1 |

It is not worth a run of its own now: nothing in section 9's choice waits for it.

## 8. The two files we could test without training

### 8.1 L4096 as it is: not now

**By the rule written before the screen, the test falls away, and I still agree with it.** The screen
found a repair that needs training (MW). If L4096 passed (about 0.24), a file with the hole still
in it (a true fcpa6 excess of about +5.5 even after a pass) would become the base, and MW or MWI
would then have to beat it by 2.5 SE at the tables, though a repair wins little there. Against Mark
3's 4,096M the same tree has up to +4.61 to show.

**What would bring it back**: section 9 ends in "none" because the repair failed. Then it is again the
cheapest way to the limps' strength, and it is Kevin's decision, as m4r was. For that day:

| Condition | What we expect of L4096 against 4,096M | Bar for a reading | Chance |
| --- | --- | --- | ---: |
| Strength, twice (150,000 hands a table) | +4.61 ± 0.45 | over +1.01 | 1.00 |
| fcpa6 (100,000 deals) | **+8.5 ± 3.1** | under +7.04 (bound under 10) | **0.33** |
| wide-T (22,000 deals) | +5.3 ± 8.1 | under +11.16 (bound under 20) | 0.74 |
| **All four** | | | **0.24** (0.18 to 0.32) |

Cost $0.67 to $1.40, cap $3. The range is how closely the errors of L4096's and 4,096M's old readings
on the same deals move together. Mark 3's flip should not be expected again: its wide-T fail was one
reading 1.6 SE from 0 with no cause established; L4096's fcpa6 excess has the lab's trainings and a
known cause behind it. One try, on fresh deals for both files, no extension: a file exactly at a
limit passes one try 1 time in 40, two about 1 in 20.

### 8.2 The router: Mark 3's 4,096M, with L4096 after an opponent's limp

`route:strategy-4096000000.bps;route-l-4096000000.bps;all`. It never limps first; when someone else
does, Route L's file plays the rest of the hand. No training.

**Coverage, bluntly: the gate would pass it without testing it.** fcpa6 plays the base's preflop, in
which only the small blind limps, and wide-T never chose to limp first (in the lab R minus S was
exactly 0.00 over 6,000 deals). So neither ever reaches the half of the router that is new. Both
conditions would read De = 0 with no error, a pass by construction. A formal reading as the rules
stand tests the router's strength and nothing else.

**What the lab's limping exploiter says.** With M's own preflop, so that it limps as M does, fcpa6
wins +1.23 ± 0.44 more from the router than from S (z 2.8), and +3.67 ± 0.29 in flops of three or more.
So against someone who limps well, answering with M's tree is slightly **worse** than S's habit of
reading a limp as a raise. The gain (+1.04 ± 0.85, not clear) comes from bots that limp badly.

**What should stand beside the gate, proposed only:**

| Reading | Size | Proposed bar | Chance |
| --- | --- | --- | ---: |
| **Limp exploiter** (condition): fcpa6 with L4096's own preflop, against the router and against 4,096M, the same fresh deals | 100,000 deals | De + 1.96 SE < **5** | 0.94 |
| The same against L4096 itself, reported | 100,000 | none: shows the exploiter does find M's hole at full scale | |
| An exploiter that limps every hand it can (`force:` lines from UTG, HJ, CO and BTN), router and 4,096M, bb a limped hand, reported | $0 in the lab first | none yet: no figure exists to set one | |

The bar is half of fcpa6's 10 because this exploiter limps first in only a minority of its hands
(11 to 16% a seat in the lab), so the same leak shows up smaller over all hands. Expected De +2.0 ±
1.0, SE 0.62. It is a bar for this kind of agent, not a change to the gate; Kevin's to set.

**Strength.** The router plays the base's hands card for card unless an opponent limps, so its error is
smaller and its bar is about +0.66 instead of +1.01:

| Opponents' limps give this share of x4 | 10% (+0.46) | 15% (+0.69) | 25% (+1.15) | 50% (+2.31) |
| --- | ---: | ---: | ---: | ---: |
| Strength passes twice | 0.05 | 0.29 | 0.94 | 1.00 |

On the lab's own +1.04 ± 0.85 the chance is about 0.60; with the limp exploiter's 0.94, **about 0.56
for everything**. An older lab study found the gain at equal training no larger than 0
(`../../../phase8b/s1a/LIMP_APPROX.md`, P2 -0.16 ± 0.84), so 0.56 may be generous.

**Price of one formal reading**, the limp exploiter included: **$0.68 to $1.44**, cap $3; with the x4
split first, about $0.50 more.

**Recommendation: don't buy it now.** Its likely gain is about +1 against bots that limp, search has
not been checked on a two-file agent and would need both files' leaf tables ($8 and $29), and a tree
that limps itself also knows how to play opponents' limps. It becomes worth $2 if section 9 ends in
"none": then the split first, and the router only if opponents' limps give +1.0 or more.

## 9. If a training is triggered: the pre-registered design

### 9.1 Which tree (written 23 Dec 2026, before the rung's part A or B was read)

Everything below uses `RUNG.md`'s own readings and rules (#302, at fae8870e, no part read).

**Step 1, from part A** (wide-T on seed 2; MWI at 64M):

| Part A says | Then |
| --- | --- |
| W2-a: the repair **does not hold** off its own size | **None for now.** MW, MWI and L2W share the raise, so all three are off (L2W by inference: part A doesn't read it). The gate's fcpa6 could still pass them, on the one size they were taught, which is why I wouldn't lean on it. Next is a $0 lab arm with a second raise size |
| W2-a **not settled** | Go on to step 2, and tell Kevin with the cap that the repair may be specific to its size |
| W2-a **holds** | Go on to step 2 |
| MWI closes the hole, closes the second hole, keeps M's strength, no wide-T flag | First choice **MWI**, then MW |
| MWI not trained (W2-b didn't repeat), or it fails any of the four | First choice **MW**; MWI is off |

**Step 2, from part B** (256M, one seed). The first choice Y stands if **all** hold:

1. it doesn't "lose M's strength" (T(Y) - T(M) above z -2);
2. the hole is "still closed" at 256M (X3(Y) ≤ 0.5 X3(M), D3 z ≤ -2.5);
3. it is ahead of S at the tables (T(Y) above 0). The gate asks for strength over an S file; a tree
   that isn't ahead at 256M has no case for $17;
4. SW isn't clearly better (T(Y) - T(SW) above z -2).

The first line that fits decides:

| Outcome | Choice | Cost, central / slow |
| --- | --- | --- |
| L2W passes all four, item 1 says a, Kevin accepts L2's rare gap, and L2W's strength at 256M is at least the first choice's | **L2W** instead of the first choice: as strong, easier to pass, cheaper | $10.3 / $13.9 |
| MWI is first choice and all four hold | **MWI** | $17.4 / $23.7 |
| MWI fails 1, 2 or 3 and MW passes all four | **MW** | $18.8 / $25.6 |
| MW is first choice and all four hold | **MW** | $18.8 / $25.6 |
| MW and MWI both out; L2W passes all four, item 1 doesn't find L2 growing less than M, and Kevin accepts L2's rare gap | **L2W** | $10.3 / $13.9 |
| Condition 4 fails, and SW is itself ahead of S at z ≥ 2 | **SW**: the raise pays and limps don't | $9.7 / $13.1 |
| Condition 4 fails, and SW isn't ahead of S | **None** (S stays): SW would be harder to exploit but passes today's strength condition about 1 time in 20 | $0 |
| Anything else | **None** (S stays) | $0 |

Ties and doubts: MWI before MW (cheaper, both holes). If part B is in for MW but not yet for MWI,
wait for it; it is free. If the container ends before part B, nothing is trained on part A alone.

**What these readings can't do.** Part B has an SE of about 0.8 on one training, so "doesn't lose M's
strength" sees a loss of about 2 and no less. A smaller loss is found only by the full-scale gate,
which would then fail the file for its strength: the money at risk is the whole run.

`SPLIT.md` (is the repair the missing training, or only reading the raise right?) changes no choice
here. It says which sizes to add next.

### 9.2 The run

| | The arm |
| --- | --- |
| Menu | `six-lean` with `flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/-`; MWI also `pre_hu` and `pre_mw` `2.5x+1.5l,a/3x,a/2.25x,a/a`, `open_sb=3x+1.5l,a` |
| Limp rule | merged (MW, MWI) or `limited:co+btn+sb:2` (L2W) |
| Everything else | k200 (Route L's sha256s); external-sampling linear MCCFR, linear [7,000,000, 280,000,000], regret floor -3,100,000, compact scale 100; dense, the full average, no pruning; read `never-all-in+near-all-in` |
| Stage files | 1,024M, 2,048M, 4,096M |
| Seed | fresh, allocated at launch |
| Machine | MW and MWI: one c4a-highmem-64 Spot (512 GB); L2W: one c4a-highcpu-64 Spot (128 GB) |

- **Comparators (no training)**: Mark 3's files at the same stages (1,024M is R+), and Route L's as
  the M reference, reported only.

**Readings**, paired, the same decks and deals for every file:

| Reading | At 1,024M and 2,048M | At 4,096M |
| --- | --- | --- |
| The arm against Mark 3's file of the same stage, seven tuning tables, replayed 6 times | 60,000 hands a table (screening) | **150,000**, and a repeat on fresh decks |
| The arm against Route L's file of the same stage, reported | 60,000 | 150,000 |
| One seat among five of the base (the arena), reported | | 3,000,000 deals |
| LBR6-fcpa6 De against the base, `--by-line`, fcpa6 on the base's preflop | 20,000 deals | **100,000** |
| LBR6-wide-T De against the base, `--by-line` | 6,000 | **22,000** |
| Reported beside them, for the two holes: wide-T's flops of 3+ and limp-raised pots; fcpa6 with the arm's own preflop, the arm and L4096 | | on the same deals |
| Self-play counts (limp rates, flops of 3+) | yes | yes |
| ABR6; BR6 | reported only, if S0.2's gate has passed; BR6 on the selected file | |
| The x4 split (section 7.4), as an add-on | | once, about $0.50 |

Both files of every exploiter comparison are read on fresh deals. The per-line rows need a small
change to `job.py`, which doesn't pass `--by-line` yet.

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
  training can't make it. A second seed is asked for only if the file passes and Kevin wants the
  claim about the tree.
- **Held-out validation**, once, on the selected file (`HELD_OUT_TABLES`), reported.

**Safeguards.**

- *Trade-offs (1)*: **the raise's cost in strength** (lab, 64M: MW against M -1.28 ± 1.39, so more
  than 2 bb/100 can't be excluded, and part B will not settle a smaller loss: **to Kevin**); one raise
  size only (part A); one arm and one seed (no claim about the tree, only about the file); the trainer
  difference with Mark 3 (about 0 by t6); no search in the experiment; for L2W, L2's rare gap (about 2
  bb/100 against a best responder, seen by no gate condition: **to Kevin**).
- *Free check (2)*: the screen, its rung and item 1, at k10 against the tuning tables and both
  exploiters, with the exact arm specs. Met by parts A and B for whichever arm is chosen.
- *Coverage (3)*: strength on the seven tuning tables (rule bots), held-out tables once; fcpa6
  covers the menu's lines, the taught raise included, at the base's preflop; wide-T covers other
  sizes and its own preflop. Not covered by a condition: the limp-raised hole on its own (wide-T's
  total hides it; reported by line), an exploiter that limps as the arm does (reported), search,
  people.
- *Independent review (4)*: over $10 for every arm, so a fresh session reviews the plan and the job
  code first.
- *Dry run*: a local dry run at k10 of the changed job, including a resume.

## 10. Cost: minimum, expected, maximum

**Sizes**, counted at 200 buckets (`results/sizes_k200.md`). They are smaller, relative to S, than the
screen's 10-bucket counts (MW 3.46 times S's slots, not 3.94; MWI 2.81, not 3.15; L2W 1.18, not
1.42).

| | S | L2W | M | MWI | MW |
| --- | ---: | ---: | ---: | ---: | ---: |
| Array while training | 35.5 GB | 41.7 GB | 88.4 GB | 99.5 GB | 122.8 GB |
| Peak, saving the file (Route L's ratio) | 52 GB | 61 GB | 130 GB | 146 GB | 181 GB |
| Time an iteration, central (slow), times S's | 1 | 1.14 (1.22) | 1.37 | 1.33 (1.46) | 1.40 (1.54) |
| Search's leaf tables, hours and $ | 4.35 h, $8 | 6.9 h, $12 | 16.4 h, $29 | 16.0 h, $28 | 20.8 h, $37 |

- **Time** follows the nodes an iteration visits: measured in the screen (M 1,125, MW 1,153, L2W 936,
  MI 1,066, S 809) and tied to full scale by Route L (M took 1.37 times S's time for 1.39 times its
  visits). The slow case adds 7 to 10% for the larger array. MWI's visits are MI's times MW's over
  M's until it is trained. The screen's own clock times are not used: other work shared its cores.
- **Memory** picks the machine: MW and MWI need c4a-highmem-64 ($2.42 an hour), L2W fits
  c4a-highcpu-64 ($1.60).
- Readings at m4r's rate for the tables and item 6's for the exploiters.

| | MWI | MW | L2W | MWI + SW |
| --- | ---: | ---: | ---: | ---: |
| **Now** | $0 | $0 | $0 | $0 |
| Minimum once launched: calibration stop / futility at 1,024M | $2.4 / $3.7 | $2.4 / $3.8 | $1.6 / $2.2 | $2.4 / $5.6 |
| **Expected**: to 4,096M, central | **$17.4** (7.2 h) | **$18.8** (7.8 h) | **$10.3** (6.5 h) | $26.4 |
| The same, slow | $23.7 (9.8 h) | $25.6 (10.6 h) | $13.9 (8.7 h) | $36.8 |
| The winner on to 16,384M, central / slow | +$30.8 / +$42.0 | +$32.3 / +$44.1 | +$17.7 / +$23.6 | +$30.8 / +$42.0 |
| **Maximum** (slow, with the continuation) | **$65.7** | **$69.6** | **$37.5** | $78.8 |
| Suggested cap, to 4,096M | $28 | $31 | $17 | $44 |

The continuation and the leaf tables are separate caps later, only after a pass. A c4a-standard-64
(256 GB) would hold MW and MWI and may cost less; its Spot price is checked at launch.

Without a training: the router's reading $0.68 to $1.44 and L4096's $0.67 to $1.40 (caps $3), the x4
split as an add-on $0.38 to $0.56.

## 11. Pass probabilities

Item 6's model with its final inputs (SD a deal 478 fcpa6, 669 wide-T, 156 strength; tau 1.16,
5.04, 0.66), against Mark 3's 4,096M, at the formal sizes. A reading passes fcpa6 below 7.04, wide-T
below 11.16 and strength above 1.01.

**fcpa6 for the new trees**: L4096's excess over the base (+8.5 ± 3.1) times the share of M's lab
excess that the tree keeps in total: MW 0.15 ± 0.20, L2W -0.10 ± 0.19. **wide-T**: MW and MWI keep
all of M's (no lab total is clearly lower), L2W 0.57 of it.

| Candidate | fcpa6 | wide-T | Both |
| --- | ---: | ---: | ---: |
| MW (excess +1.3 ± 2.1) | 0.99 | 0.71 | 0.70 |
| MWI, taking MW's fcpa6 | 0.99 | 0.71 | 0.70 |
| L2W (-0.9 ± 2.0) | 1.00 | 0.84 | 0.84 |
| SW | 1.00 | 0.95 | 0.95 |
| M as trained (L4096) | 0.33 | 0.74 | 0.24 |
| R | 1.00, untested | 1.00, untested | untested |

| All four conditions, if the tree keeps this share of x4 | 0 | 25% | 50% | 75% | 100% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strength over the base, read twice | 0.05 | 0.46 | 0.92 | 1.00 | 1.00 |
| MW, MWI | 0.03 | 0.32 | 0.64 | 0.70 | 0.70 |
| L2W | 0.04 | 0.38 | 0.77 | 0.84 | 0.84 |

fcpa6 is no longer the obstacle if the lab's repair carries to full scale. Strength kept, and wide-T's
poorly known excess (+5.3 ± 8.1), decide. **These are scenarios**: the share kept has not been measured,
and the lab is 10 buckets and 64M.

## 12. Abandon, revise and expand

- **Abandon limps outside the small blind** (S stays; Route L's files kept as the reference): before
  any training, if section 9.1 ends in "none" and neither file of section 8 is bought or passes; after
  a run, if the arm is stopped for futility, or y ≤ 0 at 4,096M, or it fails an exploiter by more than
  one SE of its Te.
- **Revise**: the repair doesn't hold off its own size (part A: a second raise size, in the lab, $0);
  the arm ahead on strength but failing an exploiter by less than one SE of Te (a later stage file or
  another menu as a new pre-registered candidate; never a re-read).
- **Expand**: the arm selected, so the curve rule (ROADMAP 2.10) decides the continuation to 16,384M
  under its own cap; a second seed if Kevin wants the claim about the tree; then the leaf tables.

## 13. Decisions for Kevin

Nothing is needed today. In the order they will come:

1. **After parts A and B (about the night of 24 Dec): the training's cap**, $28 for MWI, $31 for MW or
   $17 for L2W, with the one-arm design (section 9.2) and the four safeguards.
2. **With it, one trade-off that is over your line**: what the raise costs in strength is unknown and
   could be more than 2 bb/100. The gate would catch it, after the money is spent.
3. **Only for L2W: its rare gap**, about 2 bb/100 (2.07 ± 0.57) against a best responder, seen by no
   gate condition.
4. **Route L's checkpoints** (two of 88 GB, about $10 a month with the stage files), due for a decision
   on 16 Jan 2027. The case for the checkpoints is now weak: only a longer Route L uses them, and that
   tree has the hole. The stage files are worth keeping (the M reference, the router, the split).
5. **Only if section 9.1 ends in "none"**: one reading of L4096 as it is (cap $3), or the split and
   then the router with its limping exploiter and that exploiter's bar (cap $3).
6. **The gate proposals** (#309, none adopted) bear on this as follows; no recommendation is made
   here. Proposal 4 (fcpa6 as a diagnostic) would leave M as trained to wide-T alone (0.74); proposal
   1 (varied opponents) would judge limp files beyond the rule bots; proposal 3 (a fixed reference)
   would keep a repaired tree's comparator from moving to a leaky one (section 8.1). Item 5 adds one
   fact: a tree can learn fcpa6's one raise size, so an fcpa6 pass says less about a tree that has it.

## 14. What changed from this lane's earlier drafts

- **Since the second draft (commit 249cc01)**: item 5 is in, so the candidate is M with the raise (MW or
  MWI) and L2W replaces L2; L4096's retest falls away; the router is priced, with its coverage gap and
  an extra exploiter proposed; section 9.1's choice is written before the rung reports; sizes are
  counted at 200 buckets, and **MW's price is corrected from $12.0 to $18.8** (wrong machine); the
  chances use the lab's measured repair instead of assumed shares; the x4 split moves from the Mac to
  an add-on; the searcher's order follows its merged plan.
- **Since the first (df7d35a)**: the base is Mark 3's 4,096M; two mistakes on L4096's odds and on wide-T
  corrected (section 1); one arm instead of two.
- `DESIGN_DRAFT.md` planned S against L2 next; that is replaced by section 9.
- `ALTERNATIVES.md`'s rank 1 (the 2,048M repeat, P about 0.9) failed; its rank 3 (more deals) was
  adopted by Kevin; "restricting limps is the only remedy that can pass" is wrong at lab scale.
- `FALLBACK.md`'s wide-T drift is not supported at full scale (its outcome note).
- The judged S's defective multiway setting and S_pf's null at full scale are recorded (section
  1); neither changes the limp recommendation, but both mean no searcher result is assumed here.
