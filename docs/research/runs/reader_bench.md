# Reader benchmark runs

`tools/reader_bench.py` measures the screen reader and nothing else. Each picture is drawn by our
demo table (`app/tests/demo_table.py`) from a random moment of a hand, read by `TableRecognizer`
alone, and compared with what was drawn. The strategy engine is never loaded (a test checks
that no `app.poker`, `app.solver` or engine module is imported), nothing decides a move, and no
poker client is involved: our own tables, offline (rule 4).

    python tools/reader_bench.py known --per-layout 25 --seed 7 --out <folder>     # our 12 layouts
    python tools/reader_bench.py unseen --tables 300 --seed 9001 --out <folder>    # random layouts
    python tools/reader_bench.py holecards --deals 3 --seed 5 --out <folder>       # one change at a time

- **known**: random moments of a hand (street, stacks, bets, folds, all-ins, the button, whose
  turn, cards shown at a showdown) on the 12 layouts the self-test uses.
- **unseen**: every table from a fresh random layout: where the seats sit, the table's size,
  colours and felt, the text font and size, the deck (card size, a rank font the templates were
  never built from, drawn or font suits, two or four colours, face and back colours), currency
  and amount format, the pot's label, plates or round pictures, button styles, your cards
  (bigger, overlapping, fanned, dimmed after a fold), the window's scale; then the picture:
  brightness and contrast, gamma, uneven lighting, blur, noise, clutter in the margins,
  something over the lower right of one of your cards, JPEG last.
- **holecards**: the same deals redrawn with one thing changed (overlap, fanning, card size,
  window size, contrast, gamma, JPEG, blur, a corner index or a lower corner covered, dimmed
  after a fold, cards gone after a fold), cards shown at each seat in turn, and backs against
  folded seats, on the 12 layouts, so a failure points at the one thing that changed.

Each category is counted as right, wrong, missed and made up. Cards are scored on the reader's
best reading (its guess where it isn't sure); "wrong, sure" counts the wrong ones it was sure
of, which the app would use as facts. A back read as a card, even as a guess, is "made up".
"Missed (guess right)" is a value the reader saw but wasn't sure enough to use (most often a
bet of 0). Positions follow the app's own rule (from the button, clockwise over the seats); a
position counted wrong next to "a seat was not found" comes from that missing seat.

## Run 1, 29 Nov 2026: before any fix

### Known layouts (seed 7, 25 pictures per layout, 300 pictures)

| Category | Right | Wrong | Missed | Made up | Accuracy | Wrong, sure |
| --- | --- | --- | --- | --- | --- | --- |
| Card rank | 1,369 | 42 | 1 | 0 | 97.0% | 0 |
| Card suit | 1,396 | 15 | 1 | 0 | 98.9% | 10 |
| Face-down card | 960 | 0 | 0 | 0 | 100% | |
| Cards held (backs or folded) | 1,497 | 2 | 0 | 0 | 99.9% | |
| Stack | 1,794 | 1 | 4 | 0 | 99.7% | 1 |
| Bet | 1,162 | 11 | 476 (all guessed right) | 0 | 70.5% | 11 |
| Button amount | 111 | 0 | 1 | 0 | 99.1% | |
| Position | 1,760 | 3 | 36 | 0 | 97.8% | |
| Pot | 232 | 0 | 0 | 0 | 100% | |
| Your turn | 300 | 0 | 0 | 0 | 100% | |
| Seat found | 1,799 | 0 | 1 | 0 | 99.9% | |

Failures: the 10 suits wrong while sure are all clubs and spades on cards shown at other seats
(9 on the phone layout, 1 on avatars; causes 2 and 3 below). The 42 wrong ranks are guesses,
never sure: a 10 guessed as a 2 (wide, avatars), 5 as 4 and J as 3 on tags (drawn at 80% and
saved as JPEG). The 476 missed bets are bets of 0 the reader saw but wasn't sure of. Bets wrong
while sure: 8 on the phone layout, where our renderer let a four-digit bet run under the first
board card and the reader took the visible "$ 2" for a bet of 2 (a number cut off by a card is
not treated as unsure), and 3 on tags read as 0. Positions missed: the dealer button not found
on some showdown pictures (portrait, avatars, stock).

### Unseen layouts (seed 9001, 300 tables)

