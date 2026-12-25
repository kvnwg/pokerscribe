# Does the price of a trembling hand grow with more training? ($0, 25 December 2026)

**The answer (read at 16:22 UTC): no, it doesn't grow. But it doesn't go away either.** The hand itself was closed at 13:35 UTC, because the attackers win about 3 more from it (`../../tremble/`). So this changes no decision. It tells us how to read a small price in the lab: **here it was as big or bigger after little training as after 25 times more.**

| The file alone among two strangers, with the hand minus without, bb/100 | 0.25 million rounds | 1.25 million | 6.25 million |
| --- | --- | --- | --- |
| **0.005** | -0.36 ± 0.04 | -0.81 ± 0.02 | **-0.29 ± 0.02** |
| 0.02 | -3.43 ± 0.04 | -3.04 ± 0.03 | **-1.82 ± 0.03** |

| A stranger alone among two of it, with the hand minus without | 0.25 million rounds | 1.25 million | 6.25 million |
| --- | --- | --- | --- |
| **0.005** | +0.43 ± 0.09 | +0.77 ± 0.07 | **+0.24 ± 0.06** |
| 0.02 | +3.22 ± 0.10 | +2.60 ± 0.08 | **+1.50 ± 0.07** |

- **By the rule below, 0.005 is closed:** -0.29 minus 2.5 errors is above -0.4. The two trainings say -0.29 and -0.30.
- **From the shortest to the longest training** the price changes by +0.06 ± 0.04 for 0.005, and gets smaller by 1.61 ± 0.05 for 0.02.
- **In the middle it was highest for 0.005,** -0.81. Nobody expected that. So one length alone can say up to 0.5 too little.
- **The errors are the luck of the cards only.** The two trainings of one way lie up to 0.8 apart after 250,000 rounds, and under 0.02 after 6.25 million.
- **The attacker does win more** (read at 16:59 UTC): fcpa6 takes 2.36 ± 0.93 more from 0.005 after 6.25 million rounds (+1.1 and +3.6 in the two trainings). By the rule below that is a price, just over the line of 2.5 errors. The free check at six players had found the same: about 3 more. **So training for longer doesn't take that away, and the hand stays closed.**

**Why it's asked.** The free check trains each situation about 0.02 times (rounds divided by situations). The full-size run trains it about 0.5 times, 25 times more. A lack of practice fades with more training. A wrong game doesn't: more training brings the file closer to that game's answer. So a hand that is nearly free in the lab could cost more at full size (`../REVIEW.md`, finding 6).

**The lab.** Three players instead of six, the same menu with its limps (`six-mwi`), all 200 card groups, 128 hands a deal: 12.7 million situations. So one core gets as far in 20 minutes as the full-size run in two hours.

| | |
| --- | --- |
| Ways | No trembling, plain 0.005 (the pilot's choice), plain 0.02 (known to cost 1.3 at six players: it shows whether this lab can see a price at all) |
| Lengths, each a training of its own with its own discounts | 250,000, 1.25 million and 6.25 million rounds: 0.02, 0.1 and 0.5 times a situation |
| Trainings | Two a way and length, the same two seeds for all ways |
| Matches | Each file alone among two strangers, and one stranger alone among two of it, exactly over all hands, 400,000 deals, the same for all files. The stranger sorts cards by other tables and has trained 6.25 million rounds without trembling |

**The rule, written at 11:22 UTC, before anything was trained.** The price is the file with the hand minus the file without it, alone among two strangers, after the same rounds, on the same deals, the mean of the two trainings. For 0.005:

- **Closed:** after 6.25 million rounds the price, 2.5 errors included, is above -0.4. That is the free check's own limit.
- **Ask before the launch:** anything else. The manager gets the size.
- **It grows** if the price after 6.25 million rounds is worse than after 250,000 by more than 2.5 errors. That is said for both hands, whatever the size.

One stranger alone among two of the file is reported beside it: more than +0.4 for him, errors included, is asked about too.

**The attacker**, if there is time: fcpa6 against the longest files of 0 and 0.005, both trainings, 300,000 deals. A price if it wins more by 2.5 errors, no price if the difference and 2.5 errors are under 2, not known otherwise.

**What it can't show:** six players, where there is more room to limp and more people err at once, and the luck of a training, of which there are only two.

Seeds 1,318,346 to 1,318,350 (`docs/research/seeds.json`, "tremble-grows").
