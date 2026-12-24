# A first look: what the attackers win from the outside bot's file B

24 December 2026, $0. **Finished: both attackers are read, fcpa6 twice.**

**Both readings of fcpa6 say "doubtful" by the rule below.** It wins more from B than from our lab file: 2.5 ± 1.6 bb/100 with the lab file's play before the flop, 5.7 ± 1.7
with B's own. The second alone is a clear difference (3.3 errors). "Can't pass" began at 12, and neither is near it. **wide-T wins far less from B** than from our file or from R+.
So nothing here says that B can't pass the exam's limit on attackers, and nothing promises it.

| bb/100, both files on the same deals (seed 1,316,676) | From B | From our lab file | Difference |
| --- | --- | --- | --- |
| **fcpa6**, 100,000 deals | 37.75 ± 1.29 | 35.29 ± 1.22 | **+2.46 ± 1.61** (95%: -0.69 to +5.61) |
| **fcpa6 with B's own play before the flop**, 100,000 deals (seed 1,316,677) | 45.34 ± 1.32 | 39.66 ± 1.28 | **+5.67 ± 1.72** (95%: +2.31 to +9.04) |
| wide-T, 5,000 deals | 193.1 ± 9.9 | 330.9 ± 11.0 | **-137.8 ± 11.7** |

No illegal move.

## Beside the exam's figures

From the raw files of the first exam (seed 1,316,712, other deals):

| bb/100 | From R+ | From R4 |
| --- | --- | --- |
| fcpa6 | 43.35 ± 1.34 (100,000 deals) | 43.67 ± 2.70 (25,000) |
| wide-T | 313.1 ± 7.7 (11,000 deals) | 316.7 ± 7.7 (11,000) |

- **wide-T can be compared.** It has the exam's settings here and plays no file of its own. From R+ it wins 313, from our lab file 331, from B only 193: about
  **120 ± 13 less than from R+**, on other deals. The exam allows 20 *more*. So this condition should hold easily.
- **fcpa6 can't be compared with R+ through these levels, and the sum asked for can't be done.** Before the flop fcpa6 plays R+ in the exam and our lab file here. So 35 here
  against 43 there mixes two things: another victim and a weaker attacker. I had written that a lab file would be much easier to attack than R+. The figures don't show that.
- **What it means for the exam:** the limit is 10 more than from R+, error included. If B stood to R+ as it stands to our file, it would pass with +2.5. That "if"
  isn't shown, and an attacker with R+'s play before the flop may win more from both.
- **The second reading comes nearer.** There B is attacked with its own play before the flop, as R+ is in the exam. fcpa6 wins 45.3 ± 1.3 from B and 43.4 ± 1.3 from R+, on other
  deals: 2.0 ± 1.9 more. That sum was made after the figures were seen. In the exam B meets R+'s play before the flop, so it still isn't the exam's figure.
- **A better play before the flop wins more from both** (7.6 more from B, 4.4 more from our file, other deals). So the lab file's play before the flop made the first reading too mild.

## Where fcpa6 wins it (the first reading)

| Seat of fcpa6 | Button | Small blind | Big blind | First to act | Next | Before the button |
| --- | --- | --- | --- | --- | --- | --- |
| From B | 63.0 | 19.2 | 22.6 | 32.8 | 41.3 | 47.6 |
| From our file | 62.4 | 17.1 | 18.0 | 29.9 | 36.5 | 47.8 |

Each ± 2.4 to 4.3. The most B gives more is in the big blind and one seat after the first (4.6 and 4.8), within the errors. Pots of two on the flop bring 32.5 from B and 28.8 from ours, pots of
three 5.5 and 6.1. B sees more flops: 309,000 hands with two players, against 260,000. No single leak stands out.

wide-T wins less from B in every seat (125 to 274, from our file 285 to 383). Half of the distance is won before the flop: 79 against 158.

## The rule, written before the first deal

**What is played** (tuning seed 1,316,676, B through our own reader): fcpa6 for 100,000 deals and wide-T for 5,000, against B and against a file of ours, on the same
deals. **It isn't the exam's figure.** R+ isn't on this machine. Our file here is a lab file: 452.8 million rounds, 10 card groups, against 200 in R+. It is
the attacker's play before the flop too.

**How I read it, fixed before.** The figure is what fcpa6 wins from B minus what it wins from our file, the same deals, with 1.96 errors.

| Word | When |
| --- | --- |
| Fine | The upper end of the range is at most +5 bb/100 |
| Doubtful | Anything between |
| B can't pass | The figure itself is above +12 |

**A weak yardstick** (written before, and not borne out, see above): a file with 10 card groups should be much easier to attack than R+. So "fine" here says little, and only "can't pass" would be strong news. That is why
what fcpa6 wins from B by itself is shown too. wide-T is reported, not judged.

**Added at 13:20 UTC, after fcpa6 was read and before this ran:** fcpa6 once more, 100,000 deals on the next tuning seed 1,316,677, but it plays **B's own play before the flop**
instead of the lab file's. That is a better player, nearer to what R+ gives it in the exam. The same rule is reported beside the first reading. It doesn't replace it.

Raw results: `attackers/`. Played with `outside-lbr6` as in `READER.md`; the reader is B's own play, unchanged.