| Category | Right | Wrong | Missed | Made up | Accuracy | Wrong, sure |
| --- | --- | --- | --- | --- | --- | --- |
| Card rank | 1,111 | 114 | 238 | 0 | 75.9% | 20 |
| Card suit | 1,119 | 106 | 238 | 0 | 76.5% | 44 |
| Your cards (rank and suit) | 297 | 79 | 142 | 0 | 57.3% | 26 |
| Board cards | 665 | 108 | 62 | 0 | 79.6% | 33 |
| Shown cards | 56 | 20 | 34 | 0 | 50.9% | 4 |
| Face-down card | 876 | 0 | 0 | 0 | 100% | |
| Cards held | 1,146 | 63 | 93 | 0 | 88.0% | |
| Stack | 1,423 | 46 | 139 (48 guessed right) | 0 | 88.5% | 46 |
| Bet | 571 | 75 | 368 (333 guessed right) | 0 | 56.3% | 75 |
| Button amount | 156 | 0 | 3 | 0 | 98.1% | |
| Position | 1,117 | 113 | 378 | 0 | 69.5% | |
| Pot | 246 | 4 | 13 | 0 | 93.5% | |
| Your turn | 299 | 0 | 1 | 0 | 99.7% | |
| Seat found | 1,602 | 0 | 87 | 98 | 94.8% | |

The reader does not yet generalize to tables it has never seen: everything falls from the
known layouts' 97 to 100% except your turn, the buttons and face-down cards. By what was varied
(full breakdown printed by the tool):

- Your cards by face brightness in the final picture: under 175, 0% of 116; 175 to 205, 77%;
  205 and over, 73%. Dimmed after a fold: 5% of 94. In the hand: 69% of 424 (cause 4).
- Fanned 8 degrees and over: your cards 54%; overlapping 30% and over: 62% (causes 1, 2).
- Rank fonts never in the templates: your cards 45% (Crimson Text) to 71% (Inter ExtraBold),
  board cards 59% (FreeMono Bold) to 90% (DejaVu Sans Mono Bold).
- Suits drawn from FreeSerif: 69%, 19 wrong while sure; drawn shapes 77%; FreeSans 80%.
- Stacks by currency: $ 94%, none 96%, € 80% (22 wrong, sure), £ 79% (19 wrong, sure); amounts
  written "1,234€" (suffix) 72% with 27 wrong while sure.
- JPEG under quality 75: stacks 83%; blur: your cards 53%.

Failures, by kind (the dangerous ones: wrong while sure):

- Suits: 42 of the 44 sure-wrong suits are clubs and spades swapped (27 clubs read as spades,
  15 spades as clubs), 2 diamonds as spades (causes 2 and 3).
- Stacks: a € or £ read as a digit and kept, sure: "€2600" as 62600, "€360" as 6360, "99£" as
  992, "66£" as 664; decimal points lost: 1.35 as 135, 1757.25 as 175725. The re-read for a
  lost "$" (a "$998" read as "5998") covers "$" only.
- Bets: 61 of the 75 sure-wrong bets are a bet drawn in a style the reader hadn't met (a chip
  and the amount, or a bare number) read as 0, sure ("nothing in front of this seat").
- Seats: 98 seats made up in 44 pictures (clutter, round icons, empty-seat labels), 87 missed;
  positions follow (69.5%) since they are counted over the seats found and need the button.
- Board: in 5 pictures one board card was lost or cut in two (a four-colour 10 of diamonds
  split at its "1"), the rest of the board was then not taken as a board, and the table read
  had no board at all: the street read as before the flop.

### Your cards and shown cards, one change at a time (seed 5, 3 deals, 1,080 pictures)

Your cards (rank and suit both right) on the same deals, plain: 100% of 72. Then one change:

| Change | Your cards | Wrong, sure |
| --- | --- | --- |
| Overlap 25% / 45% / 60% | 85% / 82% / 67% | 3 / 4 / 6 |
| Fanned 5 / 10 / 15 degrees | 93% / 64% / 53% | 2 / 0 / 0 |
| Fanned 8 degrees and overlap 35% | 36% | 5 |
| Cards 0.75 / 1.6 / 2.2 times | 92% / 97% / 74% | 0 |
| Window drawn at 60% | 83% | 0 |
| Contrast 0.55 / 1.5, gamma 1.6 | 100% / 100% / 100% | 0 |
| JPEG quality 45 | 90% | 3 |
| Blur 1.2 px | 67% | 10 |
| Lower right corner covered | 71% | 9 |
| Corner index covered (card 1) | 50% | 0 |
| Dimmed after a fold, 35% / 60% | 0% / 0% | 0 |

