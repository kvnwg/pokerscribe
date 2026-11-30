# Training the vision engine for any table

How to make the reader work on tables it has never seen, and how to know it does. Written
29 Nov 2026 at Kevin's request ("trained right on all different types of boards, fonts").
Companion to `VISION_ENGINE.md` (the package, the audit, the baseline).

## What "certain" can mean

No reader is right on every table it will ever meet, and this one doesn't claim to be. What
can be promised, and measured:

1. **No wrong value shown.** A value either comes out right or comes out unknown. The
   confidence threshold is set so that wrong values among those shown stay under a target
   (below), measured on pictures the reader was never tuned on. Unknown means "read again" or
   "ask"; wrong means bad advice. That trade is fixed: a change that reads more but shows more
   wrong values is rejected.
2. **Recall per element** on held-out material, reported with every change: how much of each
   table is read.
3. **Coverage of the ways tables differ** (the list below), each axis in the generator, so a
   new table is a new combination of known variations, not something new.

Targets (held-out suites of `vision/bench/run.py`, `tools/eval_cards.py` on held-out fonts):

| Element | Wrong among shown | Recall target |
| --- | --- | --- |
| Cards | under 0.5% | 95% at 56 px and up |
| Stacks, bets, pot | 0 on the benchmark | 99% |
| Seats, dealer button | 0 | 99% |
| Seat acting, your turn | 0 | 95% |
| Folded or in hand | under 0.5% | 98% |

Baseline against those targets: `docs/research/runs/vision/baseline.md`. Cards are the
furthest off (1.1% wrong among shown on held-out fonts, about 60% shown).

## The rules for training material

- **Training and testing use permitted pictures** (rule 4a and 4b, revised 30 Nov 2026):
  tables we draw, Kevin's saved reads, and screenshots or recordings of any platform's tables,
  real-money ones included, when the player who made them has consented and the platform's terms
  allow recording your own play and analysing it afterwards (`PLATFORMS.md`). Real money on the
  picture is neither a reason to refuse it nor permission. This is offline work: nothing here
  gives live assistance, which stays under rule 4e.
- **Outside screenshots stay out of this repository**: they belong to the people who took them
  (their consent covers our use, not publication) and show other players' names. They live in a private image set (`docs/research/runs/vision/` records only
  the scores), each with its source and its truth file. The demo tables stay drawn from
  scratch, never copying one site's artwork.
- **Split by site, not by picture**: whole sites are held out. A reader tuned on one picture of
  a site and tested on another of the same site has learned that site, not tables.
- **Truth is checked by a person**: Claude may draft a picture's truth by reading it; Kevin
  checks it before it counts, at least every value the reader and the draft disagree on.
- **Held out is held out.** The held-out rank fonts (`HELD_OUT_RANK_FONTS` in
  `app/tests/synthetic.py`) and their whole design families (`HELD_OUT_FAMILIES` in
  `tools/build_templates.py`, including the same design under other names), the held-out
  layouts (`wide`, `lvtext`), the `unseen` suite and fresh seeds are never used to choose
  templates, thresholds or rules. They are what a change is judged on.
- **Before and after, same seed, then a fresh seed.** A change counts only if it holds on both.

## The ways tables differ (what the generator must cover)

| Axis | Variations | Covered now |
| --- | --- | --- |
| Table shape | Oval, rounded rectangle, phone portrait, stadium | oval, portrait |
| Players | 2 to 10 seats, empty seats, sitting out | 2 to 10 (`--players`), empty, sitting out |
| Seat style | Name plates, round pictures, name above or below, stack inside or under | all four |
| Card face | Two and four colours, serif, sans, mono, condensed, heavy, thin, italic rank fonts; index in a corner, jumbo index, big pips only | colours, 40+ rank fonts in `eval_cards`; not jumbo or pip-only |
| Card position | Upright, fanned, overlapping, small (36 px) to large (120 px) | all |
| Card backs | Colour, grey, patterned, logo, outlined | colour, grey, outlined |
| Felt | Solid colours, gradients, textures, logo in the middle | solid; not gradient, texture or logo |
| Amounts | Currency before or after, codes (C$, US$, €), cents, K and M, big blinds, spaces or commas or points as thousands separators (1,234.56; 1.234,56; 1 234,56) | before/after, cents, C$, spaces; not 1.234,56 or "BB" layouts |
| Pot | "Pot", "Total pot", stacked label, chips only, side pots | all but side pots |
| Turn | Timer bar, glow, ring, countdown, highlighted plate | all but highlighted plate |
| Dealer button | Disc with D, coin, "DEALER", tag on a plate | disc; not text tags |
| Buttons | Row, column, bar, pre-action boxes, sizing buttons | all |
| Clutter | Chat, emoji, badges, levels, notifications, banners over the felt | badges, levels, counters; not chat or emoji over cards |
| Picture quality | Scale 0.5 to 2, HiDPI, JPEG, blur, noise, low contrast, dark mode | scale, JPEG, blur, noise, low contrast |
| Occlusion | Animations, chips or a popup over part of the table | not yet |

