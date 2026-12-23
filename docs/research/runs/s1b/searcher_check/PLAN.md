# The searcher check on Mark 3: which searcher, and how good is it (plan, 23 Dec 2026)

**Status: proposed. Nothing here is launched, rented or paid; every cap is Kevin's.** bb/100
throughout, ± one standard error. The runs' sizes, seeds and rule are fixed in
`tools/s1b_sc/make_config.py` and its four configs (`leaf-build.json`, `strength-r4.json`,
`exploiters-r4.json`, `strength-rplus.json`) before them; the reader is `tools/s1b_sc/read.py`, pinned by
the configs' sources. Reviewed twice (`REVIEW.md`, PR #310; `REVIEW_2.md`, PR #312); every finding is
answered below, and the last section lists what changed.

## In short

- **The question.** Does search make a fully trained Mark 3 blueprint stronger, and which multiway setting
  should the searcher use? The judged run (13 Dec, `../r0_search/`) read S minus its blueprint at +8.72 ± 1.23
  at the seven tuning tables; the lab then found S's multiway setting defective
  (`../multiway_fix/RESULTS.md`). No sound searcher has been read at full scale.
- **Two files.** Mark 3's 4,096M file (**R4** here) is S1b's base candidate since 23 Dec: +1.93 ± 0.39 on the
  1,024M file (**R+**), repeat +1.55 ± 0.39, no more exploitable by LBR6 (`../blueprint2/m4r/`). Search needs
  leaf tables built from the very file it plays. R+'s exist until 12 Jan 2027; R4's don't exist.
- **Strength is read first.** The exploiters are half of the play's cost and decide nothing unless a searcher gains,
  so they are a run of their own, bought only then.
- **Three ways to do it**, side by side:

| | (A) all on R4 | (B) strength on R+ now | (C) wait |
| --- | --- | --- | --- |
| What runs | R4's leaf tables, $7.64; strength, $8.39; the exploiters, $8.88, only after a gain | strength, $8.12, no build. After a gain, leaf tables and exploiters are bought once, on whichever file ends up the base | nothing until the base is settled |
| Proposed caps, none approved | $10 and $15, then $17 | $15, then $10 and $17 | none |
| **Average cost** if search gains nothing | **$16.10** | **$8.26** | $0 now, then (A)'s once |
| if S_off truly gains 3 from the bots, 0 among copies | **$19.86** | **$15.25** | |
| +3 from the bots, -2 among copies | $17.15 | $10.21 | |
| +3 from the bots, +5 among copies | $24.26 | $23.43 | |
| What it answers | all three answers (below), on the file S1b would use today | whether search adds to a fully trained Mark 3 blueprint; which setting to carry; S_off beside the judged S and B0 on the same decks | nothing |
| What it leaves open | | the size of the gain on R4, and robustness there, until the exploiters' run | all of it |
| **If the base changes afterwards** | the tables and any exploiter readings are lost, up to **$16.52**, and the strength reading is about an old file. With +3 and 0 the whole averages $28.43 | **nothing bought is lost**: R+'s tables are paid for. A new menu needs strength read again: $16.69 on average with +3 and 0 | nothing lost |
| Deadline | none | done before 12 Jan 2027 | after 12 Jan (B) is gone and (A) is what is left |

  From `ways.py`: the real rule on 20,000 simulated runs a truth, central costs, and the same gain on
  every file. A new file is priced as if it had Mark 3's tree. On Route L's larger one the leaf build alone is about
  16.4 hours, not 4.35 (`../blueprint2/route_l/LAUNCH_FINAL.md`), so there its tables should be the last thing
  bought.

- **Recommended: (B), once #302 is read.** It costs less than (A) on average in every row, and it is the only one
  whose money doesn't depend on which file ends up the base. (A) is the better buy only if #302 leaves R4 as the
  settled base **and** the strength figure is wanted on R4 itself before S1b's gate reads it. Both are built and
  checked, so either can go once Kevin has set its first cap.
- **What each result lets the project do next** (`REVIEW_2.md`, finding 2). No outcome opens S1b's launch:

| Outcome | What the project can do next | What it can't |
| --- | --- | --- |
| S_off gains, and neither exploiter fails | name S_off on the base as S1b's candidate C, in place of the defective S | launch S1b: at about -10 against B0 it goes back to Kevin under ROADMAP's rule |
| S_off gains, the exploiters not read yet (always so after a strength run) | buy the exploiters' run, on the file S1b would use | name C yet |
| S_fix gains | plan its table and exploiter readings, a new cost. The exploiters' run here is on S_off either way | name S_fix as C yet |
| No gain, or a loss | take search out of S1b's plan and put the money into the blueprint | say that search can't help: a true +3 from the bots with 0 among copies ends here 57% of the time |
| An exploiter fails | look for the cause at $0; no launch with a searcher | |

  S_off is already the baseline searcher (`../../../MANAGER.md`, 22 Dec), so the result that would change the plan most is
  "no gain".
- **The gap to S1b's bar.** R4 starts near **-12.9** against B0 at these tables, so S_off needs about **+14.4**
  over R4 to reach S1b's +1.5. About +3 is expected, and the judged S gained 8.72. S_off will most likely land
  near **-10**. This is worth its money as a question about search, not as a step towards that bar.
