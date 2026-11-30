# Phase 2 benchmark: the reader before and after the seat and tag fixes

Run 1 Dec 2026. Classic backend, seed 1, 8 pictures per layout, the same pictures before and after.
"Before" is commit 5f5613f (the reader before this phase) in a separate worktree, with only the new
picture generator copied in; "after" is commit f7d4033 plus the viewer changes (no reader change
since). Raw runs: `phase2_before_seed1.md`, `phase2_after_seed1.md` (base, unseen, degraded; all 12
layouts) and `phase2_before_scaled_wild_seed1.md`, `phase2_after_scaled_wild_seed1.md` (scaled and
wild; layouts wireframe, green, avatars, stock, portrait, levels).

Right = value read and correct; wrong = incorrect plus false positives (a value shown that is
wrong); missed = on the picture but not read (unknown). Precision = right among values shown,
recall = right among values on the picture.

**Caveats.** One seed only: the fresh-seed repeat has not been run yet. The `wild` suite reproduces
the failures that were fixed, so it was tuned on and is not held out. Latency here is not a speed
measurement: other jobs shared the machine during these runs (see the latency profile section,
still to be run on an idle machine).

## Summary

| Suite | Pictures | Wrong before | Wrong after | Recall before | Recall after |
| --- | ---: | ---: | ---: | ---: | ---: |
| base | 96 | 5 | 5 | 98.8% | 98.8% |
| unseen | 96 | 28 | 28 | 94.5% | 94.4% |
| degraded | 192 | 106 | 106 | 96.2% | 96.2% |
| scaled (0.5x to 2x) | 192 | 62 | 62 | 92.9% | 92.9% |
| wild (tags, no backs, points bar, 11 seats) | 48 | 18 | 0 | 84.5% | 98.9% |

- **Wild:** every wrong value gone (18 to 0), recall 84.5% to 98.9%. The 11-seat tables went from
  nothing read (the whole picture failed) to every value read; tag tables from 8 wrong seat
  states, 5 fake seats and 5 wrong positions to none.
- **Base, degraded, scaled:** identical, value for value: the fixes changed nothing they did not
  aim at.
- **Unseen:** the same 28 wrong values; 4 seat states now unknown that were read right before.
  They came from "chips in front means in the hand", removed because a blind who folds leaves
  chips in front (that rule produced wrong values on the tag tables). Unknown, not wrong.

## Where the reader is weakest now (from these runs)

| Problem | Suite | Numbers |
| --- | --- | --- |
| Cards on small pictures | scaled | hero cards 65.6% read, board 65.3% (none wrong): mostly at 0.5x |
| Cards on unfamiliar and degraded tables | unseen, degraded | hero 78% and 86%; 13 + 21 wrong cards on degraded |
| Seat state on degraded pictures | degraded | 32 wrong (grey backs at low contrast) |
| Names | unseen, degraded, scaled | 17, 19 and 23 wrong |
| Acting seat on scaled pictures | scaled | 7 wrong, the only category where precision is under 99% outside degraded |
| Your turn | all | 77 to 84% read (never wrong) |

Next steps for these are in `VISION_ENGINE.md`, roadmap. The `auto` scale profile is aimed at the
first row and has not been measured yet.

## Per category

### Suite `base` (96 pictures)

