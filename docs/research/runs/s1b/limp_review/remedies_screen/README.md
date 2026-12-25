# S1b limp review, item 5: the targeted remedies screen (19 to 24 Dec 2026, $0)

A lab screen, not a gate. Nothing here promotes an agent or changes a gate, a rule, B0 or LBR6's
gates. Pre-registered in `PREREG.md`; the registered analysis was run once, on 23 Dec, when both
seeds were in (`results/analysis.txt`). Anything looked at afterwards is marked **after the fact**
(`after.py`, `after_a.py`, `after_off.py`, `after_b.py`). Follow-ups, each registered first and read once:
**part A** of `RUNG.md` (wide-T on seed 2, and both fixes together), the split (`SPLIT.md`) and the off-size
tests (`OFFSIZE.md`, `OFFSIZE2.md`) on 23 Dec, and **part B** of `RUNG.md`, four times the training, on 24 Dec.

## 1. In plain words

**Like you're five.** Our team is clumsy in crowded pots. Limping makes more crowded pots, so a bully
who hunts them wins more from us. One bully trick works best: a raise the size of the pot, a move our
team was never taught. We could limp less (fewer crowded pots, same clumsiness) or teach the team the
move. This test taught it the move. The team got clearly better in crowded pots, though not perfect.
Then we found a second trick, and taught the team that one too. Knowing both works better than either.
But when the bully uses a smaller or bigger raise than the one we practised, the lesson helps only about
half as much. Last, we let every team practise four times longer. The team that limps and knows both tricks is
much harder to bully, and still wins more than the team that doesn't limp, though a little less than the one that
only limps. The team that limps less wins no more than the team that doesn't.

**The answers.**

- **In limped pots, the raise's repair shrinks a lot when the attacker changes its size.** We trained on one
  pot; here the attacker raises half a pot or two pots. By the registered rule the repair **does not hold** for L2W (0.10
  of L2's loss, 0.42 at the trained size), is **not settled** for MW, on the bad side (0.24, was 0.45), and
  **holds** for MWI (0.42, was 0.57). MWI's lead comes from meeting fewer of these pots: hand for hand MW and
  MWI both lose about a quarter less than M (after the fact).
- **With four times the training, MWI keeps more than half of limping's strength, and the hole stays closed** (256M
  iterations, one training each). Our own registered test saw no loss: at the seven tuning tables M beats the
  no-limp tree S by 2.26 ± 0.71 bb/100 and MWI by 2.30 ± 0.71. **A test about six times finer, run right after on
  the same files, does see one**: over ten weaker tables M beats S by 2.25 ± 0.12 and MWI by 1.35 ± 0.12, so MWI is
  0.91 ± 0.12 behind M (section 6). The exploiter's extra gain in multiway pots is +6.87 from M and +0.26 from MWI.
- **L2W loses M's strength there**: −0.28 ± 0.68 against S, 2.54 ± 0.78 behind M. It is safe, but no stronger
  than not limping, so it is no longer an equal choice.
- **At the attacker's other raise sizes MWI and L2W still pass the screen's rule; MW doesn't.** Over all multiway flops
  the exploiter wins 9.36 bb/100 more from M than from the no-limp tree, 2.52 more from MWI and 2.01 more
  from L2W. MW's 4.96 is just over half of M's. The raise still helps in raised pots, and MWI and L2W also
  play fewer limped ones.
- **Against the raise it trained on, limps can be kept and most of this hole closed.** Putting a pot-size
  raise on our own menu in pots of three or more (arm MW) cuts what the exploiter gains over the no-limp
  tree in those pots from +6.87 to +2.10 bb/100. It passes every registered rule, on both seeds.
- **Why it works: mostly because the raise is read as what it is.** With MW's misreading switched back on
  (a pot raise taken for an all-in), MW loses about as much as M again. That puts 0.85 of the repair on
  reading (95% 0.66 to 1.03: "leans to", not settled), and the test is biased towards that answer. It fits
  the off-size result: a raise that isn't on the menu is still misread, only less badly.