- **The tables may not last.** The order of work puts the multiway menu next and, if it helps, a new full-scale
  training (`../../../RECHECK_2026-12-22.md`, steps 3 and 4; #302 is its $0 screen). A new training is a new file, and
  R4's leaf tables would then be as useless to it as R+'s are to R4.
- **It promotes nothing**, and the judged reading stands as it was read.

## What a gain on R+ says about R4, and what it doesn't

**It says** that two-player search with these leaf tables (200 buckets, 16M deals) adds to a fully trained Mark 3
blueprint, and which multiway setting to carry. R+ and R4 are one training at 1,024M and 4,096M iterations: the
same game, menu, tree and buckets. It also puts S_off beside the judged S on the same hands, which R4 can't: how much of
S's 8.72 came with the defective setting.

**It doesn't say:**

- **How big the gain is on R4.** Search and longer training may repair some of the same mistakes. S minus its own
  blueprint was +13.44 ± 2.14 on the lab's 64M file, +13.68 ± 4.45 on Route L's lab file and +8.72 ± 1.23 on R+ (its
  judged reading). So it helped every file it was tried on, and least the best trained one, though the lab's
  files also have fewer buckets. If R4's own gain over R+ (about 1.7 at the tables, 1.5 among copies) were all
  mistakes that search repairs too, S_off would gain that much less on R4. S_off minus B0 there is then a
  projection: S_off's figure on R+, plus 1.74 if the two gains add.
- **That R4's leaf tables are sound**: a build of their own, and the check after it.
- **That S_off is robust.** No exploiter plays in (B).
- **Anything about another game**: a new multiway menu, or limps.

**Is a second strength reading then needed?**

| The base ends up as | After a gain on R+ | Cost |
| --- | --- | --- |
| R4, or more iterations of the same training | **no**: its leaf tables and the exploiters only. S1b's gate reads strength on it anyway, at its own size, before anything is promoted | $16.52 |
| a new training with another menu, or Route L's file | **yes**, before its exploiters: search meets other pots there | $24.91 at Mark 3's tree, more on a larger one |

"No gain" on R+ is taken as the answer for R4 as well. That is the price of (B): a gain that exists only on R4 would be
missed. I know of no reason why there should be one.

## The arms

The searchers play the base's own file with its own leaf tables, k200 and the read
`never-all-in+near-all-in`. In (A) the base is `strategy-4096000000.bps` (R4, sha256 `6941478e...aecf8`), in (B)
`strategy-1024000000.bps` (R+, `0b20bc0b...75817445`). Two-player search is the same in both arms: 400/300/1000
iterations. **In (B) read R+ wherever this plan says R4 as the base or the field.**

| Arm | Pots of three or more | Read at | Role |
| --- | --- | --- | --- |
| R4 | the blueprint | everywhere | the base of every difference, and the arena's field |
| S_off | `multi=off`: R4 plays them | tables, arena, LBR6 | the baseline searcher |
| S_fix | S's budget with `mcache=32&mfocus=on&mkeys=bucket` (the lab's fix) | arena | the challenger |
| R+ | the 1,024M blueprint | (A): LBR6 only | the anchor of S1b's exploiter condition (below) |
| B0 | | the tables, against R4 | the floor |

**S_fix at 200 buckets.** The lab's fix pools the opponents' hands by bucket, and Mark 3's 200 buckets
make smaller pools than the lab's 10 (review, finding 4). Counted at $0 on the real 200-bucket tables,
with the bar written first (more than half of the opponents' rows at 10 or more updates, the fix's own
M1): **it passes**, on both streets, on the engine's small test spot and on Mark 3's own menu (added after
the first had passed, because the first is the easier one). On Mark 3's menu 64% of the flop rows and 80%
of the turn rows got there; with the lab's 10 buckets, 77% and 89% (`bucket_probe/`). So S_fix is in, but
trained about a third to a half as much as in the lab.

**S as judged** can't go forward and isn't read again. In (B) 14 of the judged run's own shards of it are played
again, only to show that today's code and machine play them value for value. If they do, the judged S and B0 rows
are used deck by deck: S_off minus the judged S, and S_off minus B0. If one value differs, neither is given. In (A)
S is out: its shards are on R+, so S_off minus that S would mix the base and the searcher.

**S_pf is left out.** The judged run read S_pf minus S at -0.75 ± 0.56 on 35,000 decks (97.5% upper end
about +0.35). Its preflop search is the same code under S_off or S_fix.

## The three answers

Reported apart, each with its 95% interval (`read.answers`), and never added or averaged. An agent can
win from bots and still be weak or exploitable, which is what S's defect looked like. (A) can give all three, (B) the
first two.

| Answer | Figures | What it can't say |
| --- | --- | --- |
| **Winnings at the seven bot tables** | S_off minus R4, S_off minus B0, R4 minus B0; each table apart, **maniacs on its own line** | strength against good players: rule bots pay for mistakes a blueprint doesn't make |
| **General strength** | S_off and S_fix minus R4, at one seat among five R4; S_fix minus S_off there, with how often S_fix searched a pot of three or more | play against any other strategy: the opponents are copies of one blueprint, on the same menu |
| **Robustness** | what LBR6-wide-T and LBR6-fcpa6 win from **S_off, the finished agent**; beside it, what they win from R4 and from R+, and the differences De | S_fix's robustness; that S_off is hard to exploit: LBR6 is a lower bound, from one seat |

