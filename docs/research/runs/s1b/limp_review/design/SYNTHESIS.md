# Item 10: the limp review's synthesis (DRAFT, 23 Dec 2026, $0)

**This is a draft. Still missing**, each with a marked gap in section 7 that says, written before
the result exists, what each outcome would change:

- **item 1, training length** (#297, its helpers #298 and #300): S, M and L2 trained on to 512M in
  the lab;
- **item 5, the remedies screen** (#302): whether a pot-size raise in pots of three or more (MW),
  a larger isolation raise (MI), the router (R) or the last-node rule (M_ln) closes the hole;
- **Mark 3's 4,096M on fresh deals** (`../../blueprint2/m4r/`), being played now;
- **the x4 split** (`x4_split.py`), on Kevin's Mac: where Route L's +4.61 comes from.

Nothing here is launched, rented or paid. No gate, rule, B0 or LBR6 gate changes. Figures are
bb/100 ± one SE unless marked. The arithmetic is `synthesis.py` (output `results/synthesis.txt`);
the trees are S (only the small blind limps: Mark 3, R+), M (any seat limps, merged: Route L) and
L2 (`limited:co+btn+sb:2`).

## For Kevin, in one page

**The question.** Should the next big blueprint let seats other than the small blind limp, and if
so, which seats?

**The short answer.** Keep S for now, and pay for no limp training yet. Limping is worth a lot of
strength, but the trees that limp have a hole, and the hole is not really about limping: it is
about how every one of our trees plays pots with three or more players. Limping just walks into
more of those pots. The next step depends on a lab test finishing now (item 5): does giving the
trees a pot-size raise in those pots fill the hole? If it does, the experiment worth paying for is
"the fixed tree with limps against the tree without" (about $22 to $29). If it does not, the
restricted tree L2 against S is the fallback (about $20 to $26), and only if two other checks
(item 1 and the x4 split) say L2 keeps enough of the limps' strength. If neither holds, S stays and
the limp work stops.

**Like you're five.** Our team plays well in most games but is clumsy in crowded ones (three or
more players). Letting everyone limp makes more crowded games, so a bully who hunts crowded games
beats us more often. L2 lets fewer players limp: fewer crowded games, so the bully wins less. But
L2 is just as clumsy once a crowded game happens; it just gets into fewer of them. S, the team we
have now, is clumsy there too; it just almost never goes. One move the team doesn't know (raising
the size of the pot in a crowded game) might cure the clumsiness for all of them. The lab is
checking that now. Teaching the move is better than avoiding the games, if it works.

**The numbers behind it.**

- **Limps are worth a lot.** Route L's file beat Mark 3's file, trained exactly as long, by
  +4.61 ± 0.45 (about 10 SE).
- **The hole is real.** The fcpa6 exploiter wins +9.27 ± 3.38 more against Route L's file than
  against R+ (limit 10). In the lab all of it (110% for M) is in limped pots of three or more.
- **L2 dodges the hole, it doesn't fix it.** There L2 loses 2.03 ± 0.11 bb a hand and M
  1.82 ± 0.08; L2 just gets there less often (3.7 to 4.0% of hands against 9.2 to 9.3%).
- **The exploiter's pot-size raise does most of the damage** (M +3.99 ± 0.31 of +7.14; L2
  +1.92 ± 0.21 of +3.21); its pot-size first bet adds nothing that shows. That shows which size
  hurts us. It does not show that adding the size to our own menu repairs anything; item 5 tests
  that by training it.
- **The test is one-sided.** fcpa6 copies R+'s preflop, so it can never punish S's preflop.
  Exploiters that choose their own preflop find M no easier to beat than S overall in the lab
  (wide-T 29.9 ± 6.6 less, ABR6 10.3 ± 4.2 less).
- **Route L's file can't pass the gate as written**, even with the new, larger tests: its fcpa6
  upper bound would be about 12.2 (limit 10), a pass chance of about 0.07.