- **It is a repair, not avoidance** (after the fact). MW reaches limped multiway pots as often as M
  (9.1% and 9.2% of the exploiter's hands) and loses about half as much in each: 0.42 against 0.77 bb.
- **It doesn't close all of it.** In limped pots of three or more, +3.85 ± 0.28 of M's +7.04 is left.
  The registered figure looks better (69% gone) because the new raise also helps in raised multiway
  pots, and it would help the no-limp tree there too.
- **The hole was never only about limps.** The same raise makes S, the tree Mark 3 uses, 2.55 ± 0.95
  bb/100 harder to exploit.
- **There is a second hole, and this raise doesn't touch it.** When someone limps and gets raised by an
  unusual amount, the other exploiter (wide-T) wins 56 bb/100 from M in those hands, which S never
  plays. Isolation raises that grow with the limpers (MI) cut that to 27. This was first seen after the
  fact on seed 1, and it repeated on seed 2.
- **Both fixes work together (MWI), and pass every rule.** The first exploiter's extra gain in multiway
  pots falls from +6.87 to +0.67 ± 0.56, about as low as the cheapest arm (L2W). The second hole is cut by
  almost half, not closed: 31 bb/100 of 56 stays. And MWI's tree is smaller than MW's.
- **wide-T couldn't settle the sizes question** (−4.86 ± 2.55 for MW against M, just short of the bar): it
  plays a limped multiway pot in only 0.8% of its hands. That is why the off-size test above was run.
- **The fixes cost some strength.** At 64M the trees with the multiway raise looked 1.44 ±
  0.68 bb/100 weaker (after the fact). At 256M MW is 0.78 ± 0.74 behind M. The finer test puts
  the cost of both fixes together at 0.91 ± 0.12, and it didn't play MW.
- **Most of that strength may come from handling other people's limps, not from limping ourselves.** The router R
  plays S's tree, where only the small blind limps first, and switches to M's once an opponent limps. It beats S by
  1.76 ± 0.47, only 0.50 ± 0.53 behind M. The tuning tables' weak players limp a lot, so this may not carry over to
  stronger opponents.

**Which remedy goes into the full-scale design?** Both raises together, on the M tree: **MWI**. Of the arms read
at both sets of raise sizes, it is the only one that passes the hole's rule at both and is stronger than S at 256M.
What it costs is about 0.9 bb/100 of M's 2.25 at weaker tables, 1.8 of 2.8 at the exam's three weak kinds. What it buys is
an exploiter that wins 6.2 ± 1.3 bb/100 less.
It doesn't close everything: at 64M an attacker free to pick its size still wins at least 5.3 bb/100 from MWI in
limped multiway pots, against at least 9.2 from M. This is a lab with 10 card groups and one training of each tree
at 256M, so it is a reason to put MWI in the design, not proof that it will hold at full size.

## 2. The options, ranked

bb/100. **X3** is what LBR6-fcpa6 wins against the arm minus what it wins against S, in hands with
three or more players at the flop; M's is +6.87 ± 0.58. **T − T(M)** is strength at the seven tuning
tables against M's. Tree size is in slots, times S's. X3 and the verdicts are at the trained raise size. At
half a pot and two pots (section 4) MWI and L2W still close the hole by the rule and MW doesn't. The table is the
64M screen, two trainings an arm; section 6 has 256M.

| # | Option | Arm | X3 | T − T(M) | Tree | Code | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | **A and B together**, limps everywhere | MWI | **+0.67 ± 0.56** | −1.22 ± 1.43 | 3.15 (M 2.48) | `Size::Iso`, done | **Closes the hole, and cuts the second one by almost half. Stronger than S at 256M, 0.9 behind M.** The pick |
| 2 | **B. Multiway pot-size raise**, limps everywhere | MW | **+2.10 ± 0.58** | −1.28 ± 1.39 | 3.94 | menu text only | **Closes the hole by the rule**; leaves the second one. A bigger tree than MWI |
| 3 | **B with L2's limps** | L2W | **+0.09 ± 0.55** | −0.72 ± 1.41 | 1.42 | menu text only | **Closes it, and adds to L2** (−3.69 ± 0.56). Cheapest, but **loses M's strength at 256M** |
| 4 | **A. Isolation raises that grow with limpers** | MI | +5.65 ± 0.55 | +1.53 ± 1.38 | 2.13 | `Size::Iso`, done | Fails this hole's rule (18% closed). The fix for the second hole, on both seeds. Makes M's tree smaller |
| 5 | **E. Understand limps, never limp** (router) | R | +3.67 ± 0.29 of +13.14 † | +1.78 ± 0.97 | S and M files | none | Passes as written, and keeps M's strength at 256M (+1.76 ± 0.47 over S). But it needs two files, gives up our own limps, and the gate's exploiters never limp first, so they can't see its weak side: M's hole, whenever an opponent limps |
| 6 | **F. Expand only limped multiway lines** | not run | | | under 3.94 | tree builder | Weaker case now: the raise helps raised multiway pots about as much, and F would drop that |
| 7 | **C. More buckets on limped multiway flops** | not run | | | up to the bucket factor | new lookup | No evidence for it: the excess is as large at 200 buckets and 4,096M as at 10 and 64M |
| 8 | **D. Better handling of excluded limps** | not run | | | 1.0 | new read rule | Only matters for trees that leave limps out. L2's one gap is rare (#303) |
| 9 | **G. Last-node play after a misread** | M_ln | +7.12 ± 0.58 | not run | 1.0 | exists | **Worse**: +0.74 ± 0.17 for the exploiter in total. Drop it |
| 10 | **G. Search in limped multiway pots** | not run | | | leaf tables | exists | Can't be measured: LBR6 needs over 12 minutes a deal against it |

† R's X3 is read with an exploiter that limps like M; M's figure there is +13.14 ± 0.65.

**Overhead at lab scale**, two trainings each: MW's file is 1.31 times M's (1,218 and 933 MB), its
peak memory 7.0 against 5.7 GB, and an iteration visits 1.02 times the nodes. MWI's file is 1.10 times
M's (1,025 MB, peak 6.1 GB), with 0.96 times the nodes. L2W's file is 1.17 times S's. Reading either
costs what reading M or L2 costs. At full scale memory follows the slots, so MW needs up to 1.6 times M's.

## 3. The registered rules, as read

Y's figures over M, pooled over two seeds; the conditions are PREREG.md's section 6.

| | MW | L2W | R | MI | M_ln |
| --- | --- | --- | --- | --- | --- |
| X3(Y) / X3(M), at most 0.5 | 0.31 | 0.01 | 0.28 | 0.82 | 1.04 |
| D3 z, at most −2.5, both seeds below 0 | −7.6 | −11.0 | −15.9 | −2.0 | +2.3 |
| Closes the hole | **yes** | **yes** | **yes** | no | no |
| T(Y) − T(M), z above −2 | −0.92 | −0.51 | +1.83 | +1.11 | not run |
| wide-T flag (seed 1) | none | none | none ‡ | none | not run |
| **Answers the question at lab scale** | **yes** | **yes** | **yes** | no | no |

- L2W adds to L2 (z −6.5) and keeps L2's strength (−0.03 ± 1.33).
- **B is a general multiway fix** by the registered test: De(SW) −2.55 ± 0.95, z −2.69.
- **fc6**, the exploiter without its own bets and raises: X3 falls from +6.87 to +1.27, a share of
  0.18. Under 0.25 means its bets and raises are where the excess comes from, as B's case needs.
- **MWI** (registered in `RUNG.md`, trained after the screen): X3 ratio 0.10; D3 −6.20 ± 0.62, z −10.0, both
  seeds below 0; T(Y) − T(M) z −0.85; no wide-T flag on two seeds; second hole cut on both seeds (−27.0 and
  −24.1). **It answers the question at lab scale.** It beats MW on X3 by 1.43 ± 0.61.
- ‡ R plays exactly as S against wide-T, so "no flag" there says nothing about R.

Seeds, X3 over S (s1, s2): M +6.09, +7.66; MW +2.89, +1.31; L2W +1.32, −1.14; L2 +4.31, +3.25; MI
+6.02, +5.28; SW −2.35, −2.99. M and L2 repeat the earlier lab trainings (+7.25 and +3.23).

## 4. What the raise repairs, and what it leaves

The mechanism lane (#303) showed what the exploiter's pot-size raise is **worth** against trees that
lack it: +3.99 ± 0.31 against M and +1.92 ± 0.21 against L2 in limped pots of three or more. That is
sensitivity to the attacker's raise. Whether adding the raise to our own menu **repairs** anything
needed a training, and this is it.

**It does repair it, for the most part, at the size it trained on.** In the same pots the loss falls by
3.19 ± 0.35 in M's tree (MW) and by 1.29 ± 0.24 in L2's (L2W). Set beside #303's figures, from other
trainings, that is roughly four fifths and two thirds of what the raise was worth. The rest of the loss stays.

After the fact, fcpa6, both seeds; reach is the share of the exploiter's hands:

| Limped, 3+ at the flop | Reach | Loss a hand (bb) | bb/100 | In the big blind, a hand (bb) |
| --- | ---: | ---: | ---: | ---: |
| M | 9.15% | 0.77 ± 0.03 | +7.04 | 1.95 ± 0.12 |
| **MW** | 9.08% | **0.42 ± 0.03** | +3.85 | **0.89 ± 0.12** |
| L2 | 4.11% | 0.75 ± 0.05 | +3.10 | 1.85 ± 0.17 |
| **L2W** | 3.95% | **0.46 ± 0.06** | +1.81 | **0.82 ± 0.18** |
| MI | 7.01% | 0.83 ± 0.04 | +5.84 | 1.99 ± 0.14 |

L2 and MI meet fewer of these pots and play them no better. MW and L2W meet as many and play them
better. In raised pots of three or more the raise does the same for S (1.90 to 1.25 bb a hand).

**Against a no-limp tree that also has the raise, limps still cost something** (after the fact): MW
minus SW is +4.77 ± 0.60 in flops of three or more and +3.36 ± 1.04 in total. L2W minus SW is +2.76 ±
0.56 and +2.00 ± 1.00. So "MW is as hard to exploit as S" (+0.81 ± 1.02 in total) is true against the
S we have, not against the best S we could train.

**The second hole**: all pots limped and then raised, wide-T, both seeds weighted (18,000 deals). Reach and
loss a hand are after the fact, seed 1 then seed 2.

| | Reach | Loss a hand (bb) | bb/100 over S |
| --- | ---: | ---: | ---: |
| M | 14.9%, 15.4% | 3.76, 3.66 | +56.2 ± 2.7 |
| MW | 15.3%, 15.2% | 3.84, 3.70 | +57.2 ± 2.7 |
| **MI** | 10.4%, 10.5% | **2.15, 2.89** | +27.2 ± 2.1 |
| **MWI** | 10.7%, 10.4% | **2.73, 3.09** | +31.2 ± 2.1 |
| L2W | 5.2%, 4.9% | 4.63, 3.74 | +20.1 ± 1.6 |

M reads every isolation raise as 2.5bb. **MI's gain repeats on seed 2** by the registered rule: MI minus M
−26.0 ± 3.6, z −7.2 (seed 1, which suggested it, −33.9). It meets fewer of these pots and loses less in each.
L2W meets few of them, and plays them no better. In total wide-T still wins less against every limping arm
than against S (M −13.7 ± 5.3, MWI −28.2 ± 5.2), because it gives up more in raised pots, so the gate's
total does not show this hole.

**Both fixes together** keep what each does alone. Against fcpa6, MWI plays limped multiway pots as well as
MW (0.43 and 0.42 bb a hand lost) and meets fewer of them, as MI does (7.1% against 9.1%), so +3.01 ± 0.28 of
M's +7.04 stays there. In total fcpa6 wins no more from MWI than from S (−0.29 ± 1.00), but 2.26 ± 1.02 more
than from SW, the no-limp tree with the raise.

**Off the size it was trained on** (W2-a, both seeds weighted): in flops of three or more wide-T wins +10.12 ±
2.43 over S from M and +5.73 ± 2.41 from MW. The difference, −4.86 ± 2.55, is z −1.91 where "holds" needed −2:
**not settled**. The parts say more than the total. The gain is in raised pots (−5.20 ± 2.03). In limped pots
MW is 0.84 ± 0.28 **worse** than M, in 0.8% of wide-T's hands: wide-T raises over limpers, so it plays these pots
twelve times less often than fcpa6. This reading can't settle the question where the hole is.

**The direct test** (`OFFSIZE.md`, `results/offsize.txt`): `off6`, fcpa6's own preflop play with bets and
raises of half a pot and two pots in place of one pot. Limped pots of three or more, both seeds, bb/100:

| | One pot (fcpa6) | Repaired | Half and two pots (`off6`) | Repaired (95%) | Rule |
| --- | ---: | ---: | ---: | ---: | --- |
| M | +7.04 ± 0.32 | | **+9.16 ± 0.35** | | |
| MW | +3.85 ± 0.31 | 0.45 | +6.92 ± 0.34 | 0.24 (0.17 to 0.32) | not settled, on the does-not-hold side |
| **MWI** | +3.01 ± 0.28 | 0.57 | +5.31 ± 0.30 | **0.42 (0.36 to 0.48)** | **holds** |

- **M's hole is bigger than fcpa6 showed**: these sizes win 2.12 ± 0.22 more there than one pot does.
- After the fact (`results/after_off.txt`): a hand in these pots costs M 1.00 bb, MW 0.76 and MWI 0.75. So
  both play them about a quarter better, and MWI's extra share is meeting fewer of them (7.1% against 9.1%).
- In all flops of three or more the repair is about as large as at the trained size: MW 4.40 ± 0.66 and MWI
  6.84 ± 0.66 less than M (4.77 and 6.20 with fcpa6). Raised pots make up the difference.

**The same exploiter against every arm** (`OFFSIZE2.md`, `results/offsize2.txt`), all flops of three or more, over
S, both seeds. The rule is the screen's: at most half of M's X3, and below M at z −2.5 on both seeds.

| | X3, one pot | X3, half and two pots | Share of M's | Closes the hole there | Total over S there |
| --- | ---: | ---: | ---: | --- | ---: |
| M | +6.87 | **+9.36 ± 0.63** | | | +8.49 ± 1.07 |
| MW | +2.10 | +4.96 ± 0.64 | 0.53 | **no** | +3.86 ± 1.08 |
| **MWI** | +0.67 | **+2.52 ± 0.61** | 0.27 | **yes** | +1.61 ± 1.04 |
| L2 | +3.78 | +4.39 ± 0.57 | 0.47 | yes | +5.28 ± 1.01 |
| **L2W** | +0.09 | **+2.01 ± 0.59** | 0.21 | **yes** | +1.43 ± 1.03 |
| SW | −2.67 | −2.37 ± 0.53 | | | −2.44 ± 0.96 |

- **L2W's repair in limped pots does not hold**: 0.10 of L2's loss there (95% −0.03 to 0.22), +3.94 to +3.56. What
  keeps L2W low is L2's fewer limps and the raise's help in raised pots.
- **The general multiway help does carry over**: SW stays as far below S as at one pot.
- Against SW, limps cost more at these sizes: MWI +4.90 ± 0.60 and L2W +4.38 ± 0.58 (one pot: +3.33, +2.76).

## 5. What this screen can and cannot tell apart

Four causes were on the table for the limped multiway leak.

| Cause | What the screen says |
| --- | --- |
| (a) A size missing from our multiway menu | **The smaller part, by the split below.** Having trained against the raise adds little once the raise is misread again |
| (b) Translation of off-menu raises | **Leans to the larger part**: 0.85 of the repair (0.66 to 1.03). What it isn't: checking and calling after the misread, since M_ln, which plays on normally, changes these pots by −0.07 ± 0.07 |
| (c) Too few training visits | **Not the part that closed**: MW had the same iterations and meets these pots no more often, and still loses less. **Nor does more training shrink what's left**: from 64M to 256M, on the same deals, limped pots of three or more cost M +6.47 and then +6.51, MW +4.52 and +4.41, MWI +3.09 and +3.12 |
| (d) Card buckets | **Not the part that closed**: every arm has the same 10 buckets. It could be in what's left. Nothing here varies it |

What is left in limped pots still comes from the exploiter's own bets and raises: without them (fc6)
its gain over S there is +0.19 ± 0.15 against M and +0.44 ± 0.15 against MW.

**The split** (`SPLIT.md`, `results/split.txt`): MW's files read with the old misreading switched back on
(MWx), so a pot raise in a pot of three or more reaches MW as all in, as it reaches M. In limped pots of
three or more MWx loses 2.68 ± 0.18 more than MW, nearly the whole repair (3.19 ± 0.35), and about what
M loses (−0.51 ± 0.34). The control, an exploiter that never raises the pot, shows no side effect (−0.02 ±
0.05). **Share of the repair from reading the raise right: 0.85 ± 0.09, 95% 0.66 to 1.03, "leans to (b)".** The
bias registered beforehand pushes this share up, since MW learned that an all-in there means a stronger
hand, so read it as "at most about that much".

This doesn't mean a play-time rule could do the job without training. M's tree has no raise but all in in
these pots, so there is nothing else to read a raise as. The menu needs the raise so that it can be read,
and each size it lacks stays partly misread.

**What would split the rest, at $0.** For (d), S, L2 and L2W at 30 buckets, one training each: about 5 to 6
container hours (an estimate from the 10-bucket times).

## 6. Strength, and the hole, at 256M

**Part B of `RUNG.md`, read once on 24 Dec** (`results/rung_b.txt`): seed 1's files trained on from 64M to 256M, 60,030
hands a table at the seven tuning tables, fcpa6 on the screen's 100,000 deals. bb/100:

| | Strength against S | Against M | Loses M's strength | X3 over S (64M) | Share of M's | Hole still closed | fcpa6 total over S |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: |
| M | **+2.26 ± 0.71** | | | +6.87 ± 0.74 (+6.09) | | | +4.38 ± 1.36 |
| MW | +1.48 ± 0.71 | −0.78 ± 0.74 | no | +2.65 ± 0.77 (+2.89) | 0.39 | yes | +1.11 ± 1.38 |
| **MWI** | **+2.30 ± 0.71** | **+0.04 ± 0.76** | **no** | **+0.26 ± 0.73** (+1.62) | 0.04 | **yes** | **−1.80 ± 1.32** |
| L2W | −0.28 ± 0.68 | −2.54 ± 0.78 | **yes** (z −3.26) | −0.42 ± 0.71 (+1.32) | under 0 | yes | +0.28 ± 1.32 |
| SW | −0.37 ± 0.67 | −2.64 ± 0.79 | yes (z −3.34) | −1.98 ± 0.65 (−2.35) | under 0 | yes | −2.42 ± 1.25 |
| R | +1.76 ± 0.47 | −0.50 ± 0.53 | no | not read | | | |

- **Limping everywhere is worth about 2 bb/100 at this length**, as #297 found (M +2.18 ± 0.27, preliminary). At
  64M nothing showed yet. R, which limps first only in the small blind, gets +1.76 ± 0.47: at these tables most of
  the gain may be knowing what to do after someone else limps. R with MWI's tree in place of M's wasn't tried.
- **MWI passes both registered conditions**: "loses M's strength" is false and "still closed" is true. The finer test
  below shows that the first one was too coarse to see a real loss.
- **The raise doesn't replace limps.** MW beats SW, the no-limp tree with the same raise, by 1.85 ± 0.78 (registered
  figure). MWI beats SW by 2.68 ± 0.77 (after the fact, `results/after_b.txt`).
- **L2W is as strong as S, not as M.** L2 wasn't trained to 256M here, so this can't say whether its fewer limps or
  the raise cost it.
- **In limped pots of three or more nothing moved** with four times the training: M +6.51, MW +4.41, MWI +3.12, L2W
  +2.17. MWI's total is below S's because the exploiter wins less from it in raised multiway pots (−3.15 ± 0.65).
- **What these errors leave out:** they count the cards, not the luck of one training. As far as the cards go, MWI
  could still be about 1.5 bb/100 behind M by this test alone.

**The bigger tree's check, on the same three files** (`docs/research/runs/big_tree/free_check/AT_256M.md`, its commands
as written, 24 Dec, after everything above had been read and committed; raw files in `results/bigtree/`). 20,000
sessions of 300 hands a table, fresh cards. "Route L's tree" is M, "this tree" is MWI, "today's" is S. The reader's
whole output, bb/100:

