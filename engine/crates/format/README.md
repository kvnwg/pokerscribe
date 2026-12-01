# format: the table's format (Phase 10)

The table setting `format` of `docs/research/runs/phase10/README.md` (section 4.1): cash with
its rake, or a tournament with its payouts, blind structure and field. Built in F0; nothing
plays tournaments yet (that is F4 and later).

## Rake

`format::Rake` is the rake as a setting, in big blinds: `percent` of the pot (in hundredths of
a percent), at most `cap_bb` big blinds a hand (or no cap), with or without no flop no drop.
`Rake::at(big_blind)` turns it into chips at a table's blinds, an `nlhe::Rake`, whose module
states the rule: `min(floor(called pot x rate), cap)` in whole chips, the winner pays (each
winner its share of a split), with side pots the rake comes from each pot in proportion to its
size. The cap is rounded down to a whole chip.

| Text | Setting |
| --- | --- |
| `none` | No rake: today's game, the default (`Rake::NONE`). |
| `5,3,nfnd` | K1, the structure Phase 10 registered: 5%, at most 3 big blinds, no flop no drop (`Rake::K1`). |
| `5,none` | 5% without a cap, every hand raked. |

`Rake::parse` reads that text and `Display` writes it back. Any setting that takes nothing (a
rate of 0, a cap of 0) is `nlhe::Rake::NONE` in chips, so every result is then the same as
without a rake, to the bit.

## Format

`Format` is `Cash { rake }` or `Tournament(Tournament)`; the default is cash without rake.
`Format::rake()` is the hands' rake (none in a tournament: its fee is not in the pots).

A `Tournament` has `Payouts` (each paid place's share of a pool in buy-ins, `50/30/20` as
text), a `Structure` (blind and ante levels of a number of hands each, the last level staying
once reached) and a `Field` (players left in the event, and the chips of those not at this
table). `validate` checks each: shares from 0 to 1 that never rise and add up to 1, levels whose
big blinds never fall, and so on.

Every type reads and writes JSON with serde (`{"format":"cash","rake":{...}}` or
`{"format":"tournament",...}`), and unknown fields are refused. `Format::describe` names it in
words: `cash`, `cash, rake 5,3,nfnd`, or `tournament, 3 places paid, 6 players left`.

## Who uses it

- `arena`: `MatchConfig::rake` (`--rake` on the command line) and the report's rake paid.
- `search`: `--rake` for the leaf tables, matches and LBR; the leaf job's `rake`.
- `blueprint` and `abstract_game` take the rake in chips (`nlhe::Rake`).

## Tests

`cargo test --release -p format`: K1 in chips at any blinds (a cap that is not a whole number
of chips rounded down, any rake that takes nothing `nlhe::Rake::NONE`, rates whose hundredths of
a percent are inexact in binary still whole); a rake reads and writes as text, and bad text, a
rate that is not a number and an endless cap are refused; formats survive JSON, with their
names in words, and unknown fields are refused; payouts and levels (prizes past the paid
places are 0, bad shares refused, the level of any hand, the last level staying, the hands left
in a level, levels whose big blinds fall refused).

## Layout

| File | What |
| --- | --- |
| `src/lib.rs` | `Rake`, `Format`, `Tournament`, `Payouts`, `Structure`, `Level`, `Field`, and the tests. |
