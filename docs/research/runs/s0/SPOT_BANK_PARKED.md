# The spot bank, parked (23 Dec 2026)

Kevin paused growing it. Everything needed to go on is in this repo. $0 spent.

## Where it stands

- **Stage 1 is done and read**: 198 spots on the turn and river (`s0_3/README.md`).
- **Stage 2 is stopped, unread**: 60 of its 294 new spots are measured. Don't look at their losses
  before the stage ends, so they can still test what stage 1 showed.

## What is proven, and what isn't

Costs in bb/100 of the lab agent's hands, by the rule written down beforehand:
- Reading an opponent's odd bet as a size the agent knows: 0.97 ± 0.26. Too few bet sizes: 0.50 ±
  0.14. Card buckets: 0.38 ± 0.09.
- **Shown**: bet reading costs more than buckets overall, and the most of the three on the river, in
  3-bet pots and facing a bet off the menu. One reading at 2 standard errors, not yet repeated.
- **Not shown**: that bet reading costs more than the menu overall (1.9 standard errors), or whether
  the menu costs more than buckets.
- **Not measured**: multiway turns, the flop, anything before it, the real blueprint's own ranges.

## The one find to keep

**A bet that isn't all in is sometimes read as an all-in.** It is 0.75 of the 0.97, in 14 of 98
off-menu spots. Example: 1 bb bet into 135 bb, answered as if it were 49 bb all in. Found after the
reading, so it still needs new spots to confirm it.

- **Where**: `TableBlueprint::read`, `engine/crates/blueprint/src/table_play.rs`, lines 657 to 664.
  The rule `never-all-in` drops the menu's all-in only when `raises.len() > 1` (line 659). Where the
  all-in is the menu's only size, every bet is read as it. Mark 3's default rule does the same. The
  spot bank's copy is `reading` in `engine/crates/bank/src/errors.rs`, line 244.
- **Cheapest free test of a repair** (run on 25 Dec 2026: it FAILS, 4% instead of half, `all_in_reading/README.md`): `s0_3/parked/solved.jsonl.xz` holds, for each spot,
  what every action is worth to every hand (`reference.hands[].q`). So a new answer in those 14 spots
  can be scored in seconds, with no new solve. Try first: when the all-in is the only size and the bet
  is far from it, call instead of folding any hand whose share of the pot covers the real price. It
  passes if it cuts those spots' loss by more than half; then check it on stage 2's new spots, which
  it was not made from. Write the test down before running it.

## How to pick it up again (from the repo root; 4 cores, 15 GB)

    export WORK=/home/user/s03 TABLES=/home/user/k200
    docs/research/runs/s0/s0_3/run.sh tables    # builds the program and the k200 tables (2 GB)
    docs/research/runs/s0/s0_3/run.sh unpark    # the candidates and the 258 spots done
    docs/research/runs/s0/s0_3/run.sh stage 2   # the 234 spots left (50 turns), about 14 hours
    docs/research/runs/s0/s0_3/run.sh summary 2 # all 492 spots, and the 294 new ones alone

- Check the tables' sha256s against the ones in `run.sh`. Don't train or harvest again: training on
  several threads doesn't repeat exactly, so new candidates would be a different sample.
- `stage 2` can be stopped and started again. Keep a background wait open, or the container sleeps.
- **Files** (`s0_3/`): `PREREG.md` (section 15 says how stage 2 is read), `results-stage1.jsonl`,
  `parked/results-stage2-part.jsonl` (unread), `parked/candidates.jsonl.xz`, `parked/solved.jsonl.xz`.
- **Seeds**: 1,316,401 to 1,316,407 used (training, five harvests, the order); 1,316,408 to
  1,316,440 held for this study in `docs/research/seeds.json`.

## What would restart it

1. A repair of the all-in reading passes the free test above: stage 2's new spots then confirm it.
2. The next training plan has to choose between more buckets and more bet sizes on the turn or river:
   that needs about 1,500 spots, best from the real blueprint (about $14 for 2,000, not approved).