| Table | Route L's tree minus today's | This tree minus today's |
| --- | --- | --- |
| mixed | +2.67 ± 0.37 | +2.03 ± 0.36 |
| stations | +1.10 ± 0.65 | +0.74 ± 0.66 |
| nits | +4.07 ± 0.13 | +1.15 ± 0.13 |
| tags | +2.67 ± 0.21 | +0.44 ± 0.20 |
| lags | +1.84 ± 0.33 | +0.21 ± 0.32 |
| maniacs | -0.61 ± 0.50 | +0.52 ± 0.48 |
| fish247 | +2.47 ± 0.30 | +5.44 ± 0.30 |
| formula | +3.31 ± 0.33 | +1.72 ± 0.31 |
| amateur | +2.25 ± 0.40 | -0.09 ± 0.38 |
| learned | +2.78 ± 0.37 | +1.31 ± 0.35 |
| raise | +11.68 ± 0.90 | +64.29 ± 0.91 |
| **All ten** | +2.25 ± 0.12 | +1.35 ± 0.12 |
| **The exam's three kinds** | +2.78 ± 0.21 | +0.98 ± 0.20 |

Rule 1: Route L's tree is ahead of today's by 2 errors, over the ten and over the three
Rule 2: this tree is ahead of today's by 2 errors, over the ten and over the three
Rule 3: against the bots that always raise the pot, this tree is +64.29 ± 0.91 against today's: not more than 2 behind

