# Does the price of a trembling hand grow with more training? ($0, 25 December 2026)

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
