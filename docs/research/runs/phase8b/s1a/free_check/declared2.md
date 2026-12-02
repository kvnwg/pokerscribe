# S1a free check, part 2: post-hoc variants, declared before they are read (2026-12-02T13:44:35Z)

Written after reading declared.md's readings 1 to 3 and 6 (arena, LBR6, tables, the variants),
before BR6 and wide-T had finished. Post hoc: chosen because of what part 1 showed, so they
are reported as exploration, never as the verdict, and the one proposed for the cloud is
confirmed on deals no variant was chosen on.

What part 1 showed: C (12 snapshots, 20M to 64M) lets LBR6 fcpa6 win +5.0 ± 1.8 bb/100 more
than I (two seeds pooled, z +2.78; the A/A control +0.6 ± 1.7). On seed 1301905, paired by
deal: more snapshots over the same span change nothing (18M every 2M minus C: -0.06 ± 1.24);
starting at 2M instead of 18M lowers it by 4.23 ± 1.39 (z -3.04), to the control's level.

Variants (all from the same dense run's snapshots, the scratch mean):
- f4e4: 4M to 64M every 4M (16 snapshots); the lab's image of the cloud's F = E = 64M.
- f8e8: 8M to 64M every 8M (8 snapshots); the image of F = E = 128M.

Readings: arena 200,000 deals on seed 1301904 (as part 1's variants); LBR6 fcpa6 20,000 deals
on seed 1301905 (paired with part 1's files). Confirmation, fresh deals: LBR6 fcpa6 on seed
1301906 (paired with I, C and A there; no variant was read on it) for f4e4, f8e8 and all. The
schedule proposed for the cloud is the cheapest whose 1301906 reading has LBR6 winning at most
as much against it as against A (the control), within one SE; if none, the full average
(dense with the average kept everywhere) is proposed instead.

## Part 3, declared 2026-12-02T13:58:50Z, after part 2's readings

Part 2's rule chose f4e4 (F = E = 64M on the cloud): on seed 1301906 LBR6 fcpa6 wins +0.61 ±
2.53 more against it than against A; f8e8 read +3.66 ± 2.55 there and fails the rule. f4e4 gets
C's remaining readings, reported (the proposal's measure, not a verdict): the seven tables on C's
seeds (1301910 + k, the same decks, so f4e4 and C compare paired), BR6 as declared.md's
reading 4 (seeds 1301907, 1301908), LBR6-wide-T as reading 5 (3,000 deals, seed 1301909).

## Part 4, declared 2026-12-02T15:37:09Z, after BR6 against I, C and f4e4

BR6 read I +3.89 ± 1.19, C +43.27 ± 1.98, f4e4 +38.48 ± 1.87 (A not yet read). A cause in the
export, not in the idea: a snapshot stores all zeros at a set whose regrets have no positive
part (the export writes nothing there; play reads zeros as uniform, as regret matching plays),
and the mean sums the stored integers, so such a snapshot counts as absent instead of as
uniform, and the mean leans to the snapshots where the set was pure. The index file has a
strategy at 11,756,861 sets, the dense run's at 8,858,353.

Reading (post hoc, reported): f4e4u, the same 16 snapshots with every all-zero set in a
snapshot counted as uniform (the training's current strategy there), sets all-zero in every
snapshot left at zero (played uniformly either way). The count of sets where the two means
differ. BR6 as reading 4 (seeds 1301907, 1301908); LBR6 fcpa6 on 1301905 and 1301906 (paired
with part 1's files). If BR6 against f4e4u is near I's, the export's mean is to be fixed (zeros
as uniform) before any cloud run, and the cloud's candidate is that mean.

## Part 5, declared 2026-12-02T16:35:42Z, after part 4

BR6 against f4e4u: +37.2 ± 1.9 (f4e4 +38.5 ± 1.9, I +3.9 ± 1.2, A +5.5 ± 1.2): the zeros
explain nothing. Reading (post hoc, reported): BR6 as reading 4 against all (32 snapshots from
2M, the trainer's own file and LBR6's best) and against cur (the current strategy alone), to
see whether any schedule this run can give comes near the index, and the scale of the effect.