| Category | Before: right / wrong / missed | After: right / wrong / missed | Precision before, after | Recall before, after |
| --- | ---: | ---: | ---: | ---: |
| seat | 592 / 0 / 0 | 592 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| player_name | 565 / 2 / 0 | 565 / 2 / 0 | 99.7%, 99.7% | 99.7%, 99.7% |
| stack | 580 / 0 / 2 | 580 / 0 / 2 | 100.0%, 100.0% | 99.7%, 99.7% |
| bet | 170 / 0 / 4 | 170 / 0 / 4 | 100.0%, 100.0% | 97.7%, 97.7% |
| seat_state | 496 / 0 / 0 | 496 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| hero_card | 188 / 0 / 4 | 188 / 0 / 4 | 100.0%, 100.0% | 97.9%, 97.9% |
| board_card | 228 / 0 / 11 | 228 / 0 / 11 | 100.0%, 100.0% | 95.4%, 95.4% |
| shown_card | 0 / 2 / 0 | 0 / 2 / 0 | 0.0%, 0.0% | n/a, n/a |
| pot | 72 / 0 / 0 | 72 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| blinds | 56 / 0 / 0 | 56 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| dealer_button | 96 / 0 / 0 | 96 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| acting_seat | 79 / 0 / 1 | 79 / 0 / 1 | 100.0%, 100.0% | 98.8%, 98.8% |
| hero_to_act | 80 / 0 / 16 | 80 / 0 / 16 | 100.0%, 100.0% | 83.3%, 83.3% |
| action_button | 47 / 0 / 1 | 47 / 0 / 1 | 100.0%, 100.0% | 97.9%, 97.9% |
| hand_id | 72 / 0 / 0 | 72 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| betting_round | 87 / 1 / 8 | 87 / 1 / 8 | 98.9%, 98.9% | 90.6%, 90.6% |
| position | 592 / 0 / 0 | 592 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| **all** | 4000 / 5 / 47 | 4000 / 5 / 47 | 99.9%, 99.9% | 98.8%, 98.8% |

Latency: not comparable (shared machine).

### Suite `unseen` (96 pictures)

| Category | Before: right / wrong / missed | After: right / wrong / missed | Precision before, after | Recall before, after |
| --- | ---: | ---: | ---: | ---: |
| seat | 592 / 0 / 0 | 592 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| player_name | 554 / 17 / 1 | 554 / 17 / 1 | 97.0%, 97.0% | 96.9%, 96.9% |
| stack | 581 / 0 / 1 | 581 / 0 / 1 | 100.0%, 100.0% | 99.8%, 99.8% |
| bet | 152 / 3 / 3 | 152 / 3 / 3 | 98.1%, 98.1% | 96.8%, 96.8% |
| seat_state | 480 / 2 / 14 | 476 / 2 / 18 | 99.6%, 99.6% | 96.8%, 96.0% |
| hero_card | 150 / 1 / 41 | 150 / 1 / 41 | 99.3%, 99.3% | 78.1%, 78.1% |
| board_card | 227 / 5 / 34 | 227 / 5 / 34 | 97.8%, 97.8% | 85.3%, 85.3% |
| pot | 75 / 0 / 0 | 75 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| blinds | 56 / 0 / 0 | 56 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| dealer_button | 90 / 0 / 6 | 90 / 0 / 6 | 100.0%, 100.0% | 93.8%, 93.8% |
| acting_seat | 64 / 0 / 18 | 64 / 0 / 18 | 100.0%, 100.0% | 78.0%, 78.0% |
| hero_to_act | 74 / 0 / 22 | 74 / 0 / 22 | 100.0%, 100.0% | 77.1%, 77.1% |
| action_button | 62 / 0 / 0 | 62 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| hand_id | 72 / 0 / 0 | 72 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| betting_round | 76 / 0 / 20 | 76 / 0 / 20 | 100.0%, 100.0% | 79.2%, 79.2% |
| position | 556 / 0 / 36 | 556 / 0 / 36 | 100.0%, 100.0% | 93.9%, 93.9% |
| **all** | 3861 / 28 / 196 | 3857 / 28 / 200 | 99.3%, 99.3% | 94.5%, 94.4% |

Latency: not comparable (shared machine).

### Suite `degraded` (192 pictures)

