# Blueprint 2: tree counts and the cost model

For `../DESIGN.md`. $0, counted in a 4-core, 15 GB container on 10 Dec 2026.

- `counts.jsonl`: one line per tree from `engine/crates/abstract_game/examples/bp2_sizes.rs`
  (later lines of a name replace earlier ones; the early lines lack the shared turn-start
  counts). Lines run with `skip=1` have `NaN` nodes an iteration (the library's traversal
  estimate was left out to fit the container's memory).
- `designs.json`: the designs costed in `DESIGN.md` (which counts, which sharing, which buckets;
  C's nodes an iteration is an estimate: the counted J_mwr_all's 300.9 times 278.7 / 255.6, the
  4-bet sizes' effect without limps).
- `cost.py`: `python3 cost.py counts.jsonl` prints slots, information sets, memory, leaf tables,
  speed and cost at r = 3 and r = 12 for each design (the model is in its docstring and
  `DESIGN.md` section 5).

The counts, from `engine/`, with `B=./target/release/examples/bp2_sizes` after
`cargo build --release -p abstract_game --example bp2_sizes`:

```
RE="2.5x,a/m,3x,1.1,2,a/2.25x,a/a"
JT="2x,2.5x,5x,a/m,3x,1.1,2,a/2.25x,a/a"
J4="2x,2.5x,5x,a/m,3x,1.1,2,a/m,2.25x,1.1,a/a"
MWF="0.5,a/1,a/-"
$B name=lean
$B name=L_mwr flop_mw=$MWF
$B name=Q_re pre_hu=$RE pre_mw=$RE
$B name=Q_re_mwr pre_hu=$RE pre_mw=$RE flop_mw=$MWF                                  # A
$B name=Q_op pre_hu="2x,2.5x,5x,a/3x,a/2.25x,a/a" pre_mw="2x,2.5x,5x,a/3x,a/2.25x,a/a" open_sb="2x,3x,5x,a"
$B name=Q_joint pre_hu=$JT pre_mw=$JT open_sb="2x,3x,5x,a"
$B name=Q_joint+4b pre_hu=$J4 pre_mw=$J4 open_sb="2x,3x,5x,a"                       # B
$B name=J4_mwr pre_hu=$J4 pre_mw=$J4 open_sb="2x,3x,5x,a" flop_mw=$MWF
$B name=lean_all limp=all
$B name=Q_joint_all pre_hu=$JT pre_mw=$JT open_sb="2x,3x,5x,a" limp=all skip=1
$B name=J_mwr pre_hu=$JT pre_mw=$JT open_sb="2x,3x,5x,a" flop_mw=$MWF
$B name=J_mwr_all pre_hu=$JT pre_mw=$JT open_sb="2x,3x,5x,a" flop_mw=$MWF limp=all
$B name=J4_mwr_all pre_hu=$J4 pre_mw=$J4 open_sb="2x,3x,5x,a" flop_mw=$MWF limp=all skip=1   # C
```

Q_joint_all and J_mwr_all take a few minutes each; J4_mwr_all needs `skip=1` here (the
library's count of its 1.17B-decision tree ran out of memory). Two richer postflop variants of C
(Pluribus-like multiway turn and river menus) ran out of memory before `skip` existed and were
not rerun.
