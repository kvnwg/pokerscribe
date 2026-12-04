# Amendment 3 to S1b: N with near-all-in for agents built from now (4 Dec 2026)

S1b - 1 for Manager Fred. This records the manager's decision of 02:35 UTC on 4 Dec 2026 on the
salvage review's fix (PR #192, `../phase8b/s1a/SALVAGE.md`). It is recorded before any judged
hand of S1b or of (b)'s yardstick. It builds on Amendment 2 (`AMENDMENT_P_OFF.md`).

## Why

The salvage review verified N (`never-all-in`) and found one misread at its edge. N reads a raise
above the menu's largest other raise that commits the raiser as that other raise, not as all in.
An example is an open to 95 of 100 big blinds, read as the 2.5 times open, so the hand goes on
as if the raiser had most of the stack behind. The fix is an opt-in read rule, `near-all-in`:
- **What it does**: where the menu has the all-in and another raise, a raise above every other
  raise of the menu that leaves the raiser at most a quarter of the pot behind once called is
  read as the menu's all-in.
- **Where it lives**: `blueprint::ReadRules::near_all_in`, file spec
  `read=never-all-in+near-all-in`.
- **Tests**: five regression tests, mutation-checked (`SALVAGE.md`).
- **Where it fires**:
  - at the training tables, 9 of 13,603 bot raises, all after the flop;
  - never in BR6 or the arena, which play only menu sizes;
  - among the exploiters, LBR6-wide-T's two-pot bet can commit. On the flop of a 4-bet pot at
    `six-lean`'s sizes it is 70.5bb of 83.1bb. N reads it as the 1.5 pot bet, `near-all-in`
    as all in.

## The decision

The manager adopted it as a misread fix with regression tests (CLAUDE.md: a plain bug fix needs
a regression test, not a simulation).

| | Before | From 4 Dec 2026, 02:35 UTC |
| --- | --- | --- |
| Frozen anchors: R0 (`../roadmap/r0.json`) and R0-P (`../roadmap/r0_minus_p.json`) | N alone | **unchanged**, exactly as frozen: N alone |
| S1b's candidate C | the new blueprint + N (Amendment 2) | **the new blueprint read with `never-all-in+near-all-in`** |
| Every agent built from now that plays with N | N | **N with `near-all-in`** |
| N's leave-one-out (C against C-N, ROADMAP 2.9) | leaves N out | **leaves both rules out together**: C-N is C's file with no read rule |
| The lab R0 of S1b.0's lab yardsticks | the unpurified 64M lab file with N | **the same file read with `never-all-in+near-all-in`** |
| Candidate (b)'s yardstick (`b_lab/PREREG_N.md`) | N on both arms, 92c2147's binary | **`never-all-in+near-all-in` on both arms**; binaries, bindings and tools from main at or after #192's merge; an equivalence check against 92c2147, then the timing pilot on held seeds (`PREREG_N.md`, "Amendment 3") |
| Te | 10 for LBR6 fcpa6, 20 for wide-T and wide-H | **unchanged** |
| L and P | P off the default; a worker to assess what is worth salvaging | **discarded** (`SALVAGE.md`), thresholding and noise-targeted variants included |

The default reading of a blueprint stays unchanged, and so does every figure already taken: the
screen, the free check, BR6, the lab P check and R0's readings. `near-all-in` was in none of them.

## The anchor's reading of the fix: a reported figure (the manager, 02:33 UTC)

C reads with `near-all-in`, and the anchor it is judged against doesn't. The exploiter
condition's Δe = (what e wins against C) - (what e wins against the anchor) therefore includes
the fix's effect wherever an exploiter commits a raiser off the menu. LBR6-wide-T's two-pot bet
is the known case. Part of a pass on wide-T could then come from the read fix rather than the
blueprint. The size is unknown, probably small (4-bet pots on the flop).
- **Added, reported only** (the manager accepted it at 02:33 UTC, before any judged hand):
  beside each gated Δe, the gate reports Δe against R0-P read with `never-all-in+near-all-in`.
  It runs on the same exploiter, seed and deals as the gated figure, paired by deal. The anchor
  is unchanged and the gated figure decides. The extra figure shows how much of C's Δe the read
  fix accounts for. It costs one more run of each exploiter against the anchor.

## What doesn't change

- R0's and R0-P's files and definitions, and `r0.json` and `r0_minus_p.json`, are never edited.
- `AMENDMENT.md` and Amendment 2, except as in the table. Where they say N for C or for an agent
  built from now, read N with `near-all-in`. Where they say N for R0 or R0-P, read N alone.
- B0 stays the frozen floor.
- The $100 and its tally: $5.52 since 2 Dec. This amendment costs $0.
