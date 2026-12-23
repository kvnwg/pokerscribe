# S1b limp review, item 5: the targeted remedies screen (19 to 23 Dec 2026, $0)

A lab screen, not a gate. Nothing here promotes an agent or changes a gate, a rule, B0 or LBR6's
gates. Pre-registered in `PREREG.md`; the registered analysis was run once, on 23 Dec, when both
seeds were in (`results/analysis.txt`). Anything looked at afterwards is marked **after the fact**
(`after.py`, `results/after.txt`). A longer rung is running (`RUNG.md`), and section 7 says what it
could still change.

## 1. In plain words

**Like you're five.** Our team is clumsy in crowded pots. Limping makes more crowded pots, so a bully
who hunts them wins more from us. One bully trick works best: a raise the size of the pot, a move our
team was never taught. We could limp less (fewer crowded pots, same clumsiness) or teach the team the
move. This test taught it the move. The team got clearly better in crowded pots, though not perfect.

**The answers.**

- **Yes, limps can be kept and most of this hole closed.** Putting a pot-size raise on our own menu
  in pots of three or more (arm MW) cuts what the exploiter gains over the no-limp tree in those pots
  from +6.87 to +2.10 bb/100. It passes every registered rule, on both seeds.
- **It is a repair, not avoidance** (after the fact). MW reaches limped multiway pots as often as M
  (9.1% and 9.2% of the exploiter's hands) and loses about half as much in each: 0.42 against 0.77 bb.
- **It doesn't close all of it.** In limped pots of three or more, +3.85 ± 0.28 of M's +7.04 is left.
  The registered figure looks better (69% gone) because the new raise also helps in raised multiway
  pots, and it would help the no-limp tree there too.
- **The hole was never only about limps.** The same raise makes S, the tree Mark 3 uses, 2.55 ± 0.95
  bb/100 harder to exploit.
- **There is a second hole, and this raise doesn't touch it** (after the fact, one seed). When someone
  limps and gets raised by an unusual amount, the other exploiter (wide-T) wins about 56 bb/100
  against M from those hands, which S never plays. Isolation raises that grow with the limpers (MI) cut that
  to 22.
- **Not known yet:** whether the repair holds against raises of other sizes, and whether limps keep
  their strength with it. At this training length no limping tree beats S, so the lab can only rule
  out a big loss. Both are being measured now.

**Which remedy goes into the full-scale design?** The pot-size multiway raise. Put it on the M tree if
limping's strength is the goal; the L2 tree with it (L2W) is the cheap fallback. Don't pay for a
training yet: the wide-T repeat and a test of both fixes together finish first, at $0.

## 2. The options, ranked

bb/100. **X3** is what LBR6-fcpa6 wins against the arm minus what it wins against S, in hands with
three or more players at the flop; M's is +6.87 ± 0.58. **T − T(M)** is strength at the seven tuning
tables against M's. Tree size is in slots, times S's.

| # | Option | Arm | X3 | T − T(M) | Tree | Code | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | **B. Multiway pot-size raise**, limps everywhere | MW | **+2.10 ± 0.58** | −1.28 ± 1.39 | 3.94 (M 2.48) | menu text only | **Closes the hole by the rule.** Lead candidate |
| 2 | **B with L2's limps** | L2W | **+0.09 ± 0.55** | −0.72 ± 1.41 | 1.42 | menu text only | **Closes it, and adds to L2** (−3.69 ± 0.56). Cheapest; keeps only L2's limps |
| 3 | **A. Isolation raises that grow with limpers** | MI | +5.65 ± 0.55 | +1.53 ± 1.38 | 2.13 | `Size::Iso`, done | Fails this hole's rule (18% closed). Looks like the fix for the second hole. Makes M's tree smaller |
| 4 | **E. Understand limps, never limp** (router) | R | +3.67 ± 0.29 of +13.14 † | +1.78 ± 0.97 | S and M files | none | Passes as written, but it gives up our own limps, and the gate's exploiters never limp first, so they can't see its weak side |
| 5 | **F. Expand only limped multiway lines** | not run | | | under 3.94 | tree builder | Weaker case now: the raise helps raised multiway pots about as much, and F would drop that |
| 6 | **C. More buckets on limped multiway flops** | not run | | | up to the bucket factor | new lookup | No evidence for it: the excess is as large at 200 buckets and 4,096M as at 10 and 64M |
| 7 | **D. Better handling of excluded limps** | not run | | | 1.0 | new read rule | Only matters for trees that leave limps out. L2's one gap is rare (#303) |
| 8 | **G. Last-node play after a misread** | M_ln | +7.12 ± 0.58 | not run | 1.0 | exists | **Worse**: +0.74 ± 0.17 for the exploiter in total. Drop it |
| 9 | **G. Search in limped multiway pots** | not run | | | leaf tables | exists | Can't be measured: LBR6 needs over 12 minutes a deal against it |

† R's X3 is read with an exploiter that limps like M; M's figure there is +13.14 ± 0.65.

**Overhead at lab scale**, two trainings each: MW's file is 1.31 times M's (1,218 and 933 MB), its
peak memory 7.0 against 5.7 GB, and an iteration visits 1.02 times the nodes. L2W's file is 1.17 times
S's. Reading either costs what reading M or L2 costs. At full scale memory follows the slots, so MW
needs up to 1.6 times M's.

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
- ‡ R plays exactly as S against wide-T, so "no flag" there says nothing about R.

Seeds, X3 over S (s1, s2): M +6.09, +7.66; MW +2.89, +1.31; L2W +1.32, −1.14; L2 +4.31, +3.25; MI
+6.02, +5.28; SW −2.35, −2.99. M and L2 repeat the earlier lab trainings (+7.25 and +3.23).

## 4. What the raise repairs, and what it leaves

The mechanism lane (#303) showed what the exploiter's pot-size raise is **worth** against trees that
lack it: +3.99 ± 0.31 against M and +1.92 ± 0.21 against L2 in limped pots of three or more. That is
sensitivity to the attacker's raise. Whether adding the raise to our own menu **repairs** anything
needed a training, and this is it.

**It does repair it, for the most part.** In the same pots the loss falls by 3.19 ± 0.35 in M's tree
(MW) and by 1.29 ± 0.24 in L2's (L2W). Set beside #303's figures, from other trainings, that is
roughly four fifths and two thirds of what the raise was worth. The rest of the loss stays.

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

**The second hole** (after the fact, wide-T, seed 1): all pots limped and then raised.

| | Reach | Loss a hand (bb) | bb/100 over S |
| --- | ---: | ---: | ---: |
| M | 14.9% | 3.76 ± 0.30 | +56.1 ± 4.6 |
| MW | 15.3% | 3.84 ± 0.30 | +58.8 ± 4.6 |
| **MI** | 10.4% | **2.15 ± 0.32** | +22.3 ± 3.4 |
| L2 | 5.4% | 4.27 ± 0.54 | +22.9 ± 2.9 |
| L2W | 5.2% | 4.63 ± 0.52 | +24.3 ± 2.8 |

M reads every isolation raise as 2.5bb. In total wide-T still wins less against M than against S
(−13.0 ± 9.4), because it gives up more in raised pots, so the gate's total does not show this hole.
MW and MI fix different holes, and no arm has both yet.

## 5. What this screen can and cannot tell apart

Four causes were on the table for the limped multiway leak.

| Cause | What the screen says |
| --- | --- |
| (a) A size missing from our multiway menu | **Part of the cause, mixed with (b).** Adding one size removes 45% of the loss in limped pots of three or more |
| (b) Translation of off-menu raises | **Mixed with (a).** The raise on the menu ends both the missing training and the misreading (a pot raise read as all in). One piece is ruled out: checking and calling after the misread is not the leak, since M_ln, which plays on normally, changes these pots by −0.07 ± 0.07 |
| (c) Too few training visits | **Not the part that closed**: MW had the same iterations and meets these pots no more often, and still loses less. It could be in what's left. The training-length lane's preliminary figures (#297) have M's excess going from +7.54 to +6.32 with four times the training, no clear change |
| (d) Card buckets | **Not the part that closed**: every arm has the same 10 buckets. It could be in what's left. Nothing here varies it |

What is left in limped pots still comes from the exploiter's own bets and raises: without them (fc6)
its gain over S there is +0.19 ± 0.15 against M and +0.44 ± 0.15 against MW.

**The cheapest $0 follow-up.** To split (a) from (b): read MW's trained files with the old misreading
switched back on, so a pot raise reaches MW as all in. If MW then loses like M, reading the raise
correctly is the whole repair (b); if it still loses like MW, having trained against the raise is (a);
in between, the split is measured. With its control it is six LBR6 runs of 7.5 minutes: **under one
container hour**, no training. It is registered in `SPLIT.md` and runs after the first two readings of
section 7. For (c), the rung already running reads M and
MW at four times the training. For (d), S, L2 and L2W at 30 buckets, one training each, would take
about 5 to 6 container hours (an estimate from the 10-bucket times).

## 6. Strength

| Against S at the seven tables | Seed 1 | Seed 2 | Pooled |
| --- | ---: | ---: | ---: |
| M | −2.98 ± 1.87 | +1.50 ± 1.77 | −0.74 ± 1.29 |
| MW | −2.16 ± 1.85 | −1.87 ± 1.79 | −2.02 ± 1.29 |
| L2W | −1.86 ± 1.75 | −1.06 ± 1.79 | −1.46 ± 1.25 |
| L2 | −2.39 ± 1.76 | −0.47 ± 1.67 | −1.43 ± 1.21 |
| MI | −0.84 ± 1.75 | +2.42 ± 1.80 | +0.79 ± 1.25 |
| SW | −1.01 ± 1.73 | −2.37 ± 1.70 | −1.69 ± 1.21 |
| R | −1.04 ± 1.24 | +3.13 ± 1.16 | +1.04 ± 0.85 |

**64M is not enough for a case that rests on strength.** No arm differs from S. "Keeps M's strength"
passed because no loss is significant, and MW could still be about 4 bb/100 behind M. The raise's
three arms (MW, L2W, SW) all sit below S, none clearly: worth watching in the rung. Limps gain on S
only from about 256M (#297, preliminary: M +2.18 ± 0.27), hence the 256M rung.

Both seeds meet the same decks and deals. Counting that (after the fact) moves the SEs by at most
0.07 and changes no rule.

## 7. For the full-scale design

1. **Carry the pot-size multiway raise (B2).** It is the one tested change that makes multiway pots
   better played, and it does so in all three limp rules. It is a menu text, no new code.
2. **Tree: M with it (MW), or M with both fixes (MWI) if the lab test below holds.** MWI's tree is
   smaller than MW's (3.15 against 3.94 times S's). **Fallback: L2W**, at 1.42 times S's tree with the
   lowest exploiter excess of any limping arm.
3. **Consider the raise for the no-limp line too.** SW is harder to exploit than S at 1.36 times the
   tree. Its strength is unknown (−1.69 ± 1.21).
4. **Don't launch on this alone.** Three things are open, all being measured here at $0:
   - *Is MW only good against the size it was taught?* fcpa6 raises exactly one pot, as MW does.
     Against wide-T's other sizes, seed 1 shows no gain in flops of three or more (MW minus M −0.81 ±
     4.76), with an error too wide to say. The seed 2 reading has twice the deals.
   - *Do the two fixes work together?* MWI, two trainings, if seed 2 repeats MI's result.
   - *Does strength survive?* S, M, MW, L2W, SW (and MWI) to 256M, read on 60,030 hands a table.

Expected finish, estimated at 06:30 UTC on 23 Dec if the container stays up: the seed 2 reading the
same morning, MWI that evening, S, M and MW at 256M on the morning of 24 Dec, the rest that night.

## 8. Limits

- Lab scale: 10 buckets, 64M iterations, two trainings an arm. The sizes may not carry to 200 buckets
  and 4,096M; the lab's M excess did (+7.25 lab, +9.27 ± 3.38 full scale in total).
- LBR6 is a local best response with S's preflop, not the worst case. #301 and #303 found an exploiter
  playing the arm's own preflop wins about twice as much from M. MW was not read that way.
- MW was tested mostly against the size it was trained on (section 7).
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
- No reading was cut short, repeated or replaced, and there is no deviation from PREREG.md.

Details with times: `NOTES.md`.

## 10. Files

`PREREG.md`, `RUNG.md` and `SPLIT.md` (the addenda), `split.py`, `specs/`, `train.py`, `readings.py`, `analyze.py` (the
registered analysis), `after.py` (looks after the fact), `rung.py`, `rung_analyze.py`, `results/`.
The per-hand rows (`--raw`) stay in the container. Engine changes, each off unless named:
`Size::Iso` (`2.5x+1.5l` in a menu spec); `lbr6 --settings fc6` and the read rule
`multiway-raise-all-in`, both diagnostics in no gate and no agent.