ANSWER: the tables pass. If #302's own two conditions hold too (LAUNCH.md), the plan goes to the owner again

sha256 of the three files:

```
0c238fe09046673ea0a38a8f58b089c8d35a1281db83189fa18b43653d93a550  S_1/strategy-256000000.bps
e23f17b94327ebc4d6582a3b64444b35d13de518b177ce57e9682649a863f6c9  M_1/strategy-256000000.bps
5a7923607131e68c9e33886bed944c627910de59eadfc2e535db476569c759f6  MWI_1/strategy-256000000.bps
```

**MWI against M, which the reader doesn't print** (after the fact, `after_bigtree.py`, the same cards): all ten **−0.91 ±
0.12**, the seven tuning tables −0.52 ± 0.15, the exam's three kinds −1.80 ± 0.21. MWI is ahead only at `fish247` (+2.97
± 0.31) and `maniacs` (+1.13 ± 0.50), and against the pot raisers (+52.6 ± 1.0); without `fish247` the seven read −1.11 ± 0.17.

- The two tests agree: −0.52 is well inside +0.04 ± 0.76. The finer one simply sees more.
- **So the plan's first condition on this page passes as registered, but only because our test was coarse.** By
  the same 2-error rule on the finer figures, at the same seven tables, MWI does lose some of M's strength (z −3.5).
  Whoever decides on the paid run should weigh both figures. Nothing registered is changed by it.
