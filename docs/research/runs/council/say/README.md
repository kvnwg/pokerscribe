# Should a kind of model have the more say the better it has foretold this very player?

25 December 2026, $0, one free container. **By bits yes, clearly: at all four makers it was picked on, and at the blind kind too. The chips are playing.** The plan, with its rules and its schedule, was written before any figure: `PLAN.md`. Nothing here is adopted.

In the average of our council every kind of model has the same say. That is where new kinds fail: a kind helps where it is nearer the player than the others are, and harms where it is further away (`../kinds/README.md`). Here each kind's say follows how well it has foretold this player, one hand ahead, hand after hand.

## Steps 1 and 2: bits, and the form (13:12 UTC)

**The rule picked t = 0.1 with a floor of a quarter,** `between=0.1&keep=0.25`, and it is frozen from here on: a kind's say is its likelihood to the power 0.1, and every kind keeps a quarter of an equal say. It loses fewer bits than the plain average by 15 errors, and more at none of the four makers. So it plays for chips.

Bits a decision less than the plain average (below 0 is better), 40 sessions a maker, always without the kinds related to the maker:

| | Formula | Amateur | Learned | Folk, open people | Together |
| --- | --- | --- | --- | --- | --- |
| The plain average's own bits | 0.580 | 0.458 | 0.343 | 0.133 | |
| t = 0.03, floor a quarter | -0.009 | -0.015 | -0.009 | -0.030 | -0.016 ± 0.001 |
| **t = 0.1, floor a quarter** | -0.010 ± 0.003 | -0.029 ± 0.002 | -0.016 ± 0.003 | -0.048 ± 0.005 | **-0.026 ± 0.002** |
| t = 0.3, floor a quarter | +0.006 | -0.028 | -0.009 | -0.055 | -0.022 ± 0.003 |
| t = 1, floor a quarter | **+0.028** | -0.020 | +0.008 | -0.055 | -0.010 ± 0.003 |
| t = 1, no floor: the plain rule of chances | **+0.088** | +0.009 | **+0.084** | -0.042 | **+0.035 ± 0.006** |
| 15 hands, no floor: the fewest bits | -0.008 | -0.034 | -0.012 | -0.051 | -0.026 ± 0.002 |

**By the hands seen so far** (the picked form):

| Hands | Formula | Amateur | Learned | Folk | Together |
| --- | --- | --- | --- | --- | --- |
| 0 to 30 | -0.002 | -0.006 | -0.001 | -0.010 | -0.005 ± 0.001 |
| 30 to 100 | -0.009 | -0.018 | -0.004 | -0.033 | -0.016 ± 0.001 |
| 100 to 300 | -0.011 | -0.036 | -0.023 | -0.059 | -0.032 ± 0.002 |

- **The strict rule of chances is worse than the plain average.** After 200 hands it gives 0.90 to 0.96 of the say to one kind, and none of our kinds is right about a stranger. Trusting the past a little is right, trusting it fully isn't.
- **The gain grows with the hands,** as it should, and it is the largest at real people. There the average loses the fewest bits anyway, because P is near them.
- **The floor costs nothing here.** With t = 0.1 the bits are the same with a quarter and with nothing (-0.0257 and -0.0260). So it is there for safety and nearly free.
- All 15 forms: `pick.txt`.

**The blind kind, read once with the form already frozen (13:19 UTC): the largest gain of all, -0.048 ± 0.006** (8.6 errors; the average's own difference from the truth is 1.020 there, `gut.txt`). After 15 hands -0.010 ± 0.002, after 60 -0.037 ± 0.004. Nobody can look into those players, so only differences between two forms mean something. P gets the most say there, 0.41 after 200 hands.

**Who gets the say,** the picked form after 200 hands of notes, on average (an equal say is 0.20, 0.33 at the learned players and 0.17 at the folk):

| | G | T | D | R | P | W | The first kind has | At most |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Formula | | 0.15 | 0.24 | 0.27 | 0.27 | **0.07** | 0.39 | 0.69 |
| Amateur | **0.43** | 0.13 | 0.14 | | 0.22 | **0.08** | 0.45 | 0.72 |
| Learned | 0.51 | | | 0.16 | | **0.34** | 0.56 | 0.78 |
| Folk | 0.07 | 0.11 | 0.19 | 0.05 | **0.53** | 0.06 | 0.53 | 0.79 |

**So the say goes where the chips said it should.** W loses it at the formula players and the amateurs, where it harmed, and keeps a full say at the learned players, where it helped. G has the most at the amateurs, P at real people. After 15 hands nothing has moved yet: the first kind has 0.20 to 0.38. All forms: `who.txt`.

## Safety on paper

**Somebody could act like one kind, wait until it has most of the say, and then play another way.** What holds him back, and what doesn't:

1. **The price holds every hand, whatever the say is.** A council leaves the file's play only against somebody whose account pays, 0.15 big blinds an open hand for each council, so 0.75 against five. The account counts what he truly gave away. The say has no part in it.
2. **So all depends on one figure: L, what five open councils lose a hand** to somebody who knows their exact play. Whoever gives away G big blinds buys (7.5 + G) / 0.75 open hands. He nets **10 L + G (L / 0.75 - 1)**.
   - **If L is below 0.75, giving away more never pays.** The best he can do is use up the credit: 10 open hands, at most 7.5 big blinds, or **2.5 bb/100 over a session of 300 hands**. That is the worst case, and +5 is our bar.
   - **If L is above 0.75, he can milk the council** again and again, and there is no bound but the session.
3. **The floor bounds the say.** With six kinds no kind ever has more than 0.79 of it (three quarters, and its own part of the last quarter), and the others together never less than 0.21. In the plain average one kind has 0.17.
4. **Steering is slow.** At the power 0.1 a kind needs about 23 nats of evidence more than another to have ten times its say, before the floor. Honest players who really are like one kind give it 0.50 at most after 15 hands, 0.71 after 60 and 0.79 after 200 (the largest of 200 players at each of four makers). A faker who does it for that long gives away chips all the while, but the account books them for him.

**The doubt that is left:** what a wrong belief costs isn't bounded by the say. A single wrong shove costs a stack, whether the kind behind it had 0.79 of the say or 0.3. L was 0.50 ± 0.11 for the plain average without extra bluffs, on another lab file with four kinds (`../room_safety/`). So about 0.25 is left before it can be milked, and nobody knows on paper how much of that the say uses up. **So it has to be measured:** `PLAN.md`, step 4.

## What stays as it was

- **The switch is off by default,** and an agent's name can't ask for it (a test holds that).
- **The frozen councils play the same hands as before to the last digit.** Checked at 13:34 UTC on this lab file, today's council with and without the account, 4 sessions of 300 hands at each of the three kinds of weak table: the program of last night, before any of these changes, and this one write the same rows and the same moves (trial seed 1,317,881).
