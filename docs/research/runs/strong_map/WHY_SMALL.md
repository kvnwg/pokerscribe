# Where on the river the agreed move loses at `small`

A look, 31 December 2026, $0, offline, asked for by the manager. **It decides nothing.** The river's hands of the test of `five` with `four-flopturn` gave -2.05 ± 0.29 bb/100 at five of `small`, and a gain at the outside bot's table (the manager's figures; I haven't seen their page). Which kinds of steps lose there, and would something simple have stopped them?

## Written before the first row was read (12:35 UTC)

- **`four-flopturn` isn't on this machine.** The first rows are therefore of a stand-in pair: `five` with `big-tree` (another tree, the same river card groups). `second` is asked beside them: it has river groups of its own. The rows keep the bot's own mix, so `four-flopturn` can be asked at the very same decisions (`--again`) once it is here. Until then nothing on this page is about `four-flopturn` itself.
- **Rows**: `strong_map`, commit bc54c58de of `claude/mixed-pots-1`, unchanged; `five` with its mend in seat 0 up to the river, there today's river thinking (`stop=0.004&iters=1000/1000&blind=0.2&known=0.01`); pots of two; every move paid by the real others with 4,000 draws or more; each file asked with 1,000 play-outs a move, as the adviser is.
- **Tables and seeds** (block 1,322,121 to 1,322,140): five of `small` 121 and 123, five of the outside bot 122 and 124, 140 the try (one row of it was seen), the rest held. **Odd halves look, even halves check:** a kind of step or a rule found in 121 and 122 is only believed if it stands in 123 and 124.
- **A step**: both files have the same favourite, each more than one error ahead of the bot's mix, no all-in. This is the adviser's rule.
- **Kinds**: fold, call, check; a bet or raise by our hand's strength (the share of all other two-card hands that it beats on this board, ties half): under 0.5 a bluff, 0.5 to 0.8 a middling bet, 0.8 and more a value bet. Beside it: the pot, the size of the bet, what the bot's mix would most likely have done.
- **Worth**: the step less the bot's mix, by the real others, in bb/100 over all hands, errors by hand.
- **Simple rules, named now:** no bluffs; no calls; no folds; no raises; no step in pots over 20 bb; no step that the bot makes less than once in 100; twice the lead (2 errors). **Vetoes:** `second` has the same favourite and is ahead by one error; `second` only isn't against it (its lead for the move is over nothing).
- With this many kinds some will look bad by luck. Two errors in the first half are a hint and no more.
