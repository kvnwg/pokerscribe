# Vision fixtures: Canadian dollars with cents (29 Nov 2026)

An offline OCR and card regression test on two static synthetic tables
(`vision/tests/fixtures/`, made by `vision/bench/make_fixtures.py`; test
`vision/tests/test_vision_fixtures.py`). Vision only: no strategy engine, no poker client, no
screen capture.

Kevin asked for this test on a screenshot from a real-money table. That screenshot wasn't used
(29 Nov, under the earlier wording of rule 4). Since 30 Nov 2026 rule 4a would allow a screenshot
of a completed hand from the player who made it, with their consent and within the platform's
terms; these fixtures stay synthetic so they can live in the repository. The fixtures reproduce what that kind of table shows,
drawn by our own demo table with invented names and no branding: round player pictures with
card backs, "C$9.70" amounts with cents, "Total Pot" over the board and the pot by the chips, a
three-card board, the dealer disc, your seat without cards; and the same look before the flop
with your cards, blinds of C$0.05 and C$0.10 and a raise to C$0.30.

Reader at commit 2c5a61c, cold (no learned deck), RapidOCR 1.2.3, Python 3.13:

| Fixture | Cards right | Cards unknown | Numbers right | Wrong values | Time |
| --- | ---: | ---: | ---: | ---: | ---: |
| cad_decimal_flop | 1 of 3 | 2 (J♦, J♣) | 7 of 7 (6 stacks, pot) | 0 | 1.4 s |
| cad_decimal_preflop | 2 of 2 | 0 | 10 of 10 (6 stacks, 3 bets, pot) | 0 | 0.8 s |

Names 12 of 12, seats 12 of 12, dealer disc 2 of 2, folded or in hand 10 of 10.

Findings:

- **Cents survive.** Every amount kept its decimals (7.31, 0.05, 0.81); none read as 731 or 7.
- **The "C" of "C$" is dropped.** The raw text is "$9.80": the amount parser takes the C for a
  chip icon (`app/recognition/amounts.py`). The value is right; the currency is lost. Harmless
  for the reader, which never converts currencies; worth a `currency` attribute if that matters.
- **Jacks on this board stay unknown.** J♦ came back as a guess at 0.30 confidence, J♣ as a
  guess of 4♣ at 0.29: under the 0.70 threshold, so unknown, not wrong. The same weakness as the
  baseline (cards off the demo looks, `VISION_ENGINE.md`, weakness 1).
- **Pot before the flop:** with no "Total Pot" line drawn (nothing collected), the reader added
  the bets in front (0.45 = 0.05 + 0.10 + 0.30) and marked it as a total; scored correct.
- **"Your turn: no"** isn't known on the flop fixture (nobody acting): not a recognition error,
  and outside this test's scope.

The test fails on any wrong card or amount, on any amount missed, and if fewer cards are read
than here (1 and 2). Reports with the annotated pictures: `python -m pokerscribe_vision diagnose
vision/tests/fixtures/<name>/table.png --truth vision/tests/fixtures/<name>/truth.json --out DIR`
(run from `vision/` with the repository root on PYTHONPATH).
