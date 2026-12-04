# Leaf tables by start state: how much the tables differ among nodes that share one (pre-registered)

3 Dec 2026, the S4/S5 worker for Manager Fred, $0. Written and pushed before any data.

## Why

Phase 8b planned the two-player leaf tables for `six-lean` at 21.8 GB: 8,510 two-player
turn starts x 200 x 200 cells x 16 lanes x 4 bytes. The 8,510 count comes from `blueprint size`
(`runs/phase8/sizing.jsonl`), which counts *distinct start states*. The leaf build on main
(`search::table_leaf`, S2) makes one table per *node of the table tree*, and the same start
state reached by different betting lines is a different node, with its own strategy below it.
Mark 3's tree has 45,999 two-player turn-start nodes (counted by the lab R0's build, whose tree
is Mark 3's: the same 75,470,624 information sets at k10). At k200 that is 117.8 GB at 16 lanes
in f32.

Option D keeps the planned 21.8 GB: one table per start state, shared by every node that
reaches it. Its cost is the error of giving each node its group's table instead of its own.
This measures that error on the lab R0, where both kinds of table can be had.

## Method

- **Inputs** (all fixed, `../../s1b/b_lab/PREREG.md`):
  - the lab R0 `lab_r0.bps` (sha256 `bafa2857...`);
  - its leaf tables `lab_r0.bps.leaf` (`d6f783b0...`: 16 lanes, 20,000 deals a node, seed 7, k10);
  - the k10 bucket tables.
- **The nodes**: `TableLeaves::new(bp, Start::Turn)`, the build's own list: every turn-start
  node with exactly two seats in.
- **A node's start state**: the two seats (out of position, in position), the chips each has
  in, and the pot. The pot carries the folded seats' chips. The betting below the node and its
  payoffs depend on nothing else, so nodes with the same start state have the same subtree.
  This groups the folded seats' chips by their total, which may merge a few of `blueprint
  size`'s distinct states. The number of groups is reported beside 8,510.
- **No sampling noise between nodes.** Every node's table is built from the same deal stream
  (seed 7, deal i the same for every node), so the tables of two nodes with the same subtree
  differ only through the strategies below them.
- **A node's weight** (reach proxy) is the probability of its betting line under the
  blueprint, with each action's probability averaged over the acting seat's holdings:
  - before the flop, over the 169 starting-hand classes weighted by their combos;
  - after it, over the 10 flop buckets equally.
  This proxy ignores how hands carry through a line. It is used because a table read at a
  rarely reached node matters less in play.
- **The error at a node**: M(node) is the mean over the table's 100 cells and 16 lanes of
  |v_node - v_group|. Here v_group is the group's reach-weighted mean table, which is what D
  would store. It is in shares of the pot at the leaf. A node alone in its group has M = 0.
- **Reported**:
  - the counts (nodes, groups, nodes in groups of two or more);
  - the reach-weighted mean of M and its 50th, 90th and 99th percentiles over all nodes;
  - the same over nodes in groups of two or more;
  - the same with every node weighted equally;
  - the largest M and its line;
  - M by the start state's pot size (in bands).
- **The program**: `engine/crates/search/examples/leaf_spread.rs`, run once on the files
  above.

## Read rule (fixed before the data)

On the reach-weighted figures over all nodes:

- **Hardly differ**: mean M ≤ 0.005 and 90th percentile ≤ 0.01. D is worth building, and is
  still checked against per-node tables at lab scale (a no-worse comparison) before any use.
  1% of the pot is the flop solve's exploitability target.
- **Differ**: mean M > 0.01 or 90th percentile > 0.02. D is not recommended. 2% of the pot is
  the turn solve's target.
- **In between**: reported as inconclusive. D would need the lab no-worse check to say anything.

## Limits, stated before the data

- k10, a 64M-iteration file. At k200 the cells are finer and Mark 3 trained 16 times longer;
  the spread there may be larger or smaller. The k10 result is the only one available at $0.
- The reach proxy isn't the real frequency of a line in play.
- M averages |difference| over cells equally, not by how often each cell is dealt.
- The figure is an error in leaf values, not in bb/100. What it costs in play is unknown until
  measured (safeguard 1: an unknown cost counts as over 2 bb/100).