**Maniacs.** R4 has been behind R+ there in all four readings, -2.35 ± 0.68 pooled (picked out of seven tables
after looking, so perhaps flattered). S_off minus R4 at that table alone has an SE of about 3.8: it shows
whether search changes play there by a lot, as the judged S did on R+ (+17.2 ± 3.4), not whether it makes up
2 points. No rule reads it.

## The readings

| Reading | Run | Unit, pairing | Size | Seed |
| --- | --- | --- | --- | --- |
| Tables: S_off against R4 at the seven tuning tables (`compare.py`, "replayed 6 times") | strength, (A) and (B) | a deck of six hands, R4 on the same deck | 30,000 hands a table | 1,301,833 to 1,301,839, the judged run's decks |
| Tables: R4 against B0 | strength, (A); in (B) the judged run's rows | the same decks | the same | the same |
| Tables: the judged S again, 14 shards | strength, (B) | value for value | 240 hands a table | the same |
| Arena: each arm alone at one seat among five R4, all-in equity | strength, (A) and (B) | a deal (the arm in every seat), all arms on the same deals | R4, S_off, S_fix 24,000 deals each | 1,316,451 |
| LBR6-wide-T against S_off, R4 and R+ | exploiters, on R4 | a deal, paired | 9,000 deals | 1,316,452 |
| LBR6-fcpa6 against S_off, R4 and R+ | exploiters, on R4 | a deal, paired | 14,000 deals | 1,316,453 |
| Decision speed of S_off and S_fix (p50, p95, p99, worst; reported, never a bar) | strength, (A) and (B) | a decision | 600 deals (about 85 decisions in pots of three or more) | 1,316,454 |

**On R4, B0 is played again and nothing of the judged run is reused.** The judged R+ and B0 rows could still be
paired, but only through R+: S_off minus R4, plus R4 minus R+, plus R+ minus B0. That needs R4 against R+ on the
same decks, which costs as much as R4 against B0 (about **$0.32**). Playing B0 leaves two terms instead of three
and makes the replay check unnecessary. The decks stay the judged run's, so anyone can still set the judged
R+ minus B0 beside this one deck by deck.

**The exploiters read S_off only**, also when S_fix is the arm that gained. Against S_fix, LBR6 needs about 1,000 solves for each multiway decision
(`../multiway_fix/DESIGN.md`, section 4), which no budget here covers.

**Which preflop, and which reference.** S1b's gate compares the candidate's exploiter readings with a fixed
anchor, R+ with these reads (`../../../ROADMAP.md`, question 32), and its fcpa6 plays R+'s preflop against
every target (`../launch/PLAN.md`, row p). So here:

- fcpa6 plays **R+'s preflop** against all three targets, as in the gate and in R4's formal test. wide-T works
  out its own.
- The screen's De is **S_off minus R4**: what search adds to the exploiters' winnings, on one file.
- **S_off minus R+**, the gate's own difference, is reported beside it and decides nothing here. R4 minus R+
  was read at +0.00 ± 1.27 (fcpa6) and +0.78 ± 3.52 (wide-T), so the two should be close. The R+ sides
  cost under $0.10.

## What each size can see

The 95% interval is the figure plus or minus the half-width given (1.96 SE). Detectable is the effect
read at 2.5 SE with 80% power (3.34 SE).

