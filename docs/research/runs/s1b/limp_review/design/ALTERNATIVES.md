# Item 9: a better experiment, or a better use of the budget? (19 Dec 2026, $0)

**Superseded where they differ by `SYNTHESIS.md`** (item 10, 23 Dec): rank 1 (the 2,048M repeat)
failed (+0.79 ± 0.33, z 2.40); rank 3 (more deals) was adopted by Kevin on 22 Dec. The
"second wall" below is not supported at full scale: Mark 3's 4,096M passed wide-T on fresh deals
(+0.78 ± 3.52, #311) and is S1b's base candidate. Rank 2 (the x4 split) can't run on Kevin's Mac
(disk); it is now an add-on to a later paid reading.

Draft, written before the other lanes report; item 10 revisits it. Figures are from the
repository; the pass probabilities use item 7's model (`FALLBACK.md`, `results/fallback.txt`)
and are rough until item 6's lane (power) reports.

## In plain words

- **The limp problem is mostly a multiway problem.** Limping trees reach flops with three or
  more players four times as often (16% of hands against 4%). Per hand, the exploiter wins less
  in those limped pots (74 to 86 bb/100) than in raised multiway pots (167 to 201). So the
  blueprint's multiway play is the weak spot, and limps expose more of it. Restricting limps (L2)
  hides the weak spot; fixing multiway play would keep all of the limps' strength. The fix
  (search in multiway pots) exists but cannot be measured yet: the exploiter is too slow against
  a searching agent in multiway pots (12 minutes or more a deal).
- **A second wall stands in front of every long-trained file, limps or not.** Off-menu bet sizes
  win a little more as any blueprint trains (item 7), and at 6,000 deals the wide-T exploiter
  cannot tell +4 from +10. A six-lean file at 4,096M passes it about a third of the time. The
  full-scale limp experiment (item 8) would likely end with neither arm passing, for reasons that
  have nothing to do with limps, unless the exploiters are read on more deals.
- **The best buys now, in order:** the 2,048M repeat (under $1); a full-scale breakdown of where
  Route L's +4.61 comes from (about $1 to $2, or $0 on Kevin's Mac), which says directly whether
  L2 can keep it; and more deals in the exploiter readings (Kevin's decision; under $2 a reading).
  Only then the full-scale S against L2 run (item 8, about $15 to $40).

## 1. Fix the weakness, or restrict limps?

**What the weakness is** (`../../blueprint2/route_l/diagnosis/README.md`):

- 98% of the lab excess (+7.25 ± 0.58 in flops of three or more) is in unraised limped pots,
  mostly LBR6 in the big blind (+4.79 ± 0.45 over all hands).
- It is a frequency effect: per hand, LBR6 wins less there than in raised multiway pots, which S
  also plays. More training does not remove it (32M to 64M flat; the crossover's wide-T 3+ part
  grows from +6.5 to +17.2 over its ladder).
- Unmerging does not remove it (E as exploitable as M).

**The options, with what each costs and what it keeps:**

| Option | Keeps limp strength? | Removes the excess? | Cost | Evidence |
| --- | --- | --- | --- | --- |
| L2 (restrict who limps) | unknown at scale; lab can't tell | about 55% (lab) | tree 1.05 x S | lab only (`limp_remedies`) |
| F, L1 (first-in or one limper) | unknown | no: +60 and +24 (off-tree over-limps) | | lab |
| M_nl (M's file, never limp at play time) | no: -2.60 ± 0.61 against M | partly, by construction | | lab |
| Search in limped multiway pots (S_fix on M) | yes, by design: the tree is M's | **unmeasured** | M's leaf tables (309.6 GB f32) | not readable: LBR6 against search is 12+ min a deal multiway |
| A richer postflop menu in limped multiway pots | yes | unknown | more slots | not tried; a lab screen is item 5's lane |
| Train longer | yes | no | | diagnosis, crossover |

**Verdict.** Fixing the weakness would keep more strength than restricting limps, by
construction, but the only built fix (search) cannot be measured by the exploiters we have. To
make it measurable at $0: an exploiter that asks a searching agent only about the hand it holds
(not its whole range), validated against LBR6 on blueprints first. That is engineering, not an
experiment, and it changes what is measured, so it needs its own validation before any gate uses
it. Until then, restricting limps is the only remedy that can pass today's gates.

## 2. A better use of the budget

Spent so far: about $58 of $2,000. Money is not the constraint; evidence is.

**Ranked by expected usable strength per dollar** (usable: passes both exploiters):

| Rank | Step | Cost | Expected gain | Notes |
| --- | --- | --- | --- | --- |
| 1 | **The 2,048M repeat** (item 7) | $0.3 to $0.6, cap $2 | +1.7 over R+ for the base, P about 0.9 at 120,000 hands | exploiters already passed |
| 2 | **Where Route L's +4.61 comes from**, by seat and line, at full scale | $0 on Kevin's Mac, or about $1 to $2 on a c4a-highcpu-64 | no strength itself; decides whether L2 or a remedy can keep it | below |
| 3 | **More deals in the exploiter readings** (item 6's cheapest design: fcpa6 100,000, wide-T 22,000) | about $1.20 a gate's readings (item 6) | unlocks files the 6,000-deal reading fails by noise | Kevin's decision: 6,000 deals is his margin-20 setting (3 Dec) |
| 4 | **S against L2 at full scale** (item 8), one seed each, to 4,096M | about $15 to $25; $40 with a second seed | L2 over S about +1.5 to +3.5 if it keeps half to most of M's +4.61 | worth it after 2 and 3 |
| 5 | A1: Mark 3 on to 8,192M | $13 to $25 a doubling | about +0.9 a doubling, shrinking | meets the same wide-T drift; checkpoint not verified |
| 6 | Q_re at full scale | about $300 | about +1 | `PLAN.md`: 0.004 bb/100 a dollar |

**Step 2 in detail.** Route L's x4 (+4.61 ± 0.45, L4096 against Mark 3's 4,096M, 120,000 hands
a table) is the only full-scale measure of what limps are worth. Nobody knows where it comes from:

- from the agent's own limps from UTG and HJ (L2 loses that part),
- from limps from CO, BTN and SB (L2 keeps it),
- or from playing pots where a bot limped first (class A: about a quarter of hands at the lab's
  tables; there the lab arms differed from S by at most 1.6).

Split the x4 hands by the first decision where the two files part (the judged run's diagnosis
method, `../../r0_search/DIAGNOSIS.md`) and by who limped. The split gives L2's retained share
directly, at full scale, without training anything. It is Kevin's open question from the
diagnosis ("whether to pay for a breakdown of L4096 and R+ by line at full scale"), and the
answer changes item 8's expected value more than any lab run can. Needs: x4's shard files or a
replay of its decks with per-hand lines (the files are on Kevin's Mac and in the bucket; an
administrative dependency, recorded once here).

**The script is ready** (`x4_split.py`; the README's last section says how to run it). It plays
each recorded hand again, exactly as the run did, to find where the two files part and who
limped, and checks both recorded results hand by hand. Its split rules are fixed in its notes and
in `PREREG.md`, amendment 2. The manager runs it on Kevin's Mac, where the files are; about 0.6
to 1.5 hours on 8 processes, $0.

**Step 3 in detail.** On item 6's model and planning figures (the lbr6_power lane's
`results/power.txt`; `fallback.py`, section 6, recomputes these with them), a file with a true
wide-T excess of 10 passes:

- Mark 3's 4,096M (SD 510 a deal): 0.33 at 6,000 deals, 0.83 at 22,000;
- a limped file such as L4096 (SD 669): 0.21 at 6,000, 0.60 at 22,000;
- a fresh L2 training (SD 669, and the spread between trainings): 0.24 at 6,000, 0.57 at 22,000.

L2 at 4,096M on fcpa6 (estimated true excess about +5: Mark 3's +1.25 plus 0.47 of Route L's limp
part; SD 478 and the spread between trainings) passes with P 0.32 at 20,000 deals and 0.86 at
100,000 (item 6's final fcpa6 tau, 1.16; 0.35 and 0.75 with its earlier 2.52). Item 6's cheapest design with a whole-gate pass probability of 0.80 at its planning
scenario is fcpa6 100,000 deals, wide-T 22,000 and strength 150,000 hands a table a read, about
$1.20 of reading. The gate formula (De + 1.96 SE < Te) and Te stay as they are; only the number
of deals changes, which sets the SE. The 6,000-deal count is a decision of 3 Dec tied to the
margin of 20, so it is Kevin's; the deal counts go to him with item 6's tables.

## 3. What would buy more strength than any limp rule

Stated once, for item 10:

- **Search is the larger lever.** The judged run's diagnosis put R+'s loss to B0 before the flop
  (-12.87 of -14.63), with -6.63 in limped pots and -5.68 in preflop folds where B0 plays on. The
  preflop search (S_pf, option B) passed its lab gate. A stronger base adds on top of search
  only by the unmeasured share alpha.
- **The off-menu drift** is a property of every blueprint here. Vre (the re-raise menu) is 74
  bb/100 less exploitable to wide-T at 2,048M lab, far more than any limp rule changes, but costs
  strength at matched iterations (-1.01 ± 0.50). Preflop search answers off-tree sizes at play
  time; whether it removes the drift in the agent (rather than the blueprint) is not measured.

## 4. What this draft does not know yet

- Whether L2 keeps M's strength at a scale where M beats S: item 1's lane (lab, 256M and 512M,
  four seeds).
- How much of LBR6's limped-pot excess is LBR6's slack rather than real exploitability: item 4's
  lane.
- Whether a remedy beats L2: item 5's lane.
- The gate's real power: item 6's lane.
