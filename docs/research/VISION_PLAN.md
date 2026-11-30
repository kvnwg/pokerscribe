# Plan: a reader for any table

Written 29 Nov 2026 after Kevin's test on six outside screenshots: the classic reader (templates,
OCR, layout rules) read about half of each and showed wrong values (a points bar taken for a
seat, CALL and RAISE tags read as folded, a 10 read as a J, a watermark read as a name, and a
refusal of an 11-seat table). Read by eye, a vision-language model read nearly all of it.
Companion to `VISION_ENGINE.md` (the package) and `VISION_TRAINING.md` (targets and rules).

## Goal and how it is judged

Read any table without showing a wrong value. The targets stay those of `VISION_TRAINING.md`
(cards under 0.5% wrong among shown, amounts and seats 0 wrong on the benchmark, recall 95 to
99%), now measured on tables neither reader was built on. Wrong values come first: a change
that reads more but shows more wrong values is rejected. Every step: same seed before and
after, then a fresh seed.

Material (rule 4a and 4b, revised 30 Nov 2026): offline training and testing may use screenshots
and recordings of any platform's tables, real-money ones included, with the player's consent and
within the platform's terms (`PLATFORMS.md`); live use stays under rule 4e. Outside screenshots are kept in a private image
set, not this repository, split by site (whole sites held out), with truth checked by a person
(`VISION_TRAINING.md`, "The rules for training material"). What they show is also drawn on our
own demo table, so each failure becomes a permanent test with exact answers.

## Phase A: measure on unfamiliar tables (first)

1. **A `wild` suite** (`vision/bench/corpus.py`, held out: never tuned on). New `Layout`
   options in `app/tests/demo_table.py`, each from a failure seen:
   - action tags under or over the plate (CALL, RAISE, ALL-IN, SMALL BLIND, CHECK);
   - 11 and 12 seats (phone layouts);
   - text over the table: watermarks, a points or level bar, a chat box;
   - other languages for buttons and labels (French, German, Spanish, Portuguese);
   - photographic backgrounds: wood, gradients, textures, a logo on the felt;
   - chip piles with the amount beside them, side pots, a pot drawn twice;
   - card faces: big pips, jumbo index, rounded "flat" designs, face cards with pictures;
   - small pictures (400 px wide) and HiDPI (2x).
2. **A real-world set**: screenshots of as many clients as can be found (sites, apps, design
   mockups, stock images), Kevin's 247 saved reads, and PokerTH offline. Claude drafts each
   truth file by reading the picture; Kevin checks it. Split by site: about a third of the sites
   held out for judging only. Kept in a private repository, not this one.
3. **Baseline** of the classic reader on `wild` and the real set, the numbers this plan beats.

## Phase B: stop the classic reader's wrong values

One fix at a time, each with a regression test drawn on our table and a benchmark run:

1. **More than 10 seats**: read what fits, mark the rest unknown; never fail the whole picture.
2. **Tags are actions, not folds**: CALL, RAISE, ALL-IN, BLIND under a plate become the seat's
   last action; folded only from the cards (or their absence) and greyed plates.
3. **What counts as a seat**: a name and an amount together near the table's edge; bars, menus
   and counters in the corners are not seats. A seat whose name is mostly watermark letters is
   unknown.
4. **Cards**: shown only when rank and suit each pass, and a 10 against a J (and 6, 8, 9) has a
   second cue; otherwise unknown.
5. **Dealer button**: a disc with a D (or the word) close to one seat; anything else unknown.
6. **Amounts**: a stack must fit its box; "99,000,000" read as 99,000 fails the width check and
   is read again.

## Phase C: the model reader (needs the API key)

1. **Run the `vlm` backend** on base, unseen, degraded, `wild` and the real set, with Haiku 5.5,
   Sonnet 5.5 and Opus 5.5 (`vision/bench/run.py --backend vlm --backend-opt model=...`,
   `--max-pictures` to cap the cost). Accuracy, wrong values, latency, cost per picture.
2. **Tune the instructions and answer shape** on base and unseen only; judge on `wild` and the
   real set. Ask for seat positions as the plate's centre, amounts as drawn, unsure fields listed.
3. **A `hybrid` backend**, the one the app would use:
   - classic first (free, under a second);
   - the model only when the table looks new (few seats found, a check failed), when a value the
     advice needs is unknown, or on your turn;
   - a value is shown when both readers agree, or when only one read it and it passes every
     check; when they disagree it is unknown and both readings are logged.
4. **Cost**: target under $1 an hour of play with the chosen model; measured, not estimated.

## Phase D: learn each table once

The model's reads on an authorized table teach the free reader that table, so the model is
needed less with every hand:

1. **Card shapes**: cards the model and a check agree on go into the learned deck (the
   existing learned templates, `VISION_TRAINING.md`, "Learned shapes"), per table.
2. **A layout profile per table**: where the seats, pot, board and buttons are, saved after a
   few agreeing reads; the classic reader then reads those places directly.
3. Profiles stay on the user's machine; a new table starts again with the model.

## Phase E: into the app

1. A setting, **Model reader: off / when unsure / always**, off by default; needs a key;
   sending pictures to the API follows rule 4 like reading them, and a client's footage goes to
   the API only with the client's consent.
2. Saved reads carry both readings, so disagreements are the first thing looked at.
3. **Gate to turn it on by default**: the targets above met on `wild` and the real set, repeated
   on a fresh seed, `tools/selftest.py` unchanged.

## Order and what each needs

| Step | Needs | Rough size |
| --- | --- | --- |
| A1 `wild` suite | nothing | 2 to 3 days |
| B1 to B6 fixes | A1 | a day each |
| A2 real set | Kevin's saved reads; PokerTH install (done here: it installs) | 2 days |
| C1 model runs | an API key (runs on Kevin's Mac, about $5 to $20) | 1 day |
| C2, C3 hybrid | C1 | 3 to 4 days |
| D learned tables | C3 | 3 days |
| E app setting | C3, the gate | 2 days |

Start: A1 and B1, B2 (the two bugs Kevin's screenshots found), while the API runs wait for a key.

## Reader phase 3: the weak spots the phase 2 benchmark found (started 1 Dec 2026)

Phase 2 (`runs/vision/phase2.md`) fixed tags and 11 seats with no change elsewhere. Its numbers
say where wrong and missing values now come from; phase 3 takes them in that order, wrong values
first. Same rules: one change at a time, same seed before and after, then a fresh seed; a change
that shows more wrong values is rejected.

| Step | Problem (phase 2, seed 1) | Target |
| --- | --- | --- |
| 3a | Cards on small pictures: 65% of hero and board cards read on `scaled` (none wrong) | the `auto` scale profile measured; on by default only if no wrong value rises |
| 3b | One seed only for phase 2 | the repeat on seed 2 (before and after) |
| 3c | 34 wrong cards on `degraded` (blur, JPEG): the worst wrong values left | under half, recall not lower |
| 3d | 32 wrong seat states on `degraded` (grey backs at low contrast) | unknown instead of wrong |
| 3e | 17 to 23 wrong names on `unseen`, `degraded`, `scaled` | measured by kind (watermark letters, cut names), then fixed |
| 3f | Latency: OCR 68% (about 700 ms of 1,000 ms on an idle machine) | under 700 ms a picture with no accuracy change |
| 3g | Real pictures | as Kevin supplies permitted ones: labeled in the viewer, a profile calibrated, the accuracy report |

The model reader (phase C above) still waits for an API key; it would run on the same suites.
