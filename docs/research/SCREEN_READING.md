# How the reader reads a poker table

The order PokerScribe works through on every capture. Each step uses what the steps before it
found. Built and tested on 247 Free Poker (play money). Written 26 Nov 2026 from Kevin's notes and
wireframe.

## The steps

**1. Seats** (once per table, again if the window moves)
- Each seat has a name, a stack, a bet spot in front of it (toward the middle) and a card spot.
- Your seat is the one with face-up cards, usually bottom middle.
- Skip empty seats (dashed outline, "Empty seat", "Sit here") and sitting-out seats (no cards dealt).
- Status: done. Seats come from name and stack text; "sitting out" and "empty seat" text is recognised.

**2. Stakes**
- Blinds come only from a labelled line: "Blinds 1/2", "NL 2/4", a Stakes box.
- Numbers in names, level badges (Lv), dates, hand numbers and table numbers are never blinds.
- Confirm with the small and big blind chips posted at the start of the hand.
- Status: done. Labelled text only; posted chips on the first read of a hand. With no stakes
  printed, the chips in front of the small and big blind before the flop give them, found by the
  button or, without it, as the smallest bet with twice it at the next seat. The big blind's own
  chips are then never taken for a raise (Kevin on 247, 26 Nov: "the guy put down big blind and
  u saw it as he reraised me").
- Blinds that go up (a tournament's next level) count at once on your first move before the
  flop, when nobody after you can have raised yet, or when the table's own line says the same.
  Blinds carried over from earlier hands never overrule a blinds line the chips posted fit
  (Kevin, 27 Nov: "the game still gets confused thinking blinds are reraises").

**3. New hand or same hand** (every read)
- Signs of a new hand: a new hand number, new hole cards, an empty board, the button moved.
- Then clear last hand's bets, actions and folds.
- When in doubt it's a new hand: forgetting a card only means reading (or asking) again, but
  last hand's cards carried into this one means advice on the wrong cards.
- Status: done. The hand number ("# 357,618,379", "Hand #...") is read and never taken for an
  amount; a new number is a new hand. The board going from 3+ cards to none while you have
  cards is a new hand. One empty read followed by cards that nothing ties to the old hand (no
  board card or hole card the same, not even as a guess) is a new hand.

**4. Button and positions** (every hand)
- The D disc sits beside one seat.
- Clockwise from it: button, small blind, big blind, then the rest, skipping empty seats.
- Heads-up, the button is the small blind and acts first before the flop.
- Status: done (disc detection).

**5. Cards**
- Your two cards, then the board. The board count sets the street: 0 preflop, 3 flop, 4 turn,
  5 river. Within a hand it only grows.
- Who's still in: seats showing card backs. No cards means folded.
- Status: done. 247's deck by template, unclear cards by the Claude card reader, card backs by colour
  (plain grey backs by shape beside a player's picture), face-up cards at showdown.

**6. Money**
- The bet in front of a seat is that player's total for this betting round, not the size of the
  last raise. Blinds count as bets before the flop.
- The stack under a name is chips behind, not counting the bet in front. 0 or "All-in" means all in.
- The amount by the chip pile in the middle is the pot from earlier rounds. "Total pot" is that
  plus every bet still in front of the players. When the next card comes, the bets slide into the pot.
- Status: done. The tracker works out whether the pot on screen includes the bets by checking that
  the chips add up.

**7. Whose turn**
- The running timer bar or highlight marks the player acting. One seat at a time.
- Yours: the Fold, Call, Raise (or Check, Bet) buttons appear. Boxes like "Check/Fold" or
  "Call any" mean it isn't your turn yet.
- Signals, most reliable first: your buttons; the timer bar under a plate; the glow ring around
  it; the rule (the next seat clockwise that still has cards and isn't all in).
- Buttons sit side by side in one row. Action tags on two seat plates can share a line ("Call"
  lower left, "Fold" lower right) but far apart: they are not buttons. A single button counts
  only in the bottom right corner.
- Status: done for the first three. Each seat's plate is found from its text outwards; a thin
  bright bar under it or a bright ring on both sides marks the seat acting. On tables with
  round pictures, a thin coloured arc round the picture. Only a seat that
  clearly stands out counts; two lit seats means unknown. Another seat acting and no buttons:
  not your turn (WAIT). Buttons and the timer on your seat strengthen each other. Not done: the
  rule-based prediction as a check.

**8. What you face**
- To call = the biggest bet in front of anyone minus your own bet. The Call button shows the same number.
- Check offered means nothing to call: never fold.
- "Raise to" is your total after the raise, not the amount added. The slider and Amount box are
  your pending choice, never a bet on the table.
- Status: done.

**9. What changed since the last read**
- Who put chips in and how much (new bet minus old bet, or the drop in their stack), who folded,
  whether a card came. That is the story of the hand ("UTG raised to 6, the button called"), and the
  decision needs it.
- Status: done. The tracker infers it from changes between reads.

**10. Does it add up** (before any advice)
- Total pot = Pot + all bets in front.
- Call amount = biggest bet minus your bet.
- Two different hole cards, none of them on the board, no card shown twice.
- The board didn't lose cards within the hand.
- Chips are conserved within a hand: stacks + bets + pot stay the same total.
- If anything fails, read again instead of advising. Never all-in on a stack it couldn't read.
- Status: partly. Chips conserved and no all-in on an unread stack are done. The Total pot and
  Call amount checks don't yet stop advice.

**11. Decide.**

## Example layout (Kevin's wireframe)

| Element | Where | What it means | Trap |
| --- | --- | --- | --- |
| Filled green bar | Under the acting player's name | That seat is acting; the fill shrinks with the clock | Only one at a time |
| Outline bar | Under every other seat | Not acting | |
| Chip and amount | In front of each seat | That player's bet this round | Not the size of the last raise |
| Pot | Chip pile, middle | Chips from earlier rounds | |
| Total pot | Wide pill, top middle | Pot plus the bets in front | Must equal Pot + bets |
| Stakes | Centre | Blinds, and ante if any | The only place blinds come from |
| D | Beside one seat | Dealer button | Moves every hand |
| Two card slots on the photo | Each seat | Hole cards; card backs for opponents | No cards = folded |
| Name and Stack | Under the photo | Chips behind | Doesn't include the bet in front |
| Lv | Beside the photo | Level badge | Never chips |
| Dashed outlines | Empty seat, its bar and bet slot | No player | Skip |
| Fold, Call X, Raise to Y | Action panel | Your turn; X = what you owe; Y = your total after raising | Check offered = never fold |
| Min, 2.5x, 3x, 4x, Max | Above the slider | Size presets; Max = all-in | |
| Slider and Amount | Action panel | Your pending choice | Never a bet on the table |
| Menu, icons | Bottom left | Nothing | Ignore |

Not in the wireframe but on every real table: the board, the hand number, a last-action tag per
seat (Check, Call, Raise, Fold, All-in), side pots and the showdown reveal.

## Signals by element (from the annotated table guide, 26 Nov)

| Element | Tells you | Watch out for | Status |
| --- | --- | --- | --- |
| Header | Table, game, stakes | Stakes without "Blinds" are not used: blinds come from the chips | done |
| Seat plate | Who's seated, stack behind | Stack excludes the bet in front; an unreadable stack still keeps the seat | done |
| Card backs | Still in the hand | Grey felt; backs close to the felt's colour | done |
| Dimmed plate, no cards | Folded or sitting out | | done |
| Glow ring, timer bar | Whose turn | A second bar can be the time bank | done |
| Status plate | All in, Sitting out, last action tags | "All in" or a tag can replace the name | done |
| Dealer button | Anchors every position | A missing seat shifts every position after it | done |
| Bet in front | This round only | A bet on the same line as the pot label is still a bet | done |
| Total pot / pot | Middle plus bets, or middle only | Calibrated by the tracker | done |
| Board | Street | Empty dashed slots | done |
| Hero seat | Your cards, bottom middle | Face-up cards elsewhere are a showdown | done |
| Action buttons | Your turn, call and raise amounts | Tags on plates, sizing buttons | done |
| Hand number | New hand | Never an amount | done |

Frame-to-frame events (fold, check, call, bet, raise, all in, street over, showdown, pot
awarded) come from the tracker's stack changes (step 9). Still to do from the guide: the
predicted next actor as a check, and the Total pot and Call amount checks blocking advice
(step 10).

## Round pictures and numbers that are not chips (26 Nov)

Many tables (apps, phone tables) show a round picture for each player and numbers that are
neither stacks nor bets. From three screenshots Kevin sent: a free-play app, a stock table design
and a phone table. The rule behind all of them: a number is a bet only when it sits on its own
between a seat and the middle.

| Thing | Where | Rule |
| --- | --- | --- |
| Player picture | Round, a few text heights across | Found as a circle whose whole outline is an edge (two circle finders propose, the outline decides). Dim pictures of folded players count |
| Level | A badge on the picture's rim, a box on the name's line, or a bare number beside the name | Text on a picture or in a badge on its rim is never a name, stack or bet. A number on the same line as a name or a stack, next to it, is never a bet, unless it has a currency sign or a chip just before it (at most a sign's width away: in some fonts the OCR loses the "$"): with eight players a bet can lie beside the next seat's name |
| Countdown | Big digits on the acting player's picture | On the picture: never a bet. The ring round the picture is the turn |
| Turn ring | A thin coloured arc round the acting picture; its length is the time left | Measured outside the picture; solid shapes beside it (card backs, chips) don't count. A short arc still counts. Of two outlines round one picture that match about equally, the smaller is the picture: a ring hugging it, with a name and a plate touching it, can look like a bigger circle |
| Card backs | Beside the picture on either side, coloured, plain grey, or dark inside a thin white edge | Must be card-shaped and solid: hair, shoulders, level boxes, the table's rim and the dealer button are not backs. Looked for on both sides of the picture, as far out as a card or two (with eight players they reach past the name's width). Plain grey backs are looked for only when no coloured ones are on the table |
| Face-up cards at showdown | Beside a player | That player is still in. Beside a seat off to the side, they are not yours. A player's two cards go to one seat together, by the middle of the pair: the card further out can be nearer the next seat's name |
| Your hand's strength | "High Card" beside your picture | Never your name |
| Your name | Can be missed (drawn across the table's edge) | A stack just under your cards is then your seat |
| Experience counter, bonus, notification count | Corners | "300512 / 512000", "+100%", a lone "3" are no player and no amount |
| Currency after the number | "12,400$", "20 €" | An amount |
| A point with three digits after it | "2.035$" | 2,035: money never has three decimals (OCR reads a small comma as a point) |
| Chip icon before a bet or stack | Read as "0 210", "C210", "+$ 19700" or "O$ 19700" (a coin before the currency sign) | The icon is dropped. A bare "+30" (a time bank) stays no amount |
| A plate's rounded end, wide signs | "[1,136$", "(1,185$", "：1300", "$ 3, 940" (tables drawn in another font) | A bracket on one side only is dropped, full-width signs read as plain ones, a gap after a thousands comma closed. Where re-reads must show the "$", a colon in its place counts as the sign |
| A stack on the table's rim | The top seat's stack drawn on the felt's edge (eight players) | Under a name or a picture: never the pot |
| Dealer button touching text | "$ 200D", "D19" (with a level badge) | The character the disc covers is dropped, from the nearer end |
| Buttons | Stacked in a column at the right edge, or across the bottom of a phone | Both are your buttons. "All in" by your picture is your status, not a button |

## Why a person reads it that way (26 Nov)

Kevin asked why a person ties a number to a seat, a disc to the button, a bet to the big blind.
What a person goes by, so the reader can go by the same things:

| Question | What a person goes by |
| --- | --- |
| This number is that player's bet | It sits on its own on the felt, between that seat and the middle, nearer that seat than any other. Usually a chip picture beside it. It appeared when that player acted, their stack dropped by the same amount, and it slides into the pot when the round ends |
| This number is not a bet | It touches a name plate or picture (level, badge, countdown), sits on the pot line in the middle ("Pot", "Total pot"), is a clock or a time bank, or is in a corner or menu |
| This is the big blind | Before the flop, the second seat clockwise from the button (heads-up, the seat after the button). Its chips are there before anyone has acted, the size of the second number in "Blinds 1/2" (1 BB on tables that count in big blinds). The small blind is the seat right after the button, with half that |
| This is a raise | Before the flop, a bet bigger than the big blind. The big blind's own chips are never a raise, nor a call of them |
| This is the button | A round disc on the felt beside one seat, nearer that seat than any other, marked D. It moves one seat clockwise every hand |
| Other forms of the button | A white puck with a black D, a gold or yellow coin with a D, "DEALER" written on it, a small D on the rim of a player's picture, a "BTN" or "D" tag on the name plate. A number on a picture's rim is a level badge, not the button |
| Positions | Clockwise from the button: button, small blind, big blind, then the rest, skipping empty seats |
| Where the middle is | The middle of the board's five places. The flop and the turn fill them from the left, so the cards dealt so far sit left of the middle; before the flop, the middle of the felt |

Done in the reader: bets by the nearest seat toward the middle with the tracker checking the
stack drop; badges, plates, pot lines and clocks never bets; the stakes from the chips the small
and big blind posted (`posted_blinds`), and the big blind's own chips never a raise. Not done: a
"BTN" or "Dealer" text tag on a plate as the button.

## Self-test (Phase 0)

`tools/selftest.py` plays hands on our own table (`app/tests/demo_table.py`, no real client)
and runs every picture through exactly what watch mode does: reader, tracker, hand memory,
advice. It compares each read with the truth and each instruction with the one given from the
true table. Six layouts: the annotated wireframe (grey felt, Total pot with bets, timer bars),
green (Pot without bets, glow only, four-colour deck, no "$"), compact (bets never printed,
smaller window), nine seats with three empty, sizing buttons and pre-action boxes, tags (last
action replaces the name, scaled down and saved as JPEG), and wide, held out from the fixes to
check they generalise (big window, other seat spots, orange timer, no glow). Five more with round
pictures and decoy numbers (the section above): avatars (green app, level badges, "1,000$"
stacks, an experience counter), stock (blue room, "Seat" on free places, bare bets, buttons in
a column, "Bonus +100%"), portrait (phone, names above pictures, a countdown, grey card backs,
buttons across the bottom), levels (a level box on each plate) and lvtext, held out (a bare gold
level number beside every name, toward the middle). And eight, an eight-seat table;
`--players` puts any number of players on a layout with enough seats. See the run log in
`docs/research/runs/selftest.md`.

    python tools/selftest.py --hands 20 --seed 3 --drop 0.1 --out "<folder for examples>"
    python tools/selftest.py --players 8 --layouts eight,ninemax,avatars,stock,portrait --hands 20 --seed 30 --drop 0.15

## What is where, relative to what: the table model and its rules (29 Nov)

Kevin, 29 Nov: "build a STRONG framework around what things exist relative to what", and Claude
on the reading, gathering "the key details ONLY. into numbers, and nothing else, except for
names". Three parts:

- **One model of the table** (`app/recognition/table_model.py`). Every reader fills in the same
  `TableRead`: each seat's name, stack, bet, status (in, folded, all in, sitting out, empty),
  dealer, yours, its turn, the last move shown and cards shown; the board, your cards, the pot
  (and whether it holds the bets), the blinds, the buttons and whose turn it is. Every value has
  a confidence, and every thing the point in the picture where it was read (nameplate, bet,
  board, your cards, dealer button, each button). `from_local()` makes one from the local
  reader's result, `to_state()` turns one into the GameState the advice reads (your seat first,
  then clockwise round the middle; positions from the dealer button over the seats dealt in).
- **The rules** (`app/recognition/relations.py`), 25 of them, each naming what breaks it and
  which values could be the cause. Counts: one dealer button, one seat that's yours, at most one
  seat to act, 0, 3, 4 or 5 cards in the middle, none or two of yours, each card once. Money:
  the call button asks for the biggest bet less yours, a check button means nobody bet more than
  you, a raise goes above the bet, nothing above what you have, big blind one to three small
  blinds, before the flop the big blind has its chips in, after it the pot holds two big blinds,
  nothing negative, a seat with nothing left is all in. Places: a bet lies between its seat and
  the middle and by its own seat, the cards in the middle lie inside the ring of seats, the
  dealer button by the dealer's seat, your cards at your seat, no two seats with one name.
- **Claude reading the table** (`app/ai/table_reader.py`, Settings, Recognition, "Claude reads
  the table too", off by default). The picture of the table box goes to Claude, which answers
  in a fixed form (structured outputs) holding only what playing the hand needs (Kevin, 29 Nov:
  "only things that are very necessary to gameplay"): the blinds, the pot and whether it holds
  the bets, the board, your cards, each seat's name, stack, bet, status, dealer, yours and its
  turn with the point of its plate, the buttons with their amounts, whose turn it is and the
  hand number. Nothing else: no last moves, no cards shown, no colours or descriptions, no
  advice. Where the bets, the board and the dealer button lie comes from the local read. It's asked on your turn only (or when the local read can't tell whose turn it is),
  once per settled picture. Made to be quick: low effort, a short answer, the picture no bigger
  than Claude reads at full detail, fast mode as an option (Opus, twice the price).
  `with_claude.py` puts the two reads together with `settle()`: where both read a value the same
  it's near certain; what one missed the other fills in; where they disagree and a rule fails,
  the other reader's value is tried and kept if the rule then holds; a disagreement nothing
  settles goes to the reader that is sure (an exact card shape) or else becomes UNKNOWN, never a
  guess. For cards even the local reader's unconfirmed guess counts: the same card twice is near
  certain, two different cards mean you are asked (CONFIRM YOUR CARDS, Claude's card as the
  suggestion). What still breaks a rule becomes UNKNOWN. (Until 29 Nov Claude also said whether
  the table played for play chips or real money, and a real-money table got no instruction. Rule
  4 now turns on the platform's authorization, not the currency, so that check was removed.)

Checked with stand-ins for Claude on our demo pictures (`tools/claude_standin.py`: one answers
exactly what is drawn, one makes a reader's mistakes on a share of the values) through
`tools/selftest.py --claude true|noisy:0.05`, and against the real API with
`tools/claude_reader_bench.py` (per model and setting: right, wrong, missed and made-up values,
seconds per read, cost; then what is left after the checks). Runs: `runs/selftest.md`.

## Telling players apart (29 Nov)

Kevin, 29 Nov: "focus on player identification and tracking which will be important to build
player profiles". `app/poker/players.py` gives every opponent a key that stays the same from
read to read: "name:<name>" once the name is read, else their seat until it is. Each read is
matched to the players known, all seats at once, one player per seat: the same name wherever
they sit; at the same seat, a name read a little wrong (0 and O, 1, l and I, 5 and S, rn and m,
vv and w, one letter off in five or more, cut short with "..."), but never other numbers
("Bot12" is not "Bot13"); no name read (a move on the plate, or unreadable): whoever sat there;
another name in that seat: a new player. A seat player whose name is then read takes it and
keeps what was learned. The name shown is the spelling read most often. `Profiles`
(`app/poker/profiles.py`) keeps the counts per key and, with Settings, "Remember players" on,
saves the named players after every hand (players.json in the app's data folder, about 200
bytes each, at most 5,000, the least recently seen dropped first; a name read only once isn't
saved; an unreadable file is kept aside, never written over). Tests: `app/tests/test_players.py`.
`tools/selftest.py` checks it against the truth on every read ("players told apart": one player
given two profiles, two players given one) and `--churn N` makes an opponent leave every N hands
and a newcomer, or someone who left, sit down in that seat.

## Reader benchmark (29 Nov)

`tools/reader_bench.py` measures the reader alone, offline, with the strategy engine not
loaded: accuracy for card ranks, suits, your cards, board cards, cards shown at other seats,
face-down cards (a back read as a card, even as a guess, is never allowed), cards held or not,
stacks, bets, button amounts, positions, the pot, your turn and seats found, each as right,
wrong, missed and made up, with "wrong, sure" (what the app would use as a fact) counted apart,
then by what was varied, then the failures with their pictures. Three modes: our 12 layouts
(`known`); tables nobody drew by hand (`unseen`: random geometry, colours, fonts, decks drawn
in rank fonts the templates were never built from, amount formats, plates or pictures, then
lighting, contrast, gamma, blur, noise, clutter, JPEG); and your cards with one thing changed
at a time (`holecards`). Runs and the four hole-card causes it found: `runs/reader_bench.md`.

## Next

The two missing checks (step 10: "Total pot = Pot + bets" and the Call amount don't block
advice yet) and the predicted next actor (not used as a check yet), then confirm everything on 247
from saved reads ("Save last reads"). The reports still waiting for saved reads are listed in
`CLAUDE.md`, "Reader work". Unconfirmed: whether the Q9 offsuit all-in hand was at 1/2 blinds.
