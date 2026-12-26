# Bolder files: practised with more weak players, for a hand here and there ($0)

Written on 25 December 2026, 18:10 UTC, on the manager's word, **before any of these files is trained.** **BOLDER FILES, the end (20:53 UTC): the prices before the bookings are td10 0.028 blinds a hand, td20 0.050, a10 0.051, gr10 0.072, gr20 0.122. At tables whose makers they never met td10 wins 6, td20 11, gr10 16 and 19, gr20 33 and 27. From p = 0.1 to 0.2 price and gain both grow about 1.7 times, so a bolder file isn't better value, only bigger on both sides. And gr20 may play in at most 4% of a strong stranger's hands, td20 and gr10 in 22%, td10 and a10 in all.** Nothing is launched and nothing is adopted by this.

**Like you're five.** Our bot that practised with bad players is too greedy to play always: clever players take money from it. But maybe we only let it out to play when everybody at the table is surely a bad player. Then it may be even greedier. Here we make greedier ones and measure two things: how much more they take from bad players, and how much a clever player takes from them.

**What it is for.** Another session builds a switch (`docs/research/runs/council/two_files/PLAN.md` on `claude/better-reading-1`): the council plays from the strong file, and takes the practised file for one hand only when everybody still in is surely unlike us and has paid a small price before. **The rule stands on that session's page.** Here are only the figures that it needs. This page has no rule of its own, and no figure on it says that a file is stronger.

## The files

The first pilot's form and recipe: weak seats and nobody else, no free opponent, 12 minutes by the clock, the discounts for 9,000,000 rounds, the same tree, cards and machine (`README.md`). The base is e0, the same file.

| File | Who sits there | p | Seed |
| --- | --- | --- | --- |
| a10, a20 | All four kinds | 0.1, 0.2 | the first pilot's |
| gr20 | G and R only | 0.2 | 1,318,310 |
| td20 | T and D only | 0.2 | 1,318,311 |
| gr40 | G and R only | 0.4 | 1,318,312 |
| td40 | T and D only | 0.4 | 1,318,313, never used |
| a40 | All four kinds | 0.4 | 1,318,314, never used |

**The files at p = 0.4 are given up on the manager's word (20:53 UTC):** another lab's gr40 loses 43 alone among strangers. gr40 was trained here but never judged, td40 and a40 weren't trained. a20's attackers weren't played either.

The seeds stood in the block for the council, which never needed them.

## The judges

- **Alone among five strangers, and a stranger among five of it:** 400,000 deals (1,318,055).
- **The three weak kinds** (1,316,699) and **the folk** (1,317,850): 24,000 sessions each, the plain files, without any council.
- **`gut`** (1,316,655), new here: weak players who go by feeling, written by a session that never saw the council. No file here ever practised with them, so all of what is won there is honest. 24,000 sessions. The seed was used twice before, so it is no fresh judge.
- **fcpa6 and off6** (1,318,056), 100,000 deals each.
- **trap6,** the same 100,000 deals: it slow-plays, and it sets the council's price. A file's price is the worst of the three, so it waits for all three.

**`gut` is played but not looked at (18:50 UTC).** The switch's plan says that nobody looks at `gut` before the candidate stands, because it judges the second reading. This table could help to choose the level, so its `gut` column stays shut until then. The matches lie on the machine, and I haven't read one of them. `GUT=1 read_weak.py bold` opens the column.

**What is honest.** A gain is honest at the tables whose makers the file never met. For gr20 and gr40 these are `learned`, the folk and `gut`. For td20 and td40 these are `formula`, `amateur` and `gut`. For the a files it is `gut` alone, so nothing in the table below is honest for them.

**The last two columns (19:10 UTC, on the manager's word).**

- **Its price** c in big blinds a hand is (what the worst of the three attackers wins more a hand + two errors) / 3.25 **+ (what he is booked more a hand) / 5.** The second part is missing here: these matches keep only the chips of each deal and no notes, so they can't count bookings. It comes from the strikes of the switch's own script. So the true price is this column or more, if he is booked more.
- **It may play at most** this share of a strong stranger's hands: the loss in every hand (alone) times the share must stay under 0.4 bb/100.

## The figures

bb/100, minus e0 on the same cards, ± the cards alone. A dash isn't played yet. In bold: honest. The first rows are the first pilot's.

| Minus e0 | alone | a stranger among five | fcpa6 | off6 | trap6 | formula | amateur | learned | folk | its price, without the bookings | it may play at most, of a strong stranger's hands |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| e0 itself | +2.20 ± 0.11 | -2.57 ± 0.12 | +41.04 ± 1.12 | +61.41 ± 1.16 | +39.95 ± 1.02 | +27.52 ± 0.33 | +9.75 ± 0.40 | +32.12 ± 0.39 | +10.03 ± 0.47 | | |
| a10 | -0.26 ± 0.04 | -2.98 ± 0.08 | +7.48 ± 1.35 | +13.67 ± 1.38 | +9.00 ± 1.18 | +10.78 ± 0.33 | +17.40 ± 0.41 | +12.39 ± 0.37 | +15.59 ± 0.47 | 0.051 | all |
| a20 | -3.73 ± 0.06 | -8.01 ± 0.11 | - | - | - | +21.37 ± 0.40 | +26.96 ± 0.49 | +29.81 ± 0.45 | +24.73 ± 0.53 | - | 10% |
| gr10 | -1.78 ± 0.05 | -7.37 ± 0.10 | +12.22 ± 1.43 | +20.44 ± 1.48 | +11.92 ± 1.25 | +15.75 ± 0.38 | +24.00 ± 0.46 | **+15.58 ± 0.41** | **+19.23 ± 0.50** | 0.072 | 22% |
| td10 | -0.06 ± 0.03 | -0.34 ± 0.06 | +3.95 ± 1.28 | +5.22 ± 1.29 | +6.76 ± 1.09 | **+6.22 ± 0.30** | **+6.39 ± 0.37** | +9.05 ± 0.34 | +9.84 ± 0.44 | 0.028 | all |
| gr20 | -9.70 ± 0.09 | -30.63 ± 0.18 | +25.38 ± 1.56 | +36.47 ± 1.63 | +28.64 ± 1.41 | +27.39 ± 0.47 | +33.28 ± 0.57 | **+32.99 ± 0.51** | **+26.97 ± 0.59** | 0.122 | 4% |
| td20 | -1.78 ± 0.04 | +0.29 ± 0.08 | +10.57 ± 1.36 | +13.42 ± 1.42 | +11.94 ± 1.19 | **+10.83 ± 0.34** | **+11.08 ± 0.42** | +20.32 ± 0.39 | +15.31 ± 0.48 | 0.050 | 22% |

**Where each file is:** on the lab's machine, `/root/weak-lab/pilot/NAME-time.bps`, cards `/root/weak-lab/k20`. `programs/read_weak.py bold` prints this table.