| Comparison | SD a unit (source) | SE | 95% interval | Detectable |
| --- | --- | --- | --- | --- |
| S_off - R4, tables | 158 a deck (the free check, 560 decks) | 0.84 | ± 1.7 | 2.8 |
| S_off - B0, tables | 250 a deck (an estimate: S minus B0 measured 290 in the judged run, and S_off differs from its blueprint less than S does) | 1.34 | ± 2.6 | 4.5 |
| R4 - B0, tables | 211 a deck (the judged run, R+ minus B0) | 1.13 | ± 2.2 | 3.8 |
| (B) only: S_off - the judged S, tables | 279 a deck (at most: 158 with the 230 measured for S - R+) | 1.49 | ± 2.9 | 5.0 |
| S_off - R4, maniacs alone | 270 a deck (the free check, 80 decks) | 3.82 | ± 7.5 | 12.8 |
| S_off - R4, arena | 301 a deal (`../multiway_fix/`; the free check gave 257) | 1.94 | ± 3.8 | 6.5 |
| S_fix - R4, arena | 356 a deal (`../multiway_fix/`; the free check gave 293) | 2.30 | ± 4.5 | 7.7 |
| Da = S_fix - S_off, arena | 214 a deal (`../multiway_fix/`, 3,000 deals; the free check's 500 gave 121) | 1.38 | ± 2.7 | 4.6 |
| De wide-T on S_off | 783 a deal (`../launch/PLAN.md`; the free check gave 741) | 8.25 | ± 16.2 | 27.6 |
| De fcpa6 on S_off | 470 a deal (`../launch/PLAN.md`; the free check gave 444) | 3.97 | ± 7.8 | 13.3 |
| The same two from R+, wide-T | 941 a deal (at most: 783 with the 522 measured between 4,096M and R+) | 9.92 | ± 19.4 | 33.1 |
| The same two from R+, fcpa6 | 618 a deal (at most: 470 with the 402 measured between them) | 5.22 | ± 10.2 | 17.4 |
| wide-T against S_off, on its own | 816 a deal (the free check, 120 deals) | 8.60 | ± 16.9 | 28.7 |
| fcpa6 against S_off, on its own | 377 a deal (the free check, 200 deals) | 3.19 | ± 6.2 | 10.6 |

For scale, the judged S minus R+ had an SD of 230 a deck and an SE of 1.23. If S_off gains at full scale
what it did in the lab beside S (+4.34 against +13.68, `../blueprint2/route_l/free_check/`), it would be near +3
at the tables: just above what this size detects.

**What to expect in the arena** is less than the lab's best-known figures suggest. V128's +10.0 ± 5.5 for S_off
and 34.5 ± 5.5 for the fix come from a game with far more pots of three or more. The lab reading on the menu
closest to Mark 3's is **+0.07 ± 3.67** among copies (`../b_lab/results_n/README.md`): no gain seen. That was S, with
the defective setting, not S_off, so it is a warning, not a forecast. On Mark 3's own menu pots of three or more are
rare (25 to 40 searched decisions per 1,000 hands in two lab runs, against 108 on V128), so S_fix minus S_off may
well be a few tenths, and "S_off, because it is simpler" is then the expected answer, not a finding about multiway
search. `prepare.py result` prints the run's own count beside that difference.

**What to expect against B0.** R+ minus B0 was -14.63 ± 1.13 at these tables (the judged run) and R4 is
+1.74 ± 0.28 better than R+ (its two readings), so R4 starts near -12.9. With +3 from search, S_off lands
near **-10**; to reach S1b's +1.5 it would have to gain about 14. The judged S read -5.91 ± 1.55 on R+, so S_off
may well read below it here: S won more from the bots, and lost among copies in the lab. These are B0's own
tuning tables, so the projection may lean pessimistic, but that is only ROADMAP's hypothesis. The one reading that
bears on it, R0-P at -18.3 ± 2.5 on the training tables and -14.9 ± 3.5 on the held-out ones, is a difference of
+3.4 ± 4.3, and even taken whole it doesn't close a gap of 11.5.

In (B) the same arithmetic starts at R+'s -14.63 ± 1.13, which is already paired with these decks.

## The rule, fixed in advance

`read.rule`, on the prefix of shards every table has. z is the figure over its SE. **Winnings from bots
never outweigh a loss among copies.**

1. **Setting.** X is **S_fix** only if S_fix minus S_off and S_fix minus R4 both have z ≥ 2.5 in the
   arena. Otherwise, a tie included, it is **S_off**: simpler, cheaper, and the one the exploiters can
   read.
2. **Gain.** S_off **loses** if S_off minus R4 has z ≤ -2 in the arena or at the tables. Otherwise it
   **gains** if the arena's z is ≥ 2.5, or if the tables' z is ≥ 2.5 and the arena's estimate is at least 0.
   Otherwise no gain is shown. S_fix gains by step 1.
3. **Exploiters**, on S_off: a screen for a collapse, not a proof of robustness. De is what LBR6 wins
   from S_off minus what it wins from R4. An exploiter **passes** if De + 1.96 SE < Te (wide-T 20,
   fcpa6 10), **fails** if De is at least Te and De - 1.96 SE > 0, and is **open** otherwise. One that
   is missing, or whose SE is still above its Te when the cap stops the run, is **not read**.
4. **Forward.** X goes forward if it gains, both exploiters are read and neither fails. Forward means
   the searcher S1b would carry; S1b's gate decides its robustness at its own sizes. An open exploiter is
   named in the outcome and in the report.

**The split in two runs doesn't change the rule or any chance below.** Steps 1 and 2 need the strength run only, and
the exploiters play other deals. After it the outcome is either "no searcher goes forward", and nothing more is bought, or
"goes forward only once LBR6 on S_off is read". The exploiters' run then finishes steps 3 and 4 with both runs' files.
Each run is read once, after it ends or its cap stops it: there are no looks. After (B) the outcome says that
strength was read on R+ and the exploiters on R4.

The rule is the one the first review led to on 23 Dec, with the base in R+'s place. It was written before anything ran
on Mark 3; the free check, read before its last change, decides nothing.

**What each outcome's chance is** (`outcomes.py`, 20,000 simulated runs a row through the real rule, with
the SDs above):

| Truth against the base, bb/100 (LBR6 wins nothing more: De 0) | S_off forward | S_fix forward | Stopped by an exploiter | No gain shown, or loses |
| --- | --- | --- | --- | --- |
| Nothing gains anything | 0.8% | <0.1% | <0.1% | 99% |
| S_off +3 from the bots, 0 among copies | 43% | 0.1% | 0.6% | 57% |
| S_off +3 from the bots, **-2 among copies** | 12% | <0.1% | 0.2% | 87% |
| S_off +3 from the bots, **-3 among copies** | 4.9% | 0 | 0.1% | 95% |
| S_off +3 from the bots, **-5 among copies** | 0.3% | 0 | <0.1% | 100% |
| S_off +3 from the bots, +5 among copies | 91% | 0.6% | 1.2% | 7.4% |
| S_off +4.3 and +10, S_fix +0.5 on it (the V128 lab) | 97% | 1.7% | 1.4% | 0 |
| S_off +3 and +5, S_fix 5 better than S_off among copies | 13% | 84% | 1.2% | 1.3% |
| S_off +3 and +5, S_fix 5 worse than S_off among copies | 91% | 0 | 1.3% | 7.4% |

