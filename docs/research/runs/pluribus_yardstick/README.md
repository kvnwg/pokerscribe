# The yardstick: a bot by Pluribus's published recipe, on our own best file

Started on 26 December 2026, 01:08 UTC. $0, free machines. Nothing here adopts a version, changes a gate or starts anything paid. ± is one standard error, wins are bb/100 (big blinds per 100 hands).

**The questions:** how much stronger is our thinking bot, and later the whole bot, than a bot that thinks by Pluribus's published recipe on the same file? And what separates that bot from the real Pluribus?

## In very plain words

- **What is Pluribus?** The first program that beat professionals at a table of six, in 2019. It can't be bought or played. Its makers published how it works, but not the program.
- **What do we do?** We build a second bot that thinks the way that paper describes, and give it **our** best book of learned play. Then our bot and that one play the same cards. Both have the same book, so what is left between them is the way of thinking.
- **It is not Pluribus.** It is a bot by its recipe. On these pages it is called **the yardstick**.
- **Why is that useful?** "Are we stronger than Pluribus?" then falls into two smaller questions. How far are we ahead of the yardstick? That one we can measure. How far is the yardstick from the real one? That one we can only estimate, from what is known.
- **Where will the yardstick be weaker than the real one?** The real one learned its book for 12,400 hours of computing, ours for about 130. It thought for about 20 seconds a hand on 28 processor cores, ours gets a few seconds on one.
- **Where may ours be ahead?** The real one never looked at who it was playing. It played strong and weak players the same way. Our bot has a council that notices weak players and takes more from them. At weak tables that is worth more than anything else we have built.
- **Where may the yardstick beat us?** In pots of three and more, and before the flop after a strange bet size. It thinks there, and our thinking bot doesn't yet. If that shows, it goes on the page like everything else.
- **What do we know now?** Nothing has been played. The first rough figure is due on 26 December at about 13:00 UTC.

## 1. Pluribus's way beside ours

The left column is from the paper and its supplement as our own pages quote them (`../phase8b/README.md`, section 0; `../../STATE_OF_THE_ART.md`). Nobody's code was read or copied.

| Pluribus's documented way | What our engine has today | What is missing for the yardstick | What it may cost or bring |
| --- | --- | --- | --- |
| **The book:** 665 million betting sequences, 413 million of them met in training, 200 card groups a round, 12,400 core hours | `big-tree`: tree `six-mwi`, 200 card groups, 1,438.5 million rounds, 2.0 hours on 64 cores, so about 130 core hours | Nothing: both bots get `big-tree` | The same for both, so it can't show in the match. It counts against us only beside the real one |
| **When it thinks:** at every decision after the flop | `full` thinks in pots of two on the flop, turn and river; in bigger pots it plays the book | Thinking in pots of three and more that gives an answer for every hand at once | In our tests bigger pots brought +0.5 ± 3.9 in the direct match of a coarse file, and +2.32 ± 1.02 on R+. On paper almost nothing among strong files, 5.8 ± 2.4 at tables of callers |
| **Before the flop:** it thinks only after a raise more than one big blind from every size it knows, with four or fewer players left. Else it reads the raise as a known one, by lot | The reading by lot, yes. Thinking, only with two players left and with tables made beforehand | Thinking with three and four left, without tables | The outside bot's whole lead over `big-tree` (1.23 ± 0.10) comes from bet sizes `big-tree` never learned, 73% of it before the flop. A part of that can be won back here |
| **Where it starts:** at the beginning of the betting round, with every hand each player can hold | The same | Nothing | |
| **How deep, two players on the flop:** to the end of the hand | Stops at the turn card, with values worked out on the spot | A flop solved to the end | Unknown. A perfect opponent wins 2.3 ± 0.1% of the pot from our way, 10.3 ± 0.7% from the book |
| **How deep, three and more on the flop:** to the turn card or right after the second raise. Turn and river to the end | The same cut exists in our solver for bigger pots | Nothing in the rule | |
| **At the cut:** every player picks one of four ways to play on: the book, or the book leaning towards folding, calling or raising (times 5) | The same four, both players pick, in pots of two; the bigger pots have it too | Nothing in the rule | Letting only the opponent pick was -11.63 ± 8.87 in our heads-up test |
| **How it solves:** by drawing cards at random, later rounds with 500 card groups made for each flop | Pots of two: every card, exactly. Bigger pots: drawing whole hands, which left most hands with too few looks (-24.0 ± 7.4 before it was repaired) | One solver that draws the cards but carries all hands of a player at once. Later rounds with the book's 200 groups | The 500 fresh groups stay missing: a small minus against the real one |
| **A bet it doesn't know:** added to the tree, and the round is thought through again. Only the hand it really holds keeps its earlier moves | Added and thought through again. All its hands keep their earlier moves | Freezing one hand only | Probably tiny: one hand in about a thousand. We measure it |
| **What it plays:** the last round of the thinking | The average of all rounds. The last one exists as a switch | The last round for the move and the average for the guess about hands, in one bot | Heads-up the last round was -6.37 ± 8.66 against the average: not told apart |
| **What it believes about others' hands:** the book before the first thinking, after that the average of its last thinking | In pots of two always the book, plus 20% "could be anything" | The guess from the last thinking | Unknown. Our own river tests lost 0.6 to 5.2 to wrong guesses |
| **Time:** 1 to 33 s a decision, about 20 s a hand, two processors with 14 cores each | About 1.3 s a decision on one core | An arm with ten times the time | The match with ten times the time shows it |
| **Learning about opponents:** none, "a fixed strategy that does not adapt" | The council | Nothing: the yardstick has no council | The council is worth +10 to +13 at weak tables, almost nothing among strong ones |