| Category | Before: right / wrong / missed | After: right / wrong / missed | Precision before, after | Recall before, after |
| --- | ---: | ---: | ---: | ---: |
| seat | 1150 / 1 / 2 | 1150 / 1 / 2 | 99.9%, 99.9% | 99.8%, 99.8% |
| player_name | 1131 / 19 / 0 | 1131 / 19 / 0 | 98.4%, 98.4% | 98.4%, 98.4% |
| stack | 1127 / 0 / 0 | 1127 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| bet | 281 / 3 / 25 | 281 / 3 / 25 | 98.9%, 98.9% | 90.9%, 90.9% |
| seat_state | 918 / 32 / 9 | 918 / 32 / 9 | 96.6%, 96.6% | 95.7%, 95.7% |
| hero_card | 330 / 13 / 41 | 330 / 13 / 41 | 96.2%, 96.2% | 85.9%, 85.9% |
| board_card | 461 / 21 / 54 | 461 / 21 / 54 | 95.6%, 95.6% | 86.0%, 86.0% |
| shown_card | 0 / 5 / 0 | 0 / 5 / 0 | 0.0%, 0.0% | n/a, n/a |
| pot | 153 / 0 / 1 | 153 / 0 / 1 | 100.0%, 100.0% | 99.4%, 99.4% |
| blinds | 128 / 0 / 0 | 128 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| dealer_button | 192 / 0 / 0 | 192 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| acting_seat | 142 / 0 / 20 | 142 / 0 / 20 | 100.0%, 100.0% | 87.6%, 87.6% |
| hero_to_act | 161 / 0 / 31 | 161 / 0 / 31 | 100.0%, 100.0% | 83.9%, 83.9% |
| action_button | 100 / 0 / 0 | 100 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| hand_id | 124 / 4 / 0 | 124 / 4 / 0 | 96.9%, 96.9% | 96.9%, 96.9% |
| betting_round | 164 / 3 / 25 | 164 / 3 / 25 | 98.2%, 98.2% | 85.4%, 85.4% |
| position | 1145 / 5 / 0 | 1145 / 5 / 0 | 99.6%, 99.6% | 99.6%, 99.6% |
| **all** | 7707 / 106 / 208 | 7707 / 106 / 208 | 98.6%, 98.6% | 96.2%, 96.2% |

Latency: not comparable (shared machine).

### Suite `scaled` (192 pictures)

| Category | Before: right / wrong / missed | After: right / wrong / missed | Precision before, after | Recall before, after |
| --- | ---: | ---: | ---: | ---: |
| seat | 1144 / 1 / 8 | 1144 / 1 / 8 | 99.9%, 99.9% | 99.3%, 99.3% |
| player_name | 1120 / 23 / 1 | 1120 / 23 / 1 | 98.0%, 98.0% | 97.9%, 97.9% |
| stack | 1100 / 0 / 6 | 1100 / 0 / 6 | 100.0%, 100.0% | 99.5%, 99.5% |
| bet | 344 / 6 / 19 | 344 / 6 / 19 | 98.3%, 98.3% | 93.7%, 93.7% |
| seat_state | 937 / 16 / 0 | 937 / 16 / 0 | 98.3%, 98.3% | 98.3%, 98.3% |
| hero_card | 252 / 0 / 132 | 252 / 0 / 132 | 100.0%, 100.0% | 65.6%, 65.6% |
| board_card | 347 / 0 / 184 | 347 / 0 / 184 | 100.0%, 100.0% | 65.3%, 65.3% |
| shown_card | 0 / 1 / 0 | 0 / 1 / 0 | 0.0%, 0.0% | n/a, n/a |
| pot | 148 / 1 / 1 | 148 / 1 / 1 | 99.3%, 99.3% | 99.3%, 99.3% |
| blinds | 96 / 0 / 0 | 96 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| dealer_button | 187 / 0 / 5 | 187 / 0 / 5 | 100.0%, 100.0% | 97.4%, 97.4% |
| acting_seat | 136 / 7 / 25 | 136 / 7 / 25 | 95.1%, 95.1% | 82.4%, 82.4% |
| hero_to_act | 156 / 0 / 36 | 156 / 0 / 36 | 100.0%, 100.0% | 81.2%, 81.2% |
| action_button | 122 / 0 / 2 | 122 / 0 / 2 | 100.0%, 100.0% | 98.4%, 98.4% |
| hand_id | 96 / 0 / 0 | 96 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| betting_round | 126 / 1 / 65 | 126 / 1 / 65 | 99.2%, 99.2% | 65.6%, 65.6% |
| position | 1112 / 6 / 26 | 1112 / 6 / 26 | 99.5%, 99.5% | 97.2%, 97.2% |
| **all** | 7423 / 62 / 510 | 7423 / 62 / 510 | 99.2%, 99.2% | 92.9%, 92.9% |