The base changes none of these chances: they depend on the sizes, the SDs and the rule, and the truths
are gains over whatever the base is. The price of protecting play among copies is in the second row: a
searcher that gains 3 from the bots and nothing among copies goes forward less than half the time. The
third row is what it still lets through: a loss of 2 among copies is too small for this arena to see
reliably.

| True De, wide-T and fcpa6 (the gain as in the V128 lab) | Forward | of which with an exploiter open | Stopped by an exploiter |
| --- | --- | --- | --- |
| 0 and 0 | 99% | 51% | 1.3% |
| +10 and +5, inside both limits | 80% | 75% | 20% |
| +20 and +10, at both limits | 25% | 25% | 75% |
| +30 and 0 | 12% | 11% | 88% |
| 0 and +15 | 11% | 10% | 89% |

**What the screen sees:**

| Screen | SE | Fails from an estimate of | Chance it fails at a true De of 0 | +5 | +10 | +20 | +30 | Caught 4 times in 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wide-t, 9,000 deals | 8.3 | +20 | 0.8% | 3.5% | 11% | 50% | 89% | +27 |
| fcpa6, 14,000 deals | 4.0 | +10 | 0.6% | 10% | 50% | 99% | 100% | +13 |

It can miss a moderate weakness: a De between fcpa6's limit of 10 and about +13, or wide-T's 20 and about
+27, can go forward and be found by S1b's gate, at the cost of that gate's run.

**Outcomes the table in "In short" leaves out:**

| Outcome | What it changes |
| --- | --- |
| An exploiter is open | nothing: S_off goes forward, the open one is named, and S1b's gate reads it at its own size |
| The exploiters' run is stopped by its cap too early to read one | C waits for that reading on more deals (a new plan and a cap) |
| S_fix is flat or behind | this setting stays out on Mark 3. It says nothing about multiway search in general (above, "S_fix at 200 buckets") |
| The check after the build says STOP | no answer; the leaf tables are looked at on a lab file at $0 before any other build |

**The leaf tables.** R4's (117.8 GB, about $2.40 a month in the bucket) are S1b's too if a searcher goes
forward **and R4 is still the base then**. Kevin is asked, with the result, for a date to delete them or to keep them
until S1b. R+'s go on 12 Jan 2027 as he already agreed; (B) is the last use of them.

Whatever the outcome, S (`multi=average` without the fix) must not be launched: the dated note in
`../launch/PLAN.md`.

## The runs, and the stops between

Each run has its own config, settings file and cap. `prepare.py settings` writes a settings file only when the step
before it allows the run.

| Way | Run | Config | Needs first |
| --- | --- | --- | --- |
| (A) 1 | the leaf tables of R4 | `leaf-build.json` | its cap |
| (A) 2 | strength on R4 | `strength-r4.json` | `table ready`, its cap |
| (A) 3 | the exploiters on R4 | `exploiters-r4.json` | `table ready`, a strength run (of (A) or (B)) that gained, its cap |
| (B) | strength on R+ | `strength-rplus.json` | its cap; R+'s tables still in the bucket |

After a gain in (B), with R4 still the base, come runs 1 and 3 of (A). For another base file the two configs are made again
from its size and sha256.

**The build.** It is the job that built R+'s tables on 11 Dec, `tools/s1b_r0s/job.py` on a c4a-highcpu-64,
unchanged, with one small step after it (below). Its config differs in the file, a new deal seed (1,316,456) and
no preflop tables; a test compares the two. The builder's code has changed since then (other table kinds were
added), so both versions built one lab table: all 73,598,400 values are equal. The table goes to the bucket **once**: the
double upload that took R+'s build over its cap is fixed (#246).

**Its machine keeps its disk** (`DELETE_WHEN_FINISHED=false`). With `true`, a failed upload or the cap would have deleted
the only copy (`REVIEW_2.md`, finding 1). So `cleanup` is a step of its own in `LAUNCH.md`, the same day, right after
`table ready` and the size of the bucket's copy. The stopped disk costs about $0.09 an hour, $2.14 a day. The play runs
keep `true`: their results are small and go up as they play.

**The stop after the build.** `prepare.py table` reads its records and says `table ready` or `STOP`:

- *Is it whole, and the right one?* R4's tree is R+'s, so R+'s own build is the measure: the same 45,999 turn
  starts one by one, 200 buckets, 16M deals and the new seed, deals a cell within 5%, a size within 100 bytes of
  117,757,797,630, a recorded sha256, and the pinned strategy file. The three bucket tables it was given must have the
  judged build's sha256s; `prepare.py sources` checks the Mac's copies before any money is spent. The bucket's copy must
  show the same size.