The covered corner index is never read as a sure card (it can't be read; the reader says so).
Dark pictures (gamma 1.6) leave your cards readable but lose backs: cards held 83%. Cards shown
at a showdown, by seat: 92% to 100% at every place on the table (top centre and bottom left 92%
and 94%, 2 wrong while sure each), 96% with every seat showing at once; 14 wrong while sure in
all, 10 of them on the phone layout's small cards (cause 3). Face-down cards: none read as a
card in 2,883 (the run's own count said 21, all on the phone layout; scored again after the
scorer fix below, they are board cards the reader didn't group with the board, 0 backs).

Scorer fix (after this run's first pass): a board card, or one of yours, that the reader didn't
group lands among the "other" cards; the first scorer credited it to the nearest seat as a back
read as a card. Such a card is now counted as the board card (or yours) missed, with a test.
The unseen table above is from the corrected scorer.

## Hole cards: root causes (29 Nov 2026)

Kevin reported that the reader fails to detect player hole cards reliably. Four causes, each
reproduced on our demo table with one change, each with a regression test that fails on the
code as it is (the tests go in with the fixes, so the checks stay green):

1. **Fanned hole cards are thrown away as money text.** A fanned card the first read isn't sure
   of is read again straightened (`CardRecognizer._retry_tilted`). The straightened reading gets
   its box and anchor mapped back to the picture, but its glyphs keep the boxes of the small
   turned patch (a corner index at about x 39, y 32). `TableRecognizer.recognize` then drops
   any card whose corner index lies inside text with a currency sign, using those glyph boxes
   as picture coordinates: the point lands in the top left, where most tables print their
   stakes ("NL Hold'em · $1/$2"), and both your cards disappear. The card reader itself reads
   them right at every angle (Kc 0.90, 3s 1.00 at 10 to 15 degrees); the table read then has
   no hole cards and guesses your seat from the layout. On the wireframe layout: 8 degrees
   loses one card, 10 and 15 degrees lose both. The existing fanned-card test reads cards with
   the card reader alone, so it never met the money filter.
2. **A covered centre symbol outvotes the corner suit.** When the big centre pip matches any
   suit above 0.6, its score is averaged half and half with the small corner suit, and the
   spade or club shape check uses the bigger symbol, the pip
   (`CardRecognizer._score`, `_apply_structure`). The dealer button lying over a shown 8s, or
   the next card covering half of the first card's pip, bites into the pip, and the bitten pip
   wins over a clear corner spade: 8s read as 8c, sure.
3. **Small clubs and spades tie, and the tie comes out sure.** On the phone layout's small
   cards (51 px tall) club and spade match the templates equally (0.91 against 0.91 for the
   pip, 0.92 against 0.92 for the corner). Only the spade or club shape nudge separates them,
   and the confidence is computed from that nudge's gap: 82 to 100% for a coin toss. Qc, Ac,
   Jc, 9c read as spades, sure.
4. **Dimmed or darker card faces are not cards.** The card finder only takes faces with a
   brightness of at least 175 of 255 and little colour (`app/vision/cards.py`, `LIGHT_V`).
   Cards greyed out after a fold (35% darker: about 160) are never found, and in the unseen
   run low contrast with uneven lighting pushed live hole cards under the line too.

Never inferred: across every run, no face-down card was given a rank or a suit, not even as a
guess, and after a fold with your cards gone no hole cards were read
(`app/tests/test_hole_cards.py` holds this on all 12 layouts).

Proposed fixes (not made: root causes first, as Kevin asked, 29 Nov 2026). The 8 regression
tests, failing on purpose until then and never collected by CI, are in
`reader_bench/pending_hole_card_tests.py`; they move into `app/tests` with the fixes.

1. Map a straightened read's glyph boxes back to the picture, and have the money-text check
   use the reading's anchor (already in picture pixels).
2. When the corner suit and the centre pip disagree, the corner decides the guess and the card
   is never sure; the spade or club shape check looks at the corner symbol.
3. A suit's confidence comes from the template scores before the shape nudge: the nudge may pick
   the guess but can't make it sure. Small clubs and spades are then asked about once and
   learned, as Exact cards already does.
4. Find faces by how much lighter they are than what surrounds them, keeping 175 as the fast
   path. The riskiest of the four (grey plates, buttons and chat boxes could pass for faces):
   only with the benchmark's made-up counts and the self-test unchanged.

Seen in the same runs, outside hole cards, for later: a € or £ read as a digit in sure
stacks, bets read as a sure 0, seats made up from clutter, and a board with one card lost
not taken as a board at all.