Every "not yet" is a generator task: a new option on `Layout` (`app/tests/demo_table.py`) or a
degradation (`vision/bench/corpus.py`), with its truth, then a benchmark run before any fix.

## The training loop

For every component, the same loop:

1. **Measure** on the benchmark (`python vision/bench/run.py --out docs/research/runs/vision/NAME
   --examples 4`) and the card benchmark (`python tools/eval_cards.py 1000 42` and `... 1000 7`).
2. **Pick the worst wrong values first**, then the biggest misses. Open the diagnostic reports
   (`--examples`, or `python -m pokerscribe_vision diagnose`) to see why.
3. **Change one thing**: more templates (below), a parser rule, a shape cue, a threshold.
4. **Measure again**, same seeds and a fresh one. Keep it only if wrong values didn't rise
   beyond noise, recall rose, and it repeats.
5. **Pin it**: a regression test for the case that was fixed (a fixture in
   `vision/tests/fixtures/` from `vision/bench/make_fixtures.py`, or a test drawing the table),
   `tools/selftest.py` rerun, a line in `docs/research/runs/vision/`.

### Cards

- **Generic templates** (`tools/build_templates.py`): ranks rendered from many fonts at three
  sizes. To widen coverage, add fonts by style to `EXTRA_RANK_FONTS` and run
  `python tools/build_templates.py --extend` (keeps every shipped template). Check each font
  against `HELD_OUT_FAMILIES` (the script refuses held-out designs). Prefer styles not yet
  covered over more of the same.
- **A deck the app knows** (`tools/build_deck.py`): shapes cut from an authorized client's own
  screenshots (today 247 Free Poker), used only with Exact cards on.
- **Learned shapes**: the user confirms a card once per rank and suit; that deck is then read
  exactly. The cheapest way to certainty on one deck, and it stays on the user's machine.
- **Shape cues** (`card_recognizer.py`: holes for 6, 8, 9; bands for 2, 3, 5): only when a
  measurement over all fonts shows the cue separates the two ranks without new wrong reads. A J
  cue was tried on 29 Nov and rejected: it read 138 more jacks but made 66 other cards wrong.

### Text and amounts

- The OCR engines are not trained here (RapidOCR's models are fixed); what is trained is what
  is done with their text: `app/recognition/amounts.py` (formats, repairs) and the second read.
- Every new amount format gets parser tests (`app/tests/test_ocr.py`) with the strings the OCR
  really returns (its mistakes too: "C$" read as "$", "$" as ":"), then a layout drawing it.
- Missing: the European formats (1.234,56), currency codes as a unit (the "C" of C$ is dropped
  today, the value is right), "BB" tables.

### Layout, card backs, turn, button

- Rules, not templates: each new look is a `Layout` option with its truth; fixes are judged
  on the `unseen` suite. The two weakest today: card backs at low contrast and the acting seat
  off the demo colours (`VISION_ENGINE.md`, weaknesses 2 and 4).

## A new table, step by step (rule 4a or an authorized environment)

1. Kevin presses "Save last reads" on the table (247 Free Poker, or a site that authorizes it).
2. `python tools/replay_reads.py "<folder>"` and `python -m pokerscribe_vision diagnose
   <picture> --out <dir>`: what was read, what was missed.
3. Write the truth for the picture by hand (the format in `pokerscribe_vision/evaluation.py`)
   and score it with `--truth`.
4. Draw the same features on our own demo table (a `Layout` option), so the fix is tested on
   our pictures and the next similar table is covered too.
5. Fix, measure, pin (the loop above).

## Log

- **29 Nov 2026, rank fonts.** 18 fonts added to the rank templates (735 to 1,427), chosen for
  styles the first set lacked: Bookman and Latin Modern Roman (ball-terminal serifs, like the
  J that was read as 4), four monospace, a condensed sans, more weights. None shares a design
  with a held-out font.

  | Measure | Before | After |
  | --- | ---: | ---: |
  | Held-out fonts, `eval_cards.py 1000 42`: shown as known / wrong among shown | 2,982 / 33 | 3,062 / 34 |
  | Same, seed 7 | 2,893 / 34 | 2,971 / 35 |
  | Vision benchmark seed 1, cards right (all suites) / wrong or false | 1,559 / 46 | 1,584 / 47 |
  | Vision benchmark seed 2 (fresh), cards right / wrong or false | 1,581 / 35 | 1,599 / 36 |
  | Fixture `cad_decimal_flop` (serif jacks) | 1 of 3 | 3 of 3 |

  More cards read on both seeds of both benchmarks; wrong cards at the same rate (1.1% of those
  shown on held-out fonts). The one new wrong card on each vision seed is the same case: a
  blurred J♣ on the avatars layout read as J♠. The rank is now right, so the card is shown; the
  suit was always the weak part there (weakness 1, club and spade on blur), and that is the next
  fix. Everything else on the benchmark is unchanged. Runs: `docs/research/runs/vision/
  fonts_after_seed1.md`, `fonts_before_seed2.md`, `fonts_after_seed2.md` (seed 1 before is the
  baseline). The fixture test's card floor went from 1 to 3.
