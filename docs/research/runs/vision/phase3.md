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