Latency: not comparable (shared machine).

### Suite `wild` (48 pictures)

| Category | Before: right / wrong / missed | After: right / wrong / missed | Precision before, after | Recall before, after |
| --- | ---: | ---: | ---: | ---: |
| seat | 240 / 5 / 88 | 328 / 0 / 0 | 98.0%, 100.0% | 73.2%, 100.0% |
| player_name | 240 / 0 / 0 | 328 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| stack | 234 / 0 / 0 | 321 / 0 / 0 | 100.0%, 100.0% | 100.0%, 100.0% |
| bet | 72 / 0 / 5 | 94 / 0 / 0 | 100.0%, 100.0% | 93.5%, 100.0% |
| seat_state | 137 / 8 / 55 | 264 / 0 / 16 | 94.5%, 100.0% | 68.5%, 94.3% |
| hero_card | 80 / 0 / 16 | 96 / 0 / 0 | 100.0%, 100.0% | 83.3%, 100.0% |
| board_card | 118 / 0 / 16 | 134 / 0 / 0 | 100.0%, 100.0% | 88.1%, 100.0% |
| pot | 33 / 0 / 8 | 41 / 0 / 0 | 100.0%, 100.0% | 80.5%, 100.0% |
| blinds | 16 / 0 / 8 | 24 / 0 / 0 | 100.0%, 100.0% | 66.7%, 100.0% |
| dealer_button | 39 / 0 / 9 | 48 / 0 / 0 | 100.0%, 100.0% | 81.2%, 100.0% |
| acting_seat | 23 / 0 / 20 | 40 / 0 / 3 | 100.0%, 100.0% | 53.5%, 93.0% |
| hero_to_act | 29 / 0 / 19 | 43 / 0 / 5 | 100.0%, 100.0% | 60.4%, 89.6% |
| action_button | 19 / 0 / 6 | 25 / 0 / 0 | 100.0%, 100.0% | 76.0%, 100.0% |
| hand_id | 8 / 0 / 8 | 16 / 0 / 0 | 100.0%, 100.0% | 50.0%, 100.0% |
| betting_round | 40 / 0 / 8 | 48 / 0 / 0 | 100.0%, 100.0% | 83.3%, 100.0% |
| position | 229 / 5 / 6 | 328 / 0 / 0 | 97.9%, 100.0% | 95.4%, 100.0% |
| **all** | 1557 / 18 / 272 | 2178 / 0 / 24 | 98.9%, 100.0% | 84.5%, 98.9% |

Latency: not comparable (shared machine).

## Latency profile (idle machine, 1 Dec 2026)

12 pictures from base (wireframe, avatars, stock, eight, portrait, levels), nothing else running,
after one warm-up read, under `cProfile`: **1,023 ms a picture**: OCR 694 ms (68%), layout 288 ms,
cards 39 ms, checks under 1 ms.

| Where | Time | What can be done |
| --- | --- | --- |
| RapidOCR recognition model | most of OCR | batch 6 is the fastest; 16 and 32 are slower (419 and 908 ms against 332 ms for the first read) and change the text read: kept at 6 |
| RapidOCR detection, run twice on some pictures | about 25 runs for 12 pictures | the second full read (small text) only where the first found too little: to measure |
| Second reads of single amounts (`read_line`, 150 calls) | about 70 ms a picture | batch them into one recognition call: to measure |
| Round-picture finder (`_find_pictures`) | 133 ms a picture | **done**: the outline check vectorised, 58 ms, identical results on 2,700 circles |
| Card backs, acting seat | 73 and 46 ms | numpy work over the whole picture; crop to the seats: to measure |

Found on the way: OpenCV's circle finder is not deterministic (threads): the same picture gave
two different sets of round pictures in 8 runs, before and after this change. Small benchmark
differences between runs of the same code can come from it.