- *Do its numbers mean what they should?* Buckets are numbered by strength, so at every turn start a
  player's share of the pot must rise with their own bucket and fall with the other's. The build's last step
  (`tools/s1b_sc/leaf_build.py`) looks at 1,000 starts, going through the 16 lanes in turn. The median correlation must
  be at least 0.5, 99% of the starts above 0, and never five sampled ones in a row at or below it: a part of the
  build is 256 starts, five or six of the 1,000. Every start at or below 0 is listed.

**The bar holds in every lane** of a sound table (`dry_run/lanes.txt`, two lab files, all 45,999 starts in all 16 lanes): medians
0.909 and 0.884, at or below 0 in 113 and 63 of 735,984, and at most 3 of the 1,000 sampled starts in the worst lane.
So the 99% stays. All five damaged tables of `REVIEW_2.md` now give STOP, and the sound one is ready; before, three of the
five passed. Not testable at $0: whether 0.5 is too strict at 200 buckets. A STOP on that alone would be looked at, not
thrown away. Values given to the neighbouring start still pass (0.91): the header's list of starts is the check for
that.

**A few hands of play would be the weaker check.** It was tried first: with the seats swapped in the lab file's
table, S_off against its blueprint read +5.6 ± 11.2 on 1,680 hands at the seven
tables: no visible loss, and a reading sharp enough to show one takes tens of thousands of hands.

**The play runs**, on a c4a-highmem-64. Each checks its table's record, sha256 and header again and refuses to build
one. (B)'s config also pins the sha256 that the judged build recorded. R+'s tables were built before the look at the
values existed and were never read that way; what speaks for them is that sha256, and that S won its 8.72 with them.

**The upload.** 117.8 GB took 26 minutes, and a play run reads it back in 3. Both are inside the bucket's
region, so neither costs egress.

## Cost

`run_cost.py` puts each play run's real shards on 64 cores in the order the job starts them.

| Run | Core-hours, central and high | Hours | Central | High | Proposed cap | It buys |
| --- | --- | --- | --- | --- | --- | --- |
| Leaf tables of R4 | 249 | 5.0 and 5.9 | **$7.64** | $9.07 | **$10** | 6.5 h |
| Strength on R4 | 199 and 271 | 3.6 and 5.5 | **$8.39** | $12.83 | **$15** | 6.4 h |
| Exploiters on R4 | 206 and 314 | 3.8 and 6.3 | **$8.88** | $14.68 | **$17** | 7.3 h |
| Strength on R+ | 191 and 262 | 3.5 and 5.3 | **$8.12** | $12.45 | **$15** | 6.4 h |

**(A)** is $16.03 to the strength answer and $24.91 with the exploiters (high $36.58, caps $42 in all). **(B)** is
$8.12 to its answer (cap $15) and $24.64 with the tables and exploiters after a gain. The caps are marked not approved in
the settings examples. Each play run's leaves about an hour over its high case, for a Spot stop or two; the build's leaves 0.6.

**The build**: c4a-highcpu-64 Spot at $1.537 an hour with its disk and address. R+'s build took 4.35 hours (894,783
core-seconds); with the start, the checksum and one upload, 5.0 hours; high is 10% slower with one Spot stop. R+'s
cost $9.85, because of the second upload and a disk left for 17 hours.

**The play runs**: c4a-highmem-64 Spot at $2.342 an hour with its disk and address, and 0.35 hours (high 0.50) to
boot, build and load. The high case keeps the 85% packing of the 64 cores that was planned before; the central one uses
the **96.6%** measured over the judged run (`REVIEW_2.md`, finding 7), or the run's own schedule where that packs worse: a
short run has a longer tail for its size (96.0%, 93.6% and 95.8% in the table's order).

| Part | Core-hours | High | From |
| --- | --- | --- | --- |
| Tables, S_off, 210,000 hands | 92 | 110 | the judged run's 2.25 CPU seconds a hand of S, times the free check's 0.70 for S_off; high, times 1.2 |
| Tables, R4 against B0, the same hands ((A) only) | 8 | 10 | the judged run's 0.145 CPU seconds a hand of R+ against B0 |
| The judged S again, 1,680 hands ((B) only) | 1 | 1 | the judged run |
| Arena, 24,000 deals of S_off | 47 | 70 | the free check's 8.2 CPU seconds a deal, times 0.80 (S's CPU a hand in the judged run over the lab's); high, 1.2 instead; 45 seconds a shard to load, an estimate, high twice that |
| Arena, the same deals of S_fix | 48 | 73 | the same, 8.5 seconds |
| Speed, 600 deals an arm, and the arena's R4 side | 4 | 5 | the free check |
| LBR6 on S_off, 9,000 wide-T and 14,000 fcpa6 | 203 | 309 | the free check's 43 and 35 CPU seconds a deal, the same way, loading included |
| LBR6 on R4 and on R+ | 4 | 5 | the free check |

The arena's and LBR6's speeds on Mark 3 are not measured, only the tables'.

**What the split costs.** Strength and exploiters in one run would be about $16.20, so two starts and two tails cost about
$1.10 more when both are played. In exchange $8.88 is saved whenever no gain shows. What is lost then is S_off's
robustness reading, one of the three answers. It decides nothing without a gain.

**If the caps have to come down**, S_fix's arena arm goes first: about $1.90. The arena sees 4.6, a few tenths are expected,
and in the simulation S_fix is chosen under 2% of the time unless it is truly about 5 better. The rule
would then have to be cut to S_off's steps before the run: as written it gives "not read" without Da.

**The $15 version** the brief asked about is a strength run by itself: (B) is $8.12 with a $15 cap, and loses R4 and
robustness. Cutting its sizes in half as well would save about $4 and lose a small S_off gain at the tables (a true +3 is
read at 2.5 SE about 50% of the time, against 85%) and any S_fix minus S_off under about 6.5 in the arena. The likely answer
would be "no gain shown", which costs a second run.

If a cap stops a run, every condition stops at about the same share (the order interleaves them),
and the rule is read on that. Below about half of wide-T's deals the screen isn't read at all; the high
case is inside the cap, so this is unlikely. If the build's cap stops it, the parts are kept on its disk, and they are
useful only if Kevin sets a new cap.

**What S1b's gate would pay for a searcher.** The formal sizes of 22 Dec (`CLAUDE.md`: fcpa6 100,000 deals,
wide-T 22,000) were measured on blueprints. At this plan's rates S_off's side alone is about $29 and
$8 a reading. The exploiters' run's measured rates will price them properly.

