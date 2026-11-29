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
