# Sequential gates: the design, exact

Written by `design.py` (normal theory; `tools/sequential.py`). One-sided false-pass
chance 0.00621 (today's z >= 2.5 read once) in every design.

## The bars, by number of looks (equal looks)

| Looks | Spending | Bars at each look |
| ---: | --- | --- |
| 2 | Lan-DeMets O'Brien-Fleming | 3.70, 2.50 |
| 3 | Lan-DeMets O'Brien-Fleming | 4.60, 3.15, 2.52 |
| 4 | Lan-DeMets O'Brien-Fleming | 5.35, 3.70, 2.96, 2.53 |
| 5 | Lan-DeMets O'Brien-Fleming | 6.01, 4.17, 3.35, 2.87, 2.54 |
| 4 | classic O'Brien-Fleming | 5.07, 3.59, 2.93, 2.54 |
| 4 | Lan-DeMets Pocock | 2.85, 2.87, 2.88, 2.88 |

## Largest N and expected deals, no futility stop

Largest N: the sequential run's most deals, as a share of today's fixed N, for the same
chance of passing at the edge the gate is sized for. Expected deals and the chance of
passing at a true edge of m times that edge.

### Sized for 50% at the edge (expected z 2.50 at today's N)

| Looks | Largest N | m = 0 | m = 0.5 | m = 1 | m = 1.5 | m = 2 | m = 3 | m = 5 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (today) | 1.000 | 1.00 (0.6%) | 1.00 (10.6%) | 1.00 (50.0%) | 1.00 (89.4%) | 1.00 (99.4%) | 1.00 (100.0%) | 1.00 (100.0%) |
| 2 | 1.001 | 1.00 (0.6%) | 1.00 (10.6%) | 0.99 (50.0%) | 0.93 (89.4%) | 0.78 (99.4%) | 0.53 (100.0%) | 0.50 (100.0%) |
| 3 | 1.006 | 1.01 (0.6%) | 1.00 (10.5%) | 0.96 (50.0%) | 0.85 (89.5%) | 0.71 (99.4%) | 0.54 (100.0%) | 0.34 (100.0%) |
| 4 | 1.011 | 1.01 (0.6%) | 1.00 (10.5%) | 0.95 (50.0%) | 0.82 (89.5%) | 0.67 (99.4%) | 0.50 (100.0%) | 0.30 (100.0%) |
| 5 | 1.015 | 1.01 (0.6%) | 1.00 (10.5%) | 0.94 (50.0%) | 0.80 (89.5%) | 0.65 (99.4%) | 0.46 (100.0%) | 0.33 (100.0%) |

### Sized for 80% at the edge (expected z 3.34 at today's N)

| Looks | Largest N | m = 0 | m = 0.5 | m = 1 | m = 1.5 | m = 2 | m = 3 | m = 5 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (today) | 1.000 | 1.00 (0.6%) | 1.00 (20.3%) | 1.00 (80.0%) | 1.00 (99.4%) | 1.00 (100.0%) | 1.00 (100.0%) | 1.00 (100.0%) |
| 2 | 1.001 | 1.00 (0.6%) | 1.00 (20.3%) | 0.96 (80.0%) | 0.78 (99.4%) | 0.58 (100.0%) | 0.50 (100.0%) | 0.50 (100.0%) |
| 3 | 1.005 | 1.01 (0.6%) | 0.99 (20.3%) | 0.89 (80.0%) | 0.71 (99.4%) | 0.60 (100.0%) | 0.37 (100.0%) | 0.34 (100.0%) |
| 4 | 1.010 | 1.01 (0.6%) | 0.99 (20.3%) | 0.87 (80.0%) | 0.66 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.25 (100.0%) |
| 5 | 1.014 | 1.01 (0.6%) | 0.99 (20.2%) | 0.85 (80.0%) | 0.64 (99.4%) | 0.51 (100.0%) | 0.39 (100.0%) | 0.22 (100.0%) |

## Four looks with a futility stop (non-binding)

Stop and fail at look 2 or 3 when z is below the futility bar. The pass bars are
unchanged (non-binding), so the false-pass chance can only fall. The stop costs some
chance of passing at the edge; the second row of each pair raises the largest N to
win it back.

### Sized for 50% at the edge

| Futility bar | Largest N | m = 0 | m = 0.5 | m = 1 | m = 1.5 | m = 2 | m = 3 | m = 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 1.011 | 1.01 (0.6%) | 1.00 (10.5%) | 0.95 (50.0%) | 0.82 (89.5%) | 0.67 (99.4%) | 0.50 (100.0%) | 0.30 (100.0%) |
| z < 0 at looks 2, 3 | 1.011 | 0.73 (0.6%) | 0.90 (10.5%) | 0.93 (49.9%) | 0.81 (89.5%) | 0.67 (99.4%) | 0.50 (100.0%) | 0.30 (100.0%) |
| z < 0 at looks 2, 3 | 1.013 | 0.73 (0.6%) | 0.90 (10.5%) | 0.93 (50.0%) | 0.81 (89.5%) | 0.67 (99.4%) | 0.50 (100.0%) | 0.30 (100.0%) |
| z < 0.5 at looks 2, 3 | 1.011 | 0.64 (0.6%) | 0.81 (10.4%) | 0.90 (49.5%) | 0.81 (89.2%) | 0.67 (99.3%) | 0.50 (100.0%) | 0.30 (100.0%) |
| z < 0.5 at looks 2, 3 | 1.021 | 0.65 (0.6%) | 0.82 (10.5%) | 0.90 (50.0%) | 0.81 (89.5%) | 0.67 (99.4%) | 0.51 (100.0%) | 0.30 (100.0%) |

### Sized for 80% at the edge

| Futility bar | Largest N | m = 0 | m = 0.5 | m = 1 | m = 1.5 | m = 2 | m = 3 | m = 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 1.010 | 1.01 (0.6%) | 0.99 (20.3%) | 0.87 (80.0%) | 0.66 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.25 (100.0%) |
| z < 0 at looks 2, 3 | 1.010 | 0.73 (0.6%) | 0.93 (20.2%) | 0.86 (79.9%) | 0.66 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.25 (100.0%) |
| z < 0 at looks 2, 3 | 1.011 | 0.73 (0.6%) | 0.93 (20.3%) | 0.86 (80.0%) | 0.66 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.25 (100.0%) |
| z < 0.5 at looks 2, 3 | 1.010 | 0.64 (0.6%) | 0.86 (20.0%) | 0.85 (79.5%) | 0.66 (99.3%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.25 (100.0%) |
| z < 0.5 at looks 2, 3 | 1.020 | 0.64 (0.6%) | 0.87 (20.2%) | 0.86 (80.0%) | 0.67 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.26 (100.0%) |

## The proposed design, exact

Four equal looks, largest N 1.02 times today's fixed N: it covers both sizings,
with or without the futility stop at z < 0 (they need at most 1.013). Expected deals as
a share of today's N, and the chance of passing, at a true edge of m times the edge the
gate is sized for.

| Sized for | Futility | m = 0 | m = 0.5 | m = 1 | m = 1.5 | m = 2 | m = 3 | m = 5 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50% | today (fixed N) | 1.00 (0.6%) | 1.00 (10.6%) | 1.00 (50.0%) | 1.00 (89.4%) | 1.00 (99.4%) | 1.00 (100.0%) | 1.00 (100.0%) |
| 50% | none | 1.02 (0.6%) | 1.01 (10.6%) | 0.96 (50.4%) | 0.82 (89.8%) | 0.67 (99.4%) | 0.51 (100.0%) | 0.30 (100.0%) |
| 50% | z < 0 at looks 2, 3 | 0.74 (0.6%) | 0.91 (10.6%) | 0.94 (50.4%) | 0.82 (89.7%) | 0.67 (99.4%) | 0.51 (100.0%) | 0.30 (100.0%) |
| 80% | today (fixed N) | 1.00 (0.6%) | 1.00 (20.3%) | 1.00 (80.0%) | 1.00 (99.4%) | 1.00 (100.0%) | 1.00 (100.0%) | 1.00 (100.0%) |
| 80% | none | 1.02 (0.6%) | 1.00 (20.5%) | 0.87 (80.5%) | 0.67 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.26 (100.0%) |
| 80% | z < 0 at looks 2, 3 | 0.74 (0.6%) | 0.94 (20.5%) | 0.87 (80.4%) | 0.67 (99.4%) | 0.54 (100.0%) | 0.41 (100.0%) | 0.26 (100.0%) |

## What a run reports when it stops early

The edge read at the look where a run stops, over the true edge (simulated, 1,000,000
runs a row, normal theory; four looks, largest N 1.02 times today's, futility z < 0 at
looks 2 and 3; sized for 50%). A run stops early because its z is high, so the figure at
an early stop overstates the edge. Runs that go to the last look understate it a little.

Today's column is the same ratio for today's rule, over the runs that pass: a gate that
passes overstates its edge already, most when the edge is near the one it is sized for.

| True edge | Today: mean ratio, passes | Stops early | Mean ratio, all passes | Mean ratio, early passes | Median ratio, early passes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 x the sized edge | 1.32 | 22.1% | 1.40 | 1.67 | 1.57 |
| 1.5 x the sized edge | 1.05 | 62.6% | 1.12 | 1.23 | 1.17 |
| 2 x the sized edge | 1.00 | 92.2% | 1.05 | 1.08 | 1.07 |
| 3 x the sized edge | 1.00 | 100.0% | 1.02 | 1.02 | 1.00 |