- Still one training of each tree. That page's own second trainings of this tree agreed within 0.2 over the ten tables.

**At 64M** (the screen, two trainings an arm) nothing could be told apart:

| Against S at the seven tables | Seed 1 | Seed 2 | Pooled |
| --- | ---: | ---: | ---: |
| M | −2.98 ± 1.87 | +1.50 ± 1.77 | −0.74 ± 1.29 |
| MW | −2.16 ± 1.85 | −1.87 ± 1.79 | −2.02 ± 1.29 |
| L2W | −1.86 ± 1.75 | −1.06 ± 1.79 | −1.46 ± 1.25 |
| L2 | −2.39 ± 1.76 | −0.47 ± 1.67 | −1.43 ± 1.21 |
| MI | −0.84 ± 1.75 | +2.42 ± 1.80 | +0.79 ± 1.25 |
| MWI | −3.04 ± 1.84 | −0.88 ± 1.81 | −1.96 ± 1.29 |
| SW | −1.01 ± 1.73 | −2.37 ± 1.70 | −1.69 ± 1.21 |
| R | −1.04 ± 1.24 | +3.13 ± 1.16 | +1.04 ± 0.85 |

"Keeps M's strength" passed there only because no loss was significant. After the fact, the four trees with the
multiway raise were on average **1.44 ± 0.68** weaker than the same trees without it, z −2.1. At 256M the two
pairs that can be compared are −0.78 ± 0.74 (MW against M) and −0.37 ± 0.67 (SW against S): smaller, and
neither differs from zero. That fits a bigger tree needing more training, but doesn't prove it.