**Cost and odds, if the experiment is ever triggered** (the new formal sizes, measured rates):
about $20 to $22 for two trees trained to 4,096M with every reading, $26 to $29 expected (a
second training each 0.4 of the time), $70 to $84 at the very most with the winner trained on to
16,384M. Even if L2 keeps half the limps' strength or more, it gets chosen over S at 4,096M only
0.28 to 0.49 of the time, mostly because the off-menu exploiter (wide-T) fails long-trained files
of every kind about half the time. Choosing at 2,048M instead raises that to 0.54 to 0.73 and costs
about $15. Which stage to choose at is decided by the 4,096M test now running (section 7.3).

**What needs your decision** (section 12): that S stays and nothing limp-related is paid for
until items 1 and 5 and the x4 split report; the split itself on your Mac ($0); whether to keep
Route L's checkpoints past 16 Jan 2027; and, only if L2 is triggered, its one rare spot that loses
about 2 bb/100 to a best responder and that no gate sees.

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
none adopted). Section 12 lists how each would bear on this decision, without recommending any.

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

**This lane's forecast that failed.** Item 7 took the first 2,048M reading (+1.73 ± 0.51) as the
truth. That reading was looked at because it had cleared a bar, so it was likely high (the
winner's curse); the repeat read +0.79 ± 0.33. Pooled only for planning (never for a decision),
the two give about +1.07 ± 0.28. Every probability in this document therefore uses stated
scenarios; where one borrows a reading, it is a reading that was not picked for clearing a bar
(x4 at z about 10; A0's exploiter readings, all read at once), and the scenario says which.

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
11. **The full-scale re-read has the lab's shape.** L4096 minus Mark 3's 4,096M: fcpa6 +8.02,
    wide-T +1.57 (SE not separable; 4.41 and 10.87 if independent). (Item 4.)
12. **The old exploiter sizes were too small.** An equally robust file failed at least one at
    20,000 / 6,000 deals with chance 0.49; at 100,000 / 22,000 / 150,000 a truly better file
    passes the whole gate with 0.81 for about $0.99 a gate. Kevin adopted those sizes (22 Dec).
    (Item 6.)
13. **At 64M the lab can't rank the trees on strength** (L2 - S -0.63 ± 1.79 and -0.92 ± 1.75;
    M - S -1.90 ± 1.84 and -0.79 ± 1.82); limps' strength appears only from 256M in the
    crossover. (Item 2; crossover.)
14. **Training two arms at once saves no compute** (efficiency 1.046 and 1.072), so arms are
    interleaved on one machine. (`BENCH.md`.)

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
3. **A one-sided measuring stick.** fcpa6 plays R+'s preflop, so it meets every candidate's
   multiway postflop play at R+'s rates of entry and never charges S for its weaker preflop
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
- **The tuning tables reward beating weak bots.** 98% of the 2,048M repeat's gain came from the
  calling stations. Route L's +4.61 has not been split by table; the x4 split reports it.
- **The exploiters judge blueprints, not the agent.** Search on top is unmeasured by any
  exploiter at full scale; the judged searcher ran a defective multiway setting.
- **The wide-T drift with training is suggested, not established.** Mark 3's wide-T excess was
  +4.34 ± 5.81 at 2,048M and +10.32 ± 6.59 at 4,096M; the difference is within noise. m4r (SE
  about 3.4) measures it properly.
- **L2's rare gap** (finding 7) is a cost no gate condition sees.
- **ABR6 is not in the gate** (S0.2's 3-player Leduc check failed 3 of 5), so its view of L2
  (worse than S) is evidence, not a rule.
- **Planning values are scenarios.** The share of x4 that L2 keeps, MW's speed and MW's strength
  cost are unknown; every probability below states its scenario.
- **Forecast risk.** This lane's last forecast failed (section 1); the selection-bias lesson is
  applied, but the training-spread taus for wide-T and strength are upper bounds that may
  understate or overstate the odds.

## 5. S, L2, M and the remedies, ranked

As candidates for the next base, by the strength they could bring **and** pass the gate with.
The fourth column is the chance that both exploiter conditions pass at the formal sizes at
4,096M (section 10); strength is the second column.

| Option | Strength over S | Exploiters | Both exploiters (4,096M) | Status |
| --- | --- | --- | --- | --- |
| **MW** (M plus a pot-size raise in pots of 3+) | Up to M's +4.61 if the size costs nothing; unknown | Could pass fcpa6 if it removes about half of M's limp part (0.82 at half) | 0.37 at half (wide-T the limit) | **Pending item 5** |
| **L2** | Unknown share of +4.61 (the x4 split) | fcpa6 0.73 to 0.86; ABR6 worse than S in the lab, wide-T better; the rare gap | 0.33 to 0.49 | Held; triggers in section 6 |
| **S** (Mark 3's game) | 0 (the reference) | Passes as R+; the same multiway gap in fewer pots; weaker preflop against own-preflop exploiters | 0.55 for a fresh S at 4,096M | **The base** |
| **M as trained** (L4096) | +4.61 ± 0.45 | fcpa6 bound projected 12.2 | 0.03 | Not a candidate under the gate as written |
| MI (larger isolation raises) | Unknown | Targets finding 6 only (a smaller part) | | Pending item 5 |
| R (router: S, but M's play after others' limps) | Only the value of playing others' limps | X3 is S's by construction | | Pending item 5; gateable at full scale with no training if it answers |
| M_ln (M's file, last-node rule) | M's | Targets the call-down after a misread | | Pending item 5; gateable with no training if it answers |
| SW, L2W | | SW tests whether the size helps every multiway pot | | Pending item 5 |

**The ranking**, conditional because the deciding results are not in:

- **If item 5's MW answers:** MW, then L2, then S, then M as trained.
- **If no remedy answers and L2's triggers hold** (section 6): L2, then S, then M.
- **Otherwise:** S, then L2, then M.

S stays the base in every case until a candidate passes its gate.

## 6. The recommended configuration

1. **Now ($0):** S stays the tree; the base stays R+, or Mark 3's 4,096M if m4r passes. Route L's
   L4096 stays the M reference, not a candidate. No limp training is launched before items 1 and
   5 and the x4 split report. The searcher check on Mark 3 goes first in any case, as the re-check
   orders: its leaf tables are deleted on 12 Jan 2027 and the judged agent's strength is open. It
   needs nothing from the limp work, nor the limp work from it.
2. **Next, only if triggered:** one interleaved two-arm full-scale training, one seed each, with
   the arms fixed by the pending results:
   - **Branch A (MW answers):** MW against **SW** if SW also answers ("B is general"), else
     against S. With SW in it, the same run answers the re-check's step 3 (the multiway menu at
     full scale) and the limp question at once.
   - **Branch B (no remedy answers, L2's triggers hold):** L2 against S (L2W instead of L2 if
     item 5's L2W "adds to L2").
   - **Branch C (neither):** nothing is trained; the limp work stops (section 11).
3. **Selection stage, fixed now by m4r** (section 7.3): 4,096M if Mark 3's 4,096M passes wide-T
   at 22,000 deals; 2,048M if it fails wide-T.

**S against L2 at full scale is held, not planned.** What would justify it (branch B), all of:
no remedy answers on M (item 5's outcomes b to e, or j; for b, after Kevin's trade-off call); item 1
does not find that L2 grows less than M; the x4 split's kept share (the part of x4's limp parts on
L2's tree) is at least 0.5, or between 1/3 and 0.5 with item 1's outcome a; and Kevin accepts L2's
rare gap (section 12).

## 7. The gaps: what each pending result would change (written before any of them)

### 7.1 Item 1, training length (#297): **[GAP: result not in]**

Its rules (`PREREG_LENGTH.md`, section 9) give, for M, L2 and L2 - M: the gap at each rung
(ahead, behind, no clear difference, within 2), growth from 64M (grows, shrinks, no clear
change), L2's growth against M's (less, more, no clear difference), still rising at the top, and
the exploiter excess X3 (falls, rises, no clear change).

| Outcome | Changes |
| --- | --- |
| a. L2's growth no less than M's, and X3(L2) stays below X3(M) | Supports branch B (one of its conditions) |
| b. L2 grows less than M (rule 3: less) | Branch B is off: L2 trades strength for exploitability. Limps go through branch A or stop |
| c. M's X3 falls with training | The leak is partly undertraining. Adds a cheap test: Route L's file on to 8,192M from its checkpoint, read at the formal sizes (about $13 central, $19 slow), so the checkpoints must outlive 16 Jan. M as trained moves up the ranking if that reading's fcpa6 falls |
| d. X3 rises with training (M or L2) | Any limp tree needs a fix: branch B needs L2W, not L2; L2 ranks below S otherwise |
| e. M doesn't grow (replication fails) | The ladder can't speak to scale; decisions rest on the full-scale facts (x4 split, m4r); no change to the default |
| f. Still rising at 512M, or no clear result | No change |

### 7.2 Item 5, the remedies screen (#302): **[GAP: result not in]**

Its rules (`remedies_screen/PREREG.md`, section 6): closes the hole (X3(Y) ≤ 0.5 X3(M) and D3 < 0
at z ≤ -2.5, both seeds), keeps M's strength (not below 0 at z ≤ -2; at 64M this rules out only a
large loss), no new hole off the menu (a wide-T flag), answers = closes + keeps + no flag; B
general if De(SW) < 0 at z ≤ -2.5; the fc6 falsification at 0.75 / 0.25.

| Outcome | Changes |
| --- | --- |
| a. MW answers | Branch A, Y = MW. The 0.5 bar matches what fcpa6 needs: a remedy must remove about 48% of M's limp part to pass fcpa6 with 0.80 at 100,000 deals |
| a'. ... and B is general (SW) | The S arm is SW; the run also answers the re-check's step 3 |
| b. MW closes but doesn't keep strength | MW's strength cost against L2's is a trade-off for Kevin (safeguard 1); branch B becomes eligible |
| c. MW closes with a wide-T flag | Revise: the size moved the hole; no full-scale MW; a different size set first |
| d. MW doesn't close | The menu is not the main cause; branch B becomes eligible (the re-check's "unless step 3 fails") |
| e. fc6 falsifies B (X3_fc(M) ≥ 0.75 X3(M)) | As d, whatever MW shows |
| f. MI answers | The iso size joins the branch's arms only after a $0 lab check of the combination; no untested combination at full scale |
| g. R answers | A full-scale router (R+ routed to L4096) can be gated with no training, about $1 of readings; it keeps only the value of playing others' limps, which the x4 split measures |
| h. M_ln answers | L4096 with the last-node rule can be gated with no training, about $1 |
| i. L2W adds to L2 | Branch B uses L2W |
| j. Nothing answers | As d |

### 7.3 Mark 3's 4,096M on fresh deals (m4r): **[GAP: being played]**

| Outcome | Changes |
| --- | --- |
| Passes wide-T (De + 1.96 SE < 20 at 22,000 deals) | Selection at 4,096M |
| Fails wide-T | Selection at 2,048M (train to 2,048M; the selected arm continues later under the curve rule); the wide-T drift is then the main wall for every long-trained file, and the parallel robustness track (preflop search, the re-raise menu) matters more than any limp rule |
| Passes all four | Mark 3's 4,096M becomes the base candidate and rule 2's comparator; its searcher needs its own leaf tables (a separate run) |
| Fails strength or fcpa6 only | No change to the stage; reported |

The stage is keyed on wide-T alone because that is the condition the drift affects.

### 7.4 The x4 split (on Kevin's Mac, $0): **[GAP: not run]**

`x4_split.py` reports L2's kept share = kept / (kept + lost) over x4's limp parts, by its fixed
groups (PREREG amendment 2), per table and by who limped. It assumes L2 would play like L4096 where
its tree has the line and like Mark 3 where it doesn't, so it is a guide, not a measurement of L2.

| Outcome | Changes |
| --- | --- |
| Share ≥ 0.5 | Supports branch B (one of its conditions) |
| Share between 1/3 and 1/2 | Weak support: branch B needs item 1's outcome a as well |
| Share < 1/3 | Branch B is off: most of the limps' value is in UTG and HJ limps or third limpers |
| Most of x4 in hands where only bots limped | The value is in playing others' limps: the router (item 5 g) is the cheapest test |
| One table gives over three quarters of x4 | The limps' value is mostly against one bot type; reported with gate proposal 1 |

## 8. If triggered: the pre-registered design

Updated from `DESIGN_DRAFT.md`, which this replaces where they differ.

**Arms**, identical except the limp rule and, in branch A, the multiway menu:

| | S (or SW) | Y: MW, L2 or L2W |
| --- | --- | --- |
| Menu | `six-lean` (SW: item 5's B2 multiway lists) | `six-lean` (MW, L2W: B2) |
| Limp rule | small blind | merged (MW) or `limited:co+btn+sb:2` |
| Everything else | k200 (Route L's sha256s); external-sampling linear MCCFR, linear [7,000,000, 280,000,000], regret floor -3,100,000, compact scale 100; dense, the full average, no pruning; read `never-all-in+near-all-in` | the same |
| Stage files | 1,024M, 2,048M, 4,096M (to 2,048M only if section 7.3 says so) | the same |
| Seed | fresh, allocated at launch | fresh |

- **M reference** (no training): Route L's stage files, read beside the arms on the same decks.
- **Exploiter anchor**: R+, on m4r's exploiter deals (seeds 1,316,495 and 1,316,496), so R+'s
  rows are reused, as Route L reused A0's.
- **Machine**: one c4a-highcpu-64 Spot, the arms trained one stage at a time (`BENCH.md`).

**Readings**, paired, the same decks and deals for every file:

| Reading | Stages before the selection stage | The selection stage |
| --- | --- | --- |
| x(Y - S), the seven tuning tables, replayed 6 times | 60,000 hands a table (screening) | 150,000, and a repeat on fresh decks |
| S against the base | 60,000 | 150,000, and a repeat |
| Y against the base | 60,000 | 150,000, and a repeat |
| M against S, reported | 60,000 | 150,000 |
| LBR6-fcpa6 De against R+, `--by-line` | 20,000 deals | **100,000** |
| LBR6-wide-T De against R+, `--by-line` | 6,000 | **22,000** |
| Self-play counts (limp rates, flops of 3+) | yes | yes |
| ABR6; BR6 | reported only, if S0.2's gate has passed; BR6 on the selected file | |
| Per table, seat, line, players at the flop, who limped | every figure | every figure |

**Rules** (fixed before launch):

- **Calibration stop** (first 30 minutes of each arm): speed under 0.6 of central, memory over the
  machine's limit less a margin, or a checkpoint over 300 s.
- **Futility** at the earlier stages: stop Y if x(Y - S) + 2.5 SE < -2.0. Exploiters reported,
  not a stop.
- **Selection** at the selection stage: (1) Y if x(Y - S) ≥ 2.5 SE, its repeat ≥ 2.5 SE, and Y's
  De + 1.96 SE < Te on both exploiters; (2) otherwise S (or SW) if it beats the current base the
  same way with its exploiters holding; (3) otherwise neither: the base stays. The selected file
  is the base candidate; the base gate in force then judges it against the incumbent (R+, or Mark
  3's 4,096M if m4r passes) on this run's own readings: each arm's strength against the base at
  the formal size with a repeat, and De on m4r's deals, where both possible incumbents have rows.
- **No second chance**: a file that fails a condition is not read again (m4r's principle); a
  later stage file of the same arm is a new candidate only under a rule written before it.
- **The architecture call**, kept apart from the file: SE_arch = sqrt(SE_eval² + 2 sigma_t²),
  sigma_t from the crossover until a replicate measures it; **replicate** (a second seed each) if
  0 < x(Y - S) < 2 SE_arch or an exploiter bound lands within one SE of its Te.
- **Held-out validation**, once, on the selected file (`HELD_OUT_TABLES`), reported.

**Safeguards.**

- *Trade-offs (1)*: one seed per arm (the architecture call may misread a gap under about 1;
  measured by SE_arch and the replicate rule); the selection stage (a 2,048M file is weaker by
  about 0.2 to 0.9, the last doublings); no search in the experiment (unmeasured); L2's rare gap
  (about 2 bb/100 against a best responder, seen by no gate condition: **to Kevin**); MW's speed
  and strength cost (assumed; measured by the calibration and the readings).
- *Free check (2)*: items 1 and 5's lab readings against the tuning tables and both exploiters;
  plus a k10 run of the exact arm specs to 64M against both, if branch A's arms differ from the
  screen's.
- *Coverage (3)*: strength on the seven tuning tables (rule bots), held-out tables once; fcpa6
  covers the menu's lines at R+'s preflop; wide-T covers off-menu sizes and its own preflop,
  limps behind limps included. Not covered: search, people.
- *Independent review (4)*: over $10, so a fresh session reviews the plan and the job code first.
- *Dry run*: the interleaved job is new, so a local dry run at k10 is mandatory, including a
  resume of each arm after the other has run.

## 9. Cost: minimum, expected, maximum

Measured rates: training from Route L's record (M 278,917 to 318,572 iterations a second, S / M
1.37) and `PLAN.md`'s S speeds; readings at item 6's measured CPU rates (a base gate's readings
come to $1.01 here against item 6's $0.99); c4a-highcpu-64 at $1.60 an hour. MW's speed is an
assumption (M's times 1.10, slow 1.25) until item 5 or the calibration measures it.

| | S + L2 | S + MW |
| --- | ---: | ---: |
| **Now** | $0 | $0 |
| Minimum once launched: calibration stop / futility at 1,024M | $1.6 / $4.0 | $1.6 / $4.4 |
| Selected at 4,096M: the comparison, central / slow | $20.0 / $26.3 | $22.0 / $29.1 |
| A second seed each (if ambiguous), central / slow | +$16.0 / +$20.2 | +$17.9 / +$23.1 |
| **Expected** (a second seed 0.4 of the time) | **$26.4** | **$29.1** |
| The winner on to 16,384M, central / slow | +$17.1 / +$23.6 | +$22.8 / +$32.0 |
| Expected with the continuation | $43.5 | $51.9 |
| **Maximum** (slow, a second seed, the continuation) | **$70.2** | **$84.2** |
| Selected at 2,048M: central / slow; expected | $14.5 / $19.2; $18.6 | $15.4 / $20.6; $19.9 |
| Three arms (S, L2, MW) at 4,096M, central / slow | $29.6 / $38.7 | |

Suggested caps, each to Kevin when (and only if) a branch is triggered: the comparison with a
possible second seed **$47** (S + L2) or **$53** (S + MW) at 4,096M, **$33** or **$36** at 2,048M;
the continuation a separate cap later. The chance of any launch depends on items 1 and 5, which
this draft does not guess.

Smaller steps: Route L's file on to 8,192M, read at the formal sizes, $13.4 central and $19.2
slow (only after item 1's outcome c); a router or last-node gate on existing files about $1 (item
5's g or h); the x4 split $0 on Kevin's Mac.

## 10. Pass probabilities

Item 6's model with its final inputs (SD a deal 478 fcpa6, 669 wide-T, 156 strength; tau 1.16,
5.04, 0.66). A reading passes fcpa6 below 7.04 and wide-T below 11.16 at the formal sizes.

**Each exploiter condition, fresh trainings unless marked** (`results/synthesis.txt`, section 1):

| Candidate (scenario) | fcpa6 | wide-T | Both |
| --- | ---: | ---: | ---: |
| M as trained (L4096; plug-in of its readings) | 0.07 | 0.44 | 0.03 |
| A fresh S at 4,096M (fcpa6 1.25, wide-T 10.32) | 1.00 | 0.55 | 0.55 |
| L2 at 4,096M (fcpa6 5.0, wide-T 10) | 0.86 | 0.57 | 0.49 |
| L2 at 4,096M (fcpa6 5.9, wide-T 12) | 0.73 | 0.45 | 0.33 |
| MW removing 25% / 50% / 75% of M's limp part (wide-T 12) | 0.45 / 0.82 / 0.98 | 0.45 | 0.20 / 0.37 / 0.44 |
| A fresh S at 2,048M (fcpa6 1.19, wide-T 4.34) | 1.00 | 0.84 | 0.84 |
| L2 at 2,048M (fcpa6 4.9 to 5.8, wide-T 4.3 to 5.9) | 0.74 to 0.86 | 0.78 to 0.84 | 0.58 to 0.73 |

L2's fcpa6 scenario is Mark 3's +1.25 plus the lab's L2 / M share (0.47 from the first two
replicates, 0.57 from all three) of Route L's limp part (+8.02). At A0's old sizes every "both"
above would be 0.01 to 0.17 at 4,096M.

**Strength, Y over a fresh S, read twice** (section 2): a true gap of 0, +1.15, +2.31, +3.46
(0, 25, 50, 75% of x4) passes with 0.11, 0.47, 0.86, 0.99. The 0.11 at 0 is training luck (one
file can be truly better), which the file rule accepts and the architecture call does not.

**L2 selected over S** (strength and both exploiters): keeping 25 / 50 / 75 / 100% of x4, 0.15 to
0.23 / 0.28 to 0.42 / 0.33 to 0.48 / 0.33 to 0.49 at 4,096M; at 2,048M (M's edge there about
+5.35) 0.31 to 0.39 / 0.54 to 0.67 / 0.58 to 0.73. The wide-T condition is the limit at 4,096M
for every arm, S included.

## 11. Abandon, revise and expand

- **Abandon limps outside the small blind** (S stays; limp work stops; Route L's files kept as
  the reference): before any spend, if neither branch triggers (section 6); after a run, if
  x(Y - S) ≤ 0 at the selection stage on both seeds, or Y fails an exploiter by more than one SE
  of its Te on both seeds.
- **Revise**: Y ahead on strength but failing an exploiter by less than one SE of Te (a remedy
  arm, or a later stage file as a new pre-registered candidate; never a re-read); MW closes but
  costs strength or flags wide-T (item 5 b, c); X3 rises with training (item 1 d: the fix becomes
  a condition for any limp tree).
- **Expand**: Y selected, so the curve rule (ROADMAP 2.10) decides the continuation to 16,384M
  under its own cap; a second seed if the architecture call is ambiguous; a second remedy (MI's
  isolation size) only if Y is selected and the isolation lines stay material in its readings.

## 12. Decisions for Kevin

1. **Agree that S stays and nothing limp-related is paid for** until items 1 and 5 and the x4
   split report. $0.
2. **The x4 split on your Mac** (the files are there; $0; the manager runs it). An administrative
   dependency, recorded once here. Optional beside it, also $0 there if the Mac's memory holds
   both files: an arena reading of L4096 among five Mark 3 4,096M files and the reverse (about a
   core-hour each in A0's arena), which would show whether the limps' +4.61 holds outside the
   rule bots.
3. **Route L's checkpoints** (two of 88 GB, about $10 a month with the stage files) are due for a
   decision on 16 Jan 2027. They matter only for item 1's outcome c (the $13 continuation).
4. **Only if branch B triggers: L2's rare gap.** About 2 bb/100 (2.07 ± 0.57) against a best
   responder, seen by no gate condition: over the line of safeguard 1, so yours before L2 is
   adopted.
5. **Only if a branch triggers: its cap** (section 9), with the four safeguards, and the selection
   stage that m4r fixes.
6. **The gate proposals** (#309, none adopted) bear on this decision as follows; no
   recommendation is made here. Proposal 4 (fcpa6 as a diagnostic) would make M as trained
   eligible on wide-T alone (0.44 at 22,000 deals), and with it the limps' full +4.61; proposal 1
   (varied opponents) would judge limp files beyond the rule bots, which is what decision 2's arena
   reading previews; proposal 3 (a fixed reference) would hold every limp file to R+, as section
   8 already does.

## 13. What changed from this lane's earlier drafts

- `DESIGN_DRAFT.md` planned S against L2 next; it is now **held**, with the triggers in section 6,
  and the challenger arm is fixed by item 5 (MW first).
- The selection stage is no longer fixed at 4,096M; m4r's wide-T result fixes it.
- Costs are re-priced at the formal sizes and measured reading rates (`synthesis.py`), with both
  arms read against the base at the formal size: the comparison is $20.0 central against the
  draft's $17.5.
- `ALTERNATIVES.md`'s rank 1 (the 2,048M repeat, P about 0.9) failed; its rank 3 (more deals) was
  adopted by Kevin; "restricting limps is the only remedy that can pass" is superseded by item 5.
- `fallback.py` now uses item 6's final fcpa6 tau (1.16): L2's fcpa6 pass at 100,000 deals 0.86
  (was 0.75).
- The judged S's defective multiway setting and S_pf's null at full scale are recorded (section
  1); neither changes the limp recommendation, but both mean no searcher result is assumed here.
