# Leaf tables by start state: the result

4 Dec 2026, the S4/S5 worker for Manager Fred, $0. The plan, read rule included, is `PLAN.md`
(pushed in 637cf16 before any data).

**Outcome: "Differ".** The reach-weighted mean M is 0.0124 and its 90th percentile 0.0553,
above the rule's 0.01 and 0.02. By the plan, option D (one table per start state, shared by
every node that reaches it) is not recommended.

## The run

- **Inputs**, as planned:
  - `lab_r0.bps` (sha256 `bafa2857598cf346...`);
  - `lab_r0.bps.leaf` (`d6f783b08f1d4c45...`: 10 buckets, 16 lanes, 20,000 deals a node, seed 7);
  - the k10 bucket tables.
- **The program**: `engine/crates/search/examples/leaf_spread.rs`, run once as planned. It took
  3.3 s on 4 cores.
  ```
  leaf_spread --strategy lab_r0.bps --tables /root/abstraction/k10 --leaf lab_r0.bps.leaf --out result.json
  ```
- **A second run**, with a check beyond the plan added to the program (below):
  - `result.json` is that run.
  - `result_first_run.json` is the planned run.
  - Every planned figure is the same in both up to the last two digits (the order a sum is
    taken in).

## Counts

- **Nodes**: 45,999 two-player turn-start nodes (and 44,808 multiway, which get no tables).
- **Groups by start state** (the two seats, the chips each has in, the pot): 3,217.
  - 3,059 of them hold two or more nodes; together they hold 45,841 nodes.
  - 158 nodes are alone in their group.
  - `blueprint size` counts 8,510 distinct states because it also tells apart which folded
    seat put in which chips. The two players' game below the node doesn't depend on that.
- **Reach**: the proxy reaches 41,138 nodes. The other 4,861 lie under an action that no
  holding takes, so their reach is 0.
  - The reached nodes' reach sums to 0.350.
  - 0.155 of it (44%) is on the 158 nodes alone in their group.

## M, the mean |v_node - v_group| over cells and lanes, in shares of the pot

| weights | nodes | mean | 50th | 90th | 99th |
| --- | --- | --- | --- | --- | --- |
| reach, all nodes (**the rule's**) | 45,999 | **0.0124** | 0 | **0.0553** | 0.195 |
| reach, nodes in groups of 2+ | 45,841 | 0.0223 | 0 | 0.0941 | 0.200 |
| equal, all nodes | 45,999 | 0.0876 | 0.0741 | 0.178 | 0.365 |
| equal, nodes in groups of 2+ | 45,841 | 0.0879 | 0.0744 | 0.178 | 0.366 |

By the start state's pot (reach-weighted):

| pot (bb) | nodes | reach | mean | 90th | 99th |
| --- | --- | --- | --- | --- | --- |
| under 5 | 3 | 0.026 | 0 | 0 | 0 |
| 5 to 10 | 40 | 0.183 | 0.0044 | 0 | 0.200 |
| 10 to 20 | 244 | 0.089 | 0.0258 | 0.106 | 0.190 |
| 20 to 50 | 2,275 | 0.044 | 0.0249 | 0.098 | 0.235 |
| 50 and over | 43,437 | 0.008 | 0.0161 | 0.053 | 0.197 |

The largest M is 1.42 pots, at node 1,002,157: seats 1 and 2 (the small blind out of
position, the big blind in position), 7.5 bb each in, a 20 bb pot.

## Reading it

- **The read rule's figures put D in "Differ".** The rule's mean (0.0124) is held down by the
  44% of reach on nodes alone in their group, whose M is 0 by definition.
  - Where D would share a table (nodes in groups of 2+), the reach-weighted mean is 2.2% of
    the pot and the 90th percentile 9.4%.
  - That is above the turn solve's 2% target, which the rule used as its line.
- **Rarely reached nodes differ most.** Weighting every node equally, the mean is 8.8% of the
  pot. Most of the 45,999 nodes are deep lines with pots of 50 bb or more.
- **What it costs in play is unknown.** M is an error in leaf values, not in bb/100. By
  safeguard 1, an unknown cost counts as over 2 bb/100.

## A check beyond the plan: do a group's nodes share one subtree?

D can share a table only between nodes whose subtrees are the same game. The second run
hashes each node's subtree: who acts and the actions at each decision point, and at each end
the two seats' chips, the pot and who of the two is still in. It then checks each group.

- All 3,217 groups hold one subtree each. The grouping by start state is the right one, and
  splitting the groups by subtree changes nothing.
- So D at Mark 3's scale would hold 3,217 tables, not 8,510. At k200, 16 lanes in f32, that
  is 3,217 x 200 x 200 x 16 x 4 bytes = 8.2 GB. D still fails the rule.

## Limits (as planned, and one more)

- k10 and a 64M-iteration file. At k200 the cells are finer and Mark 3 trained 16 times
  longer, so the spread there may be larger or smaller.
- The reach proxy isn't the real frequency of a line in play.
- M averages over cells equally, not by how often each cell is dealt.
- M is in leaf values, not bb/100.
- **One more:** no noise enters between nodes. Each table is an exact walk of its subtree on
  the same deals: no actions are sampled (`search::table_leaf`). But a cell's value is a mean
  over the deals that land in it: the fewest 10, the median 140, the most 1,375. A mean
  |difference| over few deals tends to come out a little high, so M may be slightly overstated
  in thin cells.