Both seeds meet the same decks and deals. Counting that (after the fact) moves the 64M SEs by at most
0.07 and changes no rule.

## 7. For the full-scale design

1. **Carry both raises on the M tree (MWI)**: the pot-size raise in multiway pots (B2) and isolation raises that grow
   with the limpers (A). Each fixes its own hole and they work together. 3.15 times S's slots, less than
   MW's 3.94. Both are menu text now that `Size::Iso` is in.
2. **L2W is not an equal fallback any more.** It is as safe as MWI and less than half the size, but at 256M it is only
   as strong as S. It would make sense only if MWI's tree can't be paid for.
3. **For a no-limp tree, the raise makes it safer at no strength cost we can see**: SW against S −0.37 ± 0.67 at
   1.36 times the tree, and 2.42 ± 1.25 less for fcpa6.
4. **The two questions that were open are read.** Does strength survive? In part for MWI (1.35 of M's 2.25 over
   S), no for L2W. Is it safe at other raise sizes? By the screen's rule yes for both, but in limped pots the
   raise is a partial fix (section 4), and that was read at 64M only. If the design wants more of the hole
   closed, the next arm to screen at $0 is MWI with a second multiway raise size. It isn't registered or
   started, and nothing here says how much it would repair.
5. **Whether to pay for training it is decided in `docs/research/runs/big_tree/PLAN.md`**, not here. Its tables pass, and
   its two conditions on this page hold as registered, so by its rules it goes back to the owner. The figure to have in view
   there is MWI's 0.91 ± 0.12 behind M (section 6).