## The four safeguards

1. **Trade-offs.**

| Choice | Saves | Possible cost to play | How it is measured |
| --- | --- | --- | --- |
| Strength first, the exploiters only after a gain | $8.88 when no gain shows | none: nothing goes forward unread. S_off's robustness stays unknown when it doesn't gain | the exploiters' run after a gain |
| (B): strength on R+, not on the file S1b would use | the leaf build and, after a gain, a second strength run | none to play: nothing is promoted, and S1b's gate reads strength on its own file. The gain on R4 could be about 1.7 smaller than read, or a gain only R4 has could be missed (above, "What a gain on R+ says") | S1b's gate; a strength run on the base, $8.39, if Kevin wants it sooner |
| Step 2 can pass a searcher that loses a little among copies | nothing: a stricter bar would stop good ones more often | a true -2 among copies goes forward about 1 time in 8, -3 1 in 20, -5 under 1% (first table above) | S1b's equilibrium condition, one seat among five |
| Step 2 needs an arena estimate of at least 0 | protects play among copies | a searcher that gains 3 from bots and nothing among copies is stopped more than half the time | reported either way; a new plan could read more deals |
| S_fix's table and exploiter readings left out | about $4, and a reading no budget here covers | **unknown** if S_fix is chosen: over the 2 bb/100 line, so it is Kevin's to accept | both owed before S_fix can go to S1b's gate |
| S_fix at 200 buckets, its opponents trained a third to a half as much as in the lab | an engine change and a lab check first | none to what goes forward (S_off is the default); S_fix may look worse than a retuned one would | the arena here; a coarser pooling in the lab, at $0, if multiway search is taken up again |
| S_pf left out | $2 to $4 | at most about 0.35 (97.5%) | the judged run, S_pf minus S |
| fcpa6 plays R+'s preflop, not R4's | nothing; it is the gate's exploiter and the formal test's | small: the two files are 1.7 bb/100 apart at the tables and fcpa6 wins the same from both. It could understate what an exploiter with R4's own preflop wins | not measured; the gate has the same choice (`../launch/PLAN.md`, row p) |
| R4's leaf tables at 16M deals, as R+'s | a longer build | the same noise as in the judged run, inside every reading | S_off minus R4 itself |
| The table's values are looked at, not played, before the play | about $1 | values given to a neighbouring turn start would pass the look; the header's list of starts is the check for that | the reading itself, and a session looks at the logs after 40 minutes |
| 9,000 and 14,000 LBR6 deals, a screen, not the formal sizes of 22 Dec (22,000 and 100,000) | about $30 | a De up to about +13 (fcpa6) or +27 (wide-T) slips past at least 1 time in 5. Nothing is promoted on it | S1b's gate at its own sizes, before any promotion |

2. **Free check.** `free_check/README.md`, done on 22 Dec at $0. On a lab file with Mark 3's menu (k10,
   64M iterations), 237 of 237 shards ran: no fallback, no illegal action, no arm clearly losing. S_off
   minus the blueprint was +7.5 ± 6.7 at the tables and +5.0 ± 11.5 among copies; S_fix +17.8 ± 9.0 and
   +7.3 ± 13.1. Against bets off the menu, wide-T won 235 ± 68 less from S_off than from the blueprint;
   fcpa6 10 ± 31 less. The blueprint lost its place in the abstract tree in 0.5% of its decisions at the
   tables. The sizes are too small to choose a searcher, and a 10-bucket file can't show finding 4 below.
   The lab file stands in for either base: it has the same menu and tree, and the
   searchers' code is the same. Its shards read with today's reader give the same figures.
3. **Coverage.**

| Reading | Opponents | Bets off the agent's menu | Not covered |
| --- | --- | --- | --- |
| Tables | the tuning tables' rule bots | yes, their own sizes | the held-out tables (S1b's gate) |
| Arena | copies of the base | no | any other strategy; the shared menu flatters the leaf values |
| LBR6-wide-T | a local best response, one seat | yes, seven sizes | only S_off; a lower bound on exploitability |
| LBR6-fcpa6 | the same, fold, call, pot, all-in | few | only S_off; its preflop is R+'s, not R4's |

   ABR6 and BR6 are not run; S1b's gate decides on them.