**What Pluribus won**, so that nobody mixes it with our figures: +48 with an error of 25 thousandths of a big blind a hand against five professionals (that is 4.8 ± 2.5 bb/100), and +32 ± 15 (3.2 ± 1.5 bb/100) when one professional sat with five copies of it. Those are wins over people. Ours are wins over programs. They can't be compared number against number.

## 2. The recipe we build (PIR-1.1)

`PIR-1.0` stands in `../../ROADMAP.md`, section 6. This brings it up to date. It is one seat with a name of its own, `yardstick:`.

| Part | PIR-1.1 |
| --- | --- |
| The book beneath | `big-tree` in its small form (0.99 GB, sha256 05a2ae68...), its 200 card groups, its training. The same file as beneath our bot |
| Table | Six players, 100 big blinds, no rake, stacks full again every hand |
| When it thinks | At every decision after the flop, with any number of players. Before the flop only after another player's raise more than one big blind from every size on the menu, once four or fewer are left |
| Else before the flop | The book. A strange size is read as one of its two neighbours, by the pseudo-harmonic rule, by lot |
| Start | The beginning of the betting round. Before the flop: the first moment at which such a raise has been made and four or fewer are left |
| End | Two players: flop, turn and river to the end of the hand, if our clock allows it on the flop (section 3). Three and more: the flop to the turn card or right after the second raise, turn and river to the end. Before the flop: to the flop |
| At the cut | Every player still in picks one of the four ways to play on, the same for all ends he can't tell apart. The rest is played out on drawn cards with the book, in the real chips |
| The solver | Linear CFR on drawn boards, every hand of a player carried at once. The round it starts in: every hand by itself. Later rounds: the book's 200 groups |
| Bet sizes | In pots of two the same as our `full`. In bigger pots the fixed ladder of `../phase8b/README.md`, 1.4, at most 2,000 decision points |
| A bet that isn't in the tree | Added, and the round is solved again from its start. Of its own earlier moves only those of the hand it holds are kept |
| What it plays | The last iteration |
| What it believes | Bayes' rule. The book's moves before the first solve, after that the average strategy of the round's last solve. No blind share |
| Opponents | It learns nothing about anybody |
| Clock | A fixed number of iterations, so that a match repeats digit for digit. The time is reported |

### Where it differs from the real one

| | The real Pluribus | The yardstick | Which way it pushes |
| --- | --- | --- | --- |
| 1 | 12,400 core hours of training, its own hand-picked sizes | About 130 core hours, `six-mwi` | Yardstick weaker |
| 2 | 1 to 33 s on 28 cores | A few seconds on one core; an arm with ten times that | Weaker |
| 3 | 500 card groups for later rounds, made for each flop | The book's 200 | Weaker, a little |
| 4 | After the flop its book is an average of snapshots, kept without the true average | `big-tree` keeps the true average | Slightly stronger, if anything |
| 5 | Its solver for big trees draws every player's cards | Ours draws the board and carries all hands. With three and more players it overlooks that two opponents can't hold the same card | Fewer iterations needed; a small error in bigger pots |
| 6 | The ways to play on are stored as one drawn move each | The book's true shares | Less noise |
| 7 | Stops by the clock | Stops after a fixed number of iterations | None |

## 3. What gets decided by a rule before the matches

- **The flop with two players: to the end, or to the turn card?** Both are tried on practice flops with the same time. The one that leaves less to a perfect opponent plays. The rule goes into `PLAN.md` before the flops are drawn.
- **How many iterations:** as many as fit the time our `full` takes, and ten times as many for the second arm.

## 4. The matches

The plan with its reading rule will be `PLAN.md`, written before the first counted hand.

| Row | What it asks |
| --- | --- |
| (a) Our `full` and the yardstick on the same hands, among strangers and at the open weak tables, counted at their forks (`../exam/thinker/README.md`) | Which way of thinking wins more over the plain book? |
| (b) One of ours among five yardsticks, and one yardstick among five of ours, the same cards | Who wins when they meet? |
| (c) The yardstick with ten times the time | How much of the gap is only the clock? |
| (d) Later, when council and thinking work in one bot: the whole bot beside it at the weak tables | How much does it bring that ours adapts? |

Never the held-out tables, never the sealed seeds.

## Seeds

Block 1,319,121 to 1,319,160, "pluribus-yardstick", in `docs/research/seeds.json`, registered before the first counted hand.

| Seed | What for |
| --- | --- |
| 1,319,121 | Training of the small practice file (`programs/lab.sh`) |