## 8. Limits

- Lab scale: 10 buckets; 64M iterations with two trainings an arm, 256M with one. The sizes may not carry to 200 buckets
  and 4,096M; the lab's M excess did (+7.25 lab, +9.27 ± 3.38 full scale in total).
- LBR6 is a local best response with S's preflop, not the worst case. #301 and #303 found an exploiter
  playing the arm's own preflop wins about twice as much from M. MW was not read that way.
- Most readings of MW and MWI use the raise size they trained on. `off6` is one other set of sizes; an
  attacker free to choose wins at least the larger of the two readings.
- MWI was put together after seeing seed 1's results. Its trainings are new and seed 2's wide-T deals are fresh,
  but its fcpa6 deals and tables are the screen's.
- Not read at 256M: `off6` and wide-T, so the other raise sizes and the second hole are known at 64M only.
- Never read: held-out tables. Tuning tables only.

## 9. What ran, and what went wrong

- 14 trainings (21.7 hours of wall time) and 68 readings (9.1 hours, partly at the same time), 19 to
  23 Dec, in this container: **$0**. Seeds 1,316,241 to 1,316,254 and 1,316,261 to 1,316,270. Every
  reading ended with exit 0 (`results/steps.jsonl`); file sha256s are in `results/train.jsonl`, binaries
  in `results/binaries_sha256.txt`.