4. **Independent review.** Two, each by a fresh session: `REVIEW.md` (PR #310) on the plan for R+, "not ready"; and
   `REVIEW_2.md` (PR #312) on the plan for R4 in two runs, "ready after named fixes", no blocker. The manager checks
   the fixes of the second; no third review is planned.

**The second review's findings:**

| # | Finding | Answer |
| --- | --- | --- |
| 1 | the build's machine deletes the only copy of the table when it ends badly | fixed: `DELETE_WHEN_FINISHED=false` for that run, `cleanup` is its own step the same day, both rows of `LAUNCH.md` corrected. `recover` leaves the disk alone too (`tools/cloud/control.py`) |
| 2 | no outcome opens a paid S1b step, and a new training would make the tables stale | in "In short": the review's outcome table, the gap of 14.4, and the three ways with what each loses if the base changes. "Leans pessimistic" is now called a hypothesis, with the one reading that bears on it |
| 3 | the check of the table had three blind spots | all three closed: the look goes through all 16 lanes, five in a row stop it and every bad start is listed unrounded, and the bucket tables' sha256s are compared, on the Mac first. The bar was tested on sound lab tables before it was kept. The review's own script now gives STOP on all five damaged tables (`dry_run/README.md`) |
| 4 | half of the play's cost decides nothing when no gain shows | split into two runs, each with its config and cap. Strength on R+ first is way (B), built and checked too |
| 5 | S_fix's arena arm can hardly change the outcome | kept, as the review allows; priced, and named as the first thing to drop ("Cost") |
| 6 | the first review's finding 6 was only half answered | the reading of +0.07 ± 3.67 is cited, with that it was S; the count is printed beside Da |
| 7 | smaller points | the measured 96.6% packing in the central cost, 85% kept as the high case; `prepare.py settings` won't write a play run's settings without `table ready`; the row about resuming after a cap says that it needs a new cap |

**The first review's findings:**

| # | Finding | Answer |
| --- | --- | --- |
| 1 | the rule let bot winnings outweigh a loss among copies | fixed as proposed: steps 1 and 2 above; the simulation now has those cases |
| 2 | the free check had no results | done: `free_check/` |
| 3 | the plan left out the reading against B0 | in "In short" and in the outcome table |
| 4 | at 200 buckets S_fix is not the lab's S_fix | counted on the real 200-bucket tables, with the bar written first: it passes (`bucket_probe/`), so S_fix stays, in the arena only. The plan says a flat S_fix says nothing about multiway search in general |
| 5 | S_fix's table money would do more on the exploiters | done as its split A: S_fix in the arena only, wide-T 9,000 and fcpa6 14,000 deals, a failure needs De at or over Te |
| 6 | the arena's expected effects come from another game | V128's two readings cited, then (second review, 6) the one on the closest menu; `prepare.py result` prints the multiway decisions per 1,000 hands |
| 7 | the next step needs the leaf tables too | (B) needs none of R+'s after 12 Jan; R4's are new and have no date yet: Kevin is asked for one with the result |
| 8 | smaller points | formal sizes priced; the date fixed; the screen's cut-off stated (the replays are in (B) only); S_fix's cost now concerns the arena only |

## Seeds

`docs/research/seeds.json`, `s1b-searcher-check`, 1,316,451 to 1,316,480; the build's is 1,316,456. The judged
run's table seeds are used again on purpose, as above. The latency harness deals from seed + d, for timing only.

## What changed since `REVIEW_2.md`

It read `0529378`. In answer to it, on 23 Dec:

1. One play config became three: `strength-r4.json`, `exploiters-r4.json` and `strength-rplus.json`, with a settings
   example and a cap each. `searcher-check.json` is gone. The conditions of the first two together are the old ones, shard
   for shard (1,713 + 704 = 2,417).
2. (B)'s config is the plan of 22 Dec's on R+ at today's sizes, without its exploiters. It pairs with the judged
   run's S and B0 rows. The code for those (`read.judged_units`) is the first review's version, put back; on the real
   archive it gives the judged +8.72 ± 1.23 and -14.63 ± 1.13 again.
3. `leaf_build.py` and `prepare.py`: finding 3's three checks, finding 6's count, finding 7's gate.
4. The reader can read an exploiters' run with the strength run before it (`--strength`), and says what may be
   bought next. The bars, the steps and every size are unchanged.
5. The build's settings, `LAUNCH.md`, the costs and the caps.
6. The dry run was done again, both ways end to end (`dry_run/README.md`).

**From `REVIEW.md` to `REVIEW_2.md`** (it read `5ae04f9`): the rule's steps 1 and 2 (S_fix chosen among copies only; a
table gain counts only with an arena estimate of at least 0; an exploiter fails only at or over its Te); S_fix's
table hands dropped, wide-T to 9,000 and fcpa6 to 14,000 deals; the free check's results and the bucket probe; then the new base
R4, R4 against B0 on the same decks, R+ as the exploiters' third target, the leaf build with its stop, and
maniacs on its own line.

**Unchanged throughout**: S_off's and S_fix's settings, the tables, the decks, the other paid seeds, and the machine.
