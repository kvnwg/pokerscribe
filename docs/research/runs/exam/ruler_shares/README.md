# The ruler is faster: two bots that think the same think once

**Status, 31 December 2026: built, rows the same to the byte. In the form in which the pieces' exam will ask it saves 19 to 25%, 22% in all.** The code is one commit, afde8493703a5caf30e6593afb28f023e5af9620, on top of 418d45a2b; it goes onto the exam's e7daa9460 without a conflict. $0, one container, practice seeds only. It changes no gate, no bot and no row. It adopts nothing.

**Like you're five.** The ruler asks two bots the same question and looks where their answers differ. Mostly they think the very same thought, and each worked it out for itself. Now the first one writes its thought down, and the second one reads it when its question is the same to the last digit.

## Where the time went

First guess: one bot is asked the same thing up to three times at a decision. That is so, but it costs nearly nothing, because each bot remembers its own solves and the council's answers.

What costs is that **the two bots each solved the same flops and turns.** `next` differs from B in its searcher by one word (`unless=lost`), and the ruler shared solves only between names that differ by `unless=odd`, `more-turn=`, `more-river=` or `adviser=`. The program was stopped at random moments, and this is what it was doing (`next` than B, one hand in 20 asked about):

| Table | Stops | Solving for the move that is played | Solving for the comparison and after it | The council | The rest |
| --- | ---: | ---: | ---: | ---: | ---: |
| five strong | 200 | 44% | 49% | 3% | 4% |
| two weak, three strong | 200 | 46% | 36% | 12% | 6% |
| five weak (learned) | 120 | 17% | 28% | 43% | 12% |

## What was built

A small memory of the last 128 solves (`Solved` in `engine/crates/search/src/over.rs`), one for each file and menu, which `forks` hands to every searcher on them. A solve is found again by **everything that went into it**: the hand so far and the board, every player's 1,326 weights, the bets in the tree, what was already played in the round, whose turn it is, and all settings. If one bit differs, it is solved anew. So no list is needed of which words make a difference where, and new words need nothing new. Each bot still puts its own brake (`known=`, `unless=`) on its own copy.

Never shared: a river that holds on to the file (`step=`, `anchor=`), the safeguard (`safe=`) and a solve against the clock. Only `forks` turns the memory on. The app, the arena and the matches play as before.

## What it saves

One thread, one evening each, one hand in 20 asked about. The first three: the engine of commit 418d45a2b without the change and then with it, nothing beside it. The others: both at the same time, with tests running beside them, so read the share and not the seconds. Seconds are the ruler's own, without the start (the files take about 35 s).

| Bots | Table | Hands | Before | After | Less |
| --- | --- | ---: | ---: | ---: | ---: |
| `next` than B | five strong | 150 | 84 s | 46 s | **45%** |
| | two weak, three strong | 150 | 139 s | 78 s | **44%** |
| | five weak (learned) | 150 | 460 s | 352 s | **23%** |
| **As the pieces' exam will ask:** its own ruler (48f9b3011), `many=` and `adviser=` in the bot, both bots at the same hands (`more:`) | five strong, `next` below, 24 last cards | 100 | 133 s | 107 s | **19%** |
| | two weak, three strong, B below | 100 | 206 s | 155 s | **25%** | |
| | five weak (learned), B below | 100 | 187 s | 148 s | **21%** |
| The same pieces, each bot an evening of its own (`apart:`, as `doubles=small` would need), `next` below | five strong, 24 last cards | 100 | 183 s | 153 s | **16%** |
| | two weak, three strong | 100 | 272 s | 222 s | **18%** |
| | five weak (learned) | 100 | 581 s | 511 s | **12%** |

**Why less with the new pieces.** Much of the work is then new and only one of the two has it: the thinking with three and more in (`many=`), which already happens once a round, and the second file's play-outs. Stopped at random with the change in, 37 of 54 stops at the strong table and 56% of 120 at the weak one were in the solver for three and more. The first guess, a memory of the council's answers, would catch little more in the exam's form: judging moves is 2% there. It would be worth another look only for `next` itself at weak tables in `apart:`, where the council plans ahead with every hand.

With more bet sizes too (`more-turn=`, out since 09:47 UTC) every turn is another question: 14% at the strong table, 10% at the mixed one.

The seconds in the rows are the ruler's, no clock for a bot: whoever is asked second finds the answer ready. How long a move takes is measured by `whole_clock`, which shares nothing.

## The rows are the same

All fields but the three that hold seconds, compared byte for byte, on practice seeds with the real files:

| Bots | Tables | Evenings and hands | Rows |
| --- | --- | --- | --- |
| `next` than B | five `second` | 1 of 100, 1 of 150, 2 of 200 | the same |
| | two weak beside three `second` | 1 of 150 | the same |
| | five weak: learned | 2 of 150 | the same |
| | five weak: formula | 2 of 150 | the same |
| `next` with all four pieces (`gear=`, `many=`, more sizes, `adviser=`) than `next` | five `second`; two weak beside three | 1 of 100 each | the same |
| with `many=` and `adviser=`, in the exam's own ruler (48f9b3011 with this commit on top), `more:` and `apart:` | five `second` with 24 last cards; two weak beside three; five weak: learned | 1 of 100 each, in either form | the same |
| the same in `more:`, four threads that share one memory | five `second` with 24 last cards | 4 of 80 | the same (and 23% less time) |

The exam's second file (`four-flopturn`) isn't on this machine, so `second` stood in for it.

- **The test** `who_shares_the_last_solves_plays_as_alone` (`over.rs`): seven searchers that differ in one word each share one memory, on a turn with an odd bet and the river after it. Each plays to the last digit as it does alone, and solves itself just what differs.
- **All tests** of `council`, `exam` and `play` pass, and so do those of `search`: 449 inside the crates and 348 in the 49 files of `search/tests` (12:23 UTC). None failed. 14 of the last are left out as always, because they want card groups that a test machine doesn't have.

What it needs: no more memory than before within what can be seen (with the new bot and four threads 3.4 GB at most, 1% more than without).