- **S_1 was restarted twice on 19 Dec.** First on purpose, to keep its checkpoint; then the trainer
  stopped because I had deleted an early export it still needed. About two hours lost, nothing read.
- **The usage stop, 20 to 22 Dec.** The weekly Claude limit stopped the session on 20 Dec at about
  06:30 UTC and the container followed between 07:27 and 07:47. Resumed 22 Dec, 18:07 UTC. Gap about 59
  hours; lost under 20 minutes of L2W_1's training.
- **A container restart, 22 Dec, 20:10 UTC**, cause not known; a few minutes of M_2's training lost.
- **A glimpse.** On 22 Dec, checking what had survived, I saw one line of the SW_1 table reading before
  the analysis. Nothing was changed or chosen because of it.
- **Part A** (23 Dec): 2 trainings (3.2 hours), 12 readings (3.1 hours), seeds 1,316,284, 1,316,290 and
  1,316,291. The registered script stopped partway through its first run, on a printed row for a group with
  no deals: S and SW never play a limped pot of three or more, so its spread is 0 and the weighting divided by
  zero. I had then seen M, MW and part of SW against S. Only the printing of such rows changed, no rule uses
  them, and the second run gave the same lines up to that point.
- **The split and the two off-size tests** (23 Dec): 20 readings, no training. The split and `off6` each
  have their own build of `lbr6`, which first matched the screen's build row for row on 2,000 deals.
- **Part B** (23 and 24 Dec): 6 trainings from 64M to 256M (27.7 hours) and 12 readings, seeds 1,316,268 and
  1,316,276 to 1,316,282. S, M, MW and R's readings were on disk from 05:15 UTC on 24 Dec and stayed unread until
  the last run ended, as registered.
- **The bigger tree's check** (24 Dec, 34 minutes): 11 tables, on that page's seeds (1,317,239 to 1,317,245, 1,316,663 to
  1,316,665 and 1,317,255), from a separate copy of `main` at dfdad717.
- No reading was cut short, repeated or replaced, and there is no deviation from PREREG.md.

Details with times: `NOTES.md`.

## 10. Files

`PREREG.md`; `RUNG.md`, `SPLIT.md`, `OFFSIZE.md` and `OFFSIZE2.md` (the addenda), with `rung.py`,
`rung_analyze.py`, `split.py`, `offsize.py` and `offsize2.py`; `specs/`, `train.py`, `readings.py`, `analyze.py`
(the registered analysis); `after.py`, `after_a.py`, `after_off.py`, `after_b.py` and `after_bigtree.py` (looks after the fact); `results/`.
The per-hand rows (`--raw`) stay in the container. Engine changes, each off unless named:
`Size::Iso` (`2.5x+1.5l` in a menu spec); `lbr6 --settings fc6` and `off6`, and the read rule
`multiway-raise-all-in`, all diagnostics in no gate and no agent.
