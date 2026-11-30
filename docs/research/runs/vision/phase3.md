# Reader phase 3: results as they come

Plan: `docs/research/VISION_PLAN.md`, "Reader phase 3". Classic backend; tables drawn by our demo
table; same pictures before and after unless said.

## 3a. Auto scale on the `scaled` suite (seed 1, 1 Dec 2026)

Profile `demo-tables-autoscale` (read; when the median text height is outside 18 to 32 px,
resize toward 24 px and read again) against no profile, on the same 192 pictures (0.5x, 0.75x,
1.5x, 2x; layouts wireframe, green, avatars, stock, portrait, levels). Run:
`phase3_autoscale_scaled_seed1.md`.

| Category | No profile: right / wrong / missed | Auto scale: right / wrong / missed |
| --- | ---: | ---: |
| seat | 1144 / 1 / 8 | 1136 / 0 / 16 |
| player_name | 1120 / 23 / 1 | 1122 / 13 / 1 |
| stack | 1100 / 0 / 6 | 1093 / 0 / 6 |
| bet | 344 / 6 / 19 | 337 / 8 / 27 |
| seat_state | 937 / 16 / 0 | 933 / 12 / 0 |
| hero_card | 252 / 0 / 132 | 327 / 7 / 50 |
| board_card | 347 / 0 / 184 | 459 / 3 / 69 |
| pot | 148 / 1 / 1 | 149 / 0 / 0 |
| acting_seat | 136 / 7 / 25 | 142 / 4 / 21 |
| betting_round | 126 / 1 / 65 | 139 / 2 / 51 |
| position | 1112 / 6 / 26 | 1089 / 13 / 34 |
| **all** | 7423 / 62 / 510 | 7586 / 63 / 315 |

By size: 0.5x 1605 / 24 / 348 becomes 1807 / 21 / 143 (the gain); 0.75x 1898 / 19 / 86 becomes
1879 / 26 / 73 (worse); 1.5x and 2x about the same.

**Not turned on.** Recall rises from 92.9% to 95.4% and wrong values stay level overall (62 to
63), but cards go from 0 wrong to 10 wrong, and the rule is that wrong values must not rise. The
wrong cards are the same mistakes as on blurred pictures (club read as spade, 3 as 8, 6 as 8):
a half-size picture enlarged is a blurred picture. So the card fix for blur (3c) comes first;
auto scale is measured again after it. The second read also costs a second OCR pass on every
resized picture (latency in this run is not comparable: other jobs were running).

## 3c. Wrong cards on degraded pictures: an unsure club or spade is a guess (1 Dec 2026)

Of the 34 wrong cards on `degraded` (seed 1), about half were clubs and spades swapped: blur makes
a club look like a spade, heavy JPEG a spade like a club. The rest are rank swaps (3 and 8, 5 and
6, 10 and 2).

**How the rule was chosen.** Every card shown on degraded, base and unseen (seed 1: 1,648 cards,
53 wrong) was recorded with its confidences and measures of the card crop (sharpness, contrast,
block artefacts). Sharpness and contrast did not separate wrong cards from right ones; suit
confidence on black suits did. Rules were compared on seed 1 and checked on seed 5:

| Rule | Seed 1: wrong removed / right lost | Seed 5: wrong removed / right lost |
| --- | ---: | ---: |
| any card under 0.80 | 20 of 53 / 48 of 1,595 | 12 of 46 / 58 of 1,627 |
| any card under 0.90 | 29 / 125 | 21 / 166 |
| **club or spade with suit confidence under 0.80** | **10 / 10** | **9 / 19** |
| club or spade with suit confidence under 0.85 | 13 / 17 | 11 / 32 |

Kept: `BLACK_SUIT_MIN = 0.80` in `app/vision/card_recognizer.py` (cards the user taught, read
exactly, are not affected). Regression test: `app/tests/test_card_black_suit.py`.

**Benchmark, before and after, same code otherwise** (runs `phase3c_*`; seed 1 before is
`phase2_after_seed1`). Cards: right / wrong / missed.

| Suite | Seed | Hero cards | Board cards | All values: right / wrong / missed |
| --- | --- | --- | --- | --- |
| degraded | 1 | 330/13/41 → 328/8/48 | 461/21/54 → 461/18/57 | 7707/106/208 → 7702/98/221 |
| degraded | 2 | 338/11/35 → 337/10/37 | 450/21/44 → 443/18/54 | 7736/83/194 → 7724/79/210 |
| unseen | 1 | 150/1/41 → 146/1/45 | 227/5/34 → 225/5/36 | 3857/28/200 → 3851/28/206 |
| unseen | 2 | 163/2/27 → 161/2/29 | 197/2/39 → 191/2/45 | 3724/54/285 → 3713/54/296 |
| base | 1 | 188/0/4 → 186/0/6 | 228/0/11 → 228/0/11 | 4000/5/47 → 3998/5/49 |
| base | 2 | 188/0/4 → 187/0/5 | 263/0/5 → 263/0/5 | 4036/4/35 → 4035/4/36 |

Card benchmark on held-out fonts (`tools/eval_cards.py 1000 SEED`): seed 42, shown 3,062 → 3,052,
wrong among shown 34 → 28; seed 7, shown 2,971 → 2,960, wrong 35 → 29.

**Verdict.** Kept: fewer wrong cards on both seeds of both benchmarks, at about one right card
turned unknown for each wrong one removed (never a wrong value added). The target (under half the
wrong cards) is not met: 26 and 28 wrong remain on degraded. What is left needs a better reading of
the glyph itself (a club and spade shape cue, the centre pip given more weight under blur), not a
stricter threshold.
