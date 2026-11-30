# Poker interface layouts the reader must handle

Written 30 Nov 2026. Companion to `PLATFORMS.md` (which platforms, what is allowed) and
`VISION_TRAINING.md` (the axes of variation the generator covers).

## Status: layout facts below are unverified

No reference pictures of these clients are in the repository (outside screenshots stay out, rule
4a), and web search found no layout specifications. So the sections list **features to check on
real pictures** and which generator options they need, not facts. A feature moves from "to check"
to "seen" when a permitted picture shows it, with the picture's source in the private image set.

## Features every family may differ on (the checklist for a new picture)

Each is also a generator option or a degradation to add (`app/tests/demo_table.py`, `vision/bench/corpus.py`).

| Feature | Variations to expect | Reader element it affects |
| --- | --- | --- |
| Seat count | 2, 3, 5, 6, 8, 9, 10 seats; phone layouts with fewer shown | seats, positions |
| Hero seat | bottom centre, bottom left, rotated to the dealer | is_hero, position order |
| Seat plate | name plate, avatar disc, name over stack or beside it | names, stacks |
| Stack unit | money, chips, big blinds (BB), K/M, all-in text instead of a stack | stacks |
| Bet display | chip pile with amount, amount in a bubble, amount only | bets |
| Pot | "Pot", "Total pot", chip pile, side pots, pot drawn twice | pot |
| Cards | four-colour decks, jumbo index, card backs with pattern, fanned or overlapping hole cards, Omaha 4 to 6 hole cards, short deck | cards |
| Board | five slots always drawn, or cards appear when dealt, run-it-twice boards | board, round |
| Dealer button | disc with D, coin, text tag, tag on the plate | dealer |
| Action buttons | row, column, bar, pre-action boxes, bet-size shortcuts, slider, text in other languages | buttons |
| Turn indicator | timer ring, glow, countdown bar, highlighted plate | acting seat |
| Status text | FOLD, CHECK, CALL, RAISE, ALL-IN, SIT OUT, SB, BB, away | seat state, last action |
| Overlays | chat, emoji, tournament bar, rewards, banners, HUD overlays, notifications | false positives |
| Game types | cash, tournament (blinds + ante, level), sit and go, jackpot formats, zoom/fast-fold | blinds, ante |
| Capture | full screen, window, phone screenshot (portrait), HiDPI, multi-table tiles | scale, crop |

## Per family: what to look at first (to check, in order of the roadmap)

| Family | Things to check on a real picture |
| --- | --- |
| GGPoker / Natural8 | Bet and stack units (chips vs BB toggle), All-in highlights, card back design, Omaha and short deck layouts, rabbit-hunt overlays |
| PokerStars | Many table themes, stacks in BB toggle, a note/avatar badge next to names, multi-table tiles |
| WPT Global | Tournament-heavy overlays, bounty badges |
| ACR Poker | Anonymous names, a four-colour deck by default, bomb-pot and jackpot overlays |
| 888poker | Snap (fast-fold) table, smaller seat plates, pot size in a banner |
| partypoker | Fast-forward tables, stake labels, avatar discs |
| CoinPoker | Currency in crypto units (long decimals, tiny amounts) |
| Ignition / Bovada | Anonymous players ("Player 1"), same client look, Zone fast-fold |
| BetOnline | Stack in dollars with cents, overlaid chat |
| Unibet | Pot and stack formats of the network software in use |
| Winamax | French text on buttons and labels, a distinctive table style |
| PokerBros / ClubGG / PPPoker | Club overlays and level badges, phone-first layouts, different seat counts per room, Omaha variants |
| BetMGM / WSOP Online | US regulated tables; confirm the software they run first (probably shares a family) |

## How a layout is considered covered

1. A permitted picture shows the feature (source recorded in the private image set).
2. The generator draws the same feature with exact truth.
3. The benchmark and `wild` suite show the reader's score on it, before and after any fix
   (`VISION_TRAINING.md`, the training loop).
4. The viewer (`python -m pokerscribe_vision view picture.png --truth truth.json`) shows the
   remaining mistakes picture by picture.
