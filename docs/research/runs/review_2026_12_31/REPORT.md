# The review of 31 December 2026: an honest look at our poker bot

**Asked for by the owner. Offline, $0. The best bot wasn't touched.** Five fresh readers and the manager; section 1 says how.

## 0. In plain words

**What is good.** The sums are right: two readers did them again from the raw results and got every headline to the last digit. The bot has a good playbook, it thinks on the last three streets, and against weak players it is far better than last week's.

**What isn't true enough.**

1. **"About 33 more per 100 hands against weak players" is really "at tables of weak players that we made up".** At players built from real people expect less: two of our own tests say about 14 and about 26. That is still a lot, but I told it wrong. Tonight's test settles which.
2. **It only counts when nobody comes or goes.** Whoever sits down later is never played boldly.
3. **Against strong players we test on three opponents, and two of them are our own.** We know less there than it sounds.

**The best finds**

1. **An old safety rule, done smarter.** On the last card our bot may not make moves that its book hardly ever makes. Today it first makes a plan and then crosses those moves out, and a perfect enemy can use the gaps. New: tell it the forbidden moves first, then let it plan. First look: that enemy wins about 13 less per 100 hands on that card, and we lose nothing. The proper test plays tonight.
2. **An idea that failed on 25 December deserves another chance.** A second playbook, trained only to beat weak players. It failed because the bot's lock hardly ever let it play. That lock has changed. The test is running.
3. **Somebody who reads our public code could steer our bot.** A raise of an odd size is read by a coin toss, and the coin can be looked up. A player with such a chart won 7 to 14 more per 100 hands from five copies of our playbook. From the real bot, which sits alone and thinks, probably much less; that isn't measured yet. Nobody has done it to us, but no test of ours could have seen it. The mend for the coin is built.
4. **Our lock against cheats shuts out odd players too.** Against players that none of our models resembles, the bold play stays shut in 4 of 10 hands. Our exams never look there. Being measured.
5. **We pay for certainty that nobody needs.** Nearly every question in our last big tests was settled after a quarter of the hands. Stopping then would save up to 64% of the time.

**What it costs from here:** about $9 to $14, each piece asked for first. **When:** about January 12, or 15 to 20 if something needs a second try.

## 1. What was reviewed, and how

**Asked for by the owner on 31 December 2026,** as an offline review. Nothing was bought, the best bot wasn't touched, no sealed or held-out player was opened.

- **Five fresh readers** worked side by side, each with one field: the evidence, the speed of research, the thinking and the playbooks, the reading of other players, and attacks on our own bot. They got the repository and the raw rows, not my opinion, and wrote what they checked and how.
- **I did** the papers, the rejected ideas, an own count of the evening's course, the council's dice, and one new test. I opened the page or the line of code behind every main claim of theirs, and ran their programs again where a figure carries weight.
- **The state reviewed:** main at 8bbd7b145, my branch at 026c798b7. Today's best bot is `next` (`runs/exam/told/FROZEN_NEXT.md`): the playbook `five` with its mend, thinking on the flop, turn and river, and the council that is told that it sits alone and plans ahead.

**How to read a claim here**

| Word | Means |
| --- | --- |
| **shown** | recomputed from raw rows, or read in the code at the line given |
| **hint** | a first look on few hands; its proper test is named |
| **guess** | fits what we know, nobody has checked it |

**Units:** bb/100 is big blinds won per 100 hands. After ± stands one standard error; two of them are about 95%. "Lab" is the small practice playbook, "real" the bot's own. "Real people" are players built from single nameless people in a public collection of hands from July 2009 (called `folk` in the code).

## 2. Honest assessment of the architecture

**In one sentence:** a good playbook, a sound way of thinking on top of it, and a strong but home-made set of habits against weak players; the parts are better than the evidence for them.

| Part of today's best bot (`next`) | What is shown | What isn't |
| --- | --- | --- |
| **The playbook** (`five`, 5.5 billion places, trained for about $3.50) | +1.56 ± 0.13 over the playbook before it among strong files (`runs/exam/fourth/RESULTS.md`). Cheap, repeatable, checked for holes (BR6) | Finer card groups and four times the practice add nothing once the bot thinks (-0.01 ± 0.19, `runs/exam/thinker/RESULTS_FOUR.md`). Its worst mistakes are no longer in the groups |
| **The thinking** on the flop, turn and river, two players in | +4.06 ± 0.15 among strong files, +1.33 ± 0.33 at weak tables over the same bot without it (`runs/exam/thinker/FROZEN_EVERY_STREET.md`) | It is unsafe re-solving, and an old rule after it ("the brake") makes our river easy to attack for somebody who knows us; a mend was found tonight (3.3) |
| **The council** (532 invented, learned, copied and hand-written players; moves are tried out against those who fit best) | The largest gains of the project: B +21.7 ± 0.8 at the exam's weak tables, `next` another +33.3 ± 1.7 (`runs/exam/braver/RESULTS.md`, `runs/exam/told/RESULTS.md`) | At players made of real people half to three quarters of that arrives; our own tests don't agree yet (3.1). It wins by simulation against models of the exam's makers |
| **The locks** (when the council may play) | Level among strong files, because the bot hardly moves differently there (1.9, 0.6 and 0.4 of 100 hands). Of the cheats we built most take nothing; the disguised strong one stands **right on the owner's line** (4.8 per 100 hands, 5 allowed), and one wild one would be over it if his costume were free (9.1 ± 2.6) (`runs/council/alone/told_cheat/fits/README.md`, `runs/council/alone/told_cheat/dice/README.md`) | About ten separate dials, each set by its own small test. Nobody has a single figure for how much they let through together |
| **Leaning** (believing, half of the time, that a stranger plays like one of five books) | +1.61 ± 0.22 in whole evenings against strong players (`runs/strong_map/panel/RESULTS.md`), the best new idea against strong players since the thinking | Developed on the same three strangers that sit in the exam |

**What is really good, and rare for a project of this size:** the rule is written before the hands; one look; the same cards for both bots; raw rows kept; wrong turns written down; everything offline and nearly free. Two readers recomputed the headline figures of the last exams from the raw rows and got every one to the last digit.

**What is wrong with the design, in the order of weight**

1. **The bot against weak players is a second bot, bolted on.** The playbook learns against copies of itself, the thinking solves against a balanced opponent, and the council then overrules both, move by move, from sampled play-outs. None of the three knows what the other two will do later in the hand. Planning ahead (+31.6 ± 1.4) was so large precisely because it mended a part of that.
2. **Open or shut.** Against each player the council is either fully on or fully off. The theory of this (restricted Nash answers, 2007, and this summer's CS-RNR paper) says that the middle of the dial is by far the best place: in a small game half trust brings 46% of the gain for 6% of the risk. Leaning works for just that reason. The council has no such middle.
3. **Everything against weak players rests on two sources:** our own imagination, and one public collection of hands from July 2009.
4. **Safety is a pile of thresholds,** not one budget. Each new form needs each lock measured again.
5. **Our own older plan was better than what we built.** Phase 10 (`runs/phase10/README.md`, 1.4) describes one mind with a dial for trust, a safety budget and a check for players who change. The council of play-outs was quicker to build and won at once, so nobody went back. Both halves of the old plan exist today, and they have never been joined (I6).

## 3. What we found (demonstrated unless it says otherwise)

"Demonstrated" means: recomputed from raw rows, or read in the code at the line given. One standard error stands after the ±. bb/100 = big blinds per 100 hands.

### 3.1 A good part of the lead over weak players belongs to our own made-up players

The exam's weak tables are three makers of players: `formula`, `amateur`, `learned`. The council holds a relative of each of them. The **real people** (`folk`) are players made of single real persons. They come from another poker site than the hands the council's own learned models were made of, though from the same month, July 2009 (`engine/crates/folk/data/README.md`, `engine/crates/council/data/README.md`). They have no vote in the exam.

| Step | At the exam's three | At real people | What arrives |
| --- | ---: | ---: | ---: |
| 25 Dec, first council on `big-tree` | +12.8 ± 0.5 | +17.6 ± 1.2 | all of it |
| 30 Dec, B, adopted | +21.7 ± 0.8 | +10.1 ± 2.1 (sealed people) | half |
| 30 Dec, A, not adopted | +31.7 ± 0.9 | +6.3 ± 2.2 (sealed people) | a fifth |
| 31 Dec, the plan inside `next`, adopted: priced move by move * | +31.6 ± 1.4 | +14.3 ± 1.6 | half |
| the same plan, an older test in whole evenings and chips, without today's lock | +35.4 ± 2.7 | +26.2 ± 5.8 | three quarters |
| 31 Dec, "a little less careful" (`margin=0.7`) * | +7.6 ± 0.6 | -0.1 ± 0.7 | nothing |
| 31 Dec, both dice words, in tonight's exam * | +12.1 ± 1.1 | +2.9 ± 1.1 | a quarter |

Sources: `runs/exam/after/RESULTS.md`, `runs/council/sealed/README.md`, `runs/council/rest/MORE_DICE_REAL.md`, `runs/exam/told/PLANNING.md`.

**\* A fault found tonight while this was written:** the ruler behind these three rows (`runs/council/rest/more_planning/more_price.rs`) asks the real people as if every hand were the first of their evening, but they have moods. The exam's three kinds have none, so their figures stand. The three figures at real people are being worked out again.

- **The part that arrives has shrunk with nearly every step.** That is what fitting an exam looks like. How far it has shrunk isn't settled: for the plan two of our own tests say half and three quarters. Tonight's test plays the whole bot there in chips (E1). Some of it is honest: real people give less away than our inventions (somebody who knows them all wins +81 ± 12 there, +636 ± 16 at the exam's three; `runs/council/rest/PLANNING.md`).
- **The exam ranked the brave council A above the careful B; real people ranked them the other way round.**
- **Our own page had warned of it.** `runs/council/rest/README.md`, 30 December: "[Caution] costs at the exam's three and it is right at the folk, who are made of real people. Whoever takes it away wins the exam and loses among people." A day later I let a form with less caution (`margin=0.7`) into tonight's exam. It loses nothing among real people, but it wins nothing there either.
- **Seen as three makers instead of thousands of evenings,** the +33.3 ± 1.7 is **+33 ± 7.5**, and with 95% certainty anything between 1 and 66. More evenings can't help. Six makers instead of three would cut that range from ± 32 to ± 14.
- `next` as a whole has never sat among the real people, nor beside the old rule bot B0. Both are planned for tonight (E1).

### 3.2 The headline is for evenings of 300 hands in which nobody leaves

- **Whoever sits down later is a stranger for good.** For everybody who comes after our own first hand the council's new door stays shut, and it plans nothing against him for 30 hands (`engine/crates/council/src/agent.rs`, 482-490, 505-526, 942, 1204, 1723). There `next` is the older bot. No test had anybody leave. How much of the +13.7 at mixed tables is left at a normal table is unknown; the test is planned (I4).
- **How fast it opens up** (my own count from the rows of the real file, decisions open to the council per 100 hands, by blocks of 30 hands):

| Kind | 1-30 | 31-60 | 61-90 | 91-120 | later |
| --- | ---: | ---: | ---: | ---: | ---: |
| formula | 51 | 150 | 193 | 205 | about 205 |
| amateur | 54 | 140 | 172 | 196 | about 200 |
| learned | 17 | 56 | 101 | 141 | about 175 |
| folk | 58 | 135 | 155 | 177 | about 180 |

  In an evening of 300 hands the start costs about a tenth of the openness (a quarter at `learned`). In a sitting of 100 hands the bot is open only 36 to 69% as often as later.
- **It is the lock that is slow, not the learning.** Without caution the council won as much in hands 1 to 30 (+108 ± 18) as in hands 101 to 300 (+104 ± 7) (`runs/council/room/README.md`, an older council).

### 3.3 An old rule in the thinking opens our river (a strong hint, being tested)

The thinking may not make a move that the playbook makes less than once in a hundred times (`known=0.01`, "the brake"). It came in on 26 and 27 December because without it the bot lost 0.9 to 2.1 among strangers. The price was known and never paid back: an enemy who knows our whole bot wins 22.6 ± 1.7 more on the river because of it (measured on the playbook before today's, `runs/anchored/README.md`).

Since then the bot has learned to lean, which mends the same weakness (a wrong guess of the other's cards) at its root. **Every newer part was measured under the brake only.** The word that takes it off for leaning (`lean-known=0`) stood in the code, unplayed. The reader's first look, 1,250 hands, five copies of our own file around us:

| On the river, more than today's | The enemy who knows all wins | We win |
| --- | ---: | ---: |
| leaning 0.5, with the brake (tonight's exam) | +1.8 ± 0.8 | +3.6 ± 0.9 |
| **leaning 0.5, without the brake** | **-15.2 ± 3.9** | **+6.4 ± 1.5** |
| no leaning, no brake | -19.5 ± 4.2 | +0.1 ± 0.3 |

**It says little yet about strangers,** and strangers are the reason why the brake exists. On 750 hands at a stranger's table the bot without the brake won 2.9 ± 2.3 less from him (and the enemy 12.9 ± 2.8 less). The proper test, 60,000 hands at three strangers' tables, was committed with its rule before the first hand (`runs/lean_on_several/BRAKE.md`) and is being played.

**A better cure than taking it off (new, found in this review): put the brake inside the solve.** Today the thinking makes a whole plan, bluffs included, and then the rare moves are crossed out of it. What is left no longer fits together, and that is what the enemy lives from. If a hand's rare moves don't exist while the plan is made, the rest is worked out around their absence. Without leaning that can't be more open than today's way, but for the solve's own error; with leaning it has to be measured.

| On the river, brake inside less brake after | The enemy who knows all wins | We win |
| --- | ---: | ---: |
| among copies (1,750 hands), today's thinking | **-12.7 ± 2.5** | -0.9 ± 0.3 |
| among copies, leaning 0.5 | **-13.8 ± 2.8** | -0.03 ± 0.19 |
| at a stranger's table (750 hands), today's thinking | **-12.5 ± 2.1** | +0.8 ± 1.2 |
| at a stranger's table, leaning 0.5 | **-12.8 ± 2.3** | +0.4 ± 1.0 |

I wrote the reader's trial anew with tests (`inside=river`, off unless named), and its counted test on the same 60,000 hands is written down (`runs/lean_on_several/INSIDE.md`); it starts when tonight's exam gives its machines back.

### 3.4 Against strong players we know little, and what we know rests on three opponents

- Two of the three strangers are our own trainer's files, one is an outside bot with its thinking off. The same three sit in development and in the exam. No strong file was ever kept back.
- "Level among strong files" describes the lock: there the two bots move differently in 1.9, 0.6 and 0.4 of 100 hands.
- Cheap tests don't foretell anything at strong tables: of 12 lab results only 5 kept their sign on the real file (3 turned round); of 8 results "one decision at a time" only 2 lasted in whole evenings. **Where the same opponent sat in both tests, 7 of 9 signs held; where another one sat there, 1 of 8.** So a gain at one stranger is a gain at that stranger.
- **Where the losses sit** (lab and real file, several pages): what we believe the other one holds and will do in pots of two after the flop is by far the largest item (told the outside bot's true chances we would win +5.7 ± 0.9 more: flop 1.1, turn 2.5, river 2.1). Three or more in and play before the flop come next. Bet sizes, card groups, practice time and the exactness of the solve are nearly used up.

### 3.5 The council's own sums are too rosy, and it can't know by how much

- It picks the best plan and the best move with the same dice that then pay them. I replayed 16,241 stored moves of an older council (`runs/council/huge_bets/rows-again.tgz`): before the flop a move promised 2.70 blinds, 1.60 when asked again with fresh dice, and really won 0.63; after the flop 5.23, 4.77 and 2.42.
- **So the larger error isn't the dice but the players in its head: about half of the promise never arrives.** Dropping the moves that show no gain when asked again would bring nothing (they won +0.13 ± 0.15 and +0.62 ± 0.49 each).
- One promised blind is worth 0.95 at one kind and 0.13 at another (`runs/council/judge/README.md`), and nothing tells the bot at which kind of table it sits.

### 3.6 The research pays for certainty it doesn't use

- **In the last two exams nearly every question was settled at a quarter of the hands.** I recounted the hours of the last one from its rows: 482 core hours, 275 of them (57%) at the five-weak tables, whose only task was a veto that ended 9 to 13 errors away from its line.
- Our own rules have allowed reading in four looks since 3 December (`runs/sequential/README.md`). No exam has used it. Replayed, the last exam would have needed 99 hours less by today's rules, and 308 of 482 less if the limits could be read that way too.
- The lab step is a detour for the council: a lab evening costs as much as a real one (the play-outs cost the time, not the file), and the lab's yes came true in 17 of 18 cases.
- Noise was forecast from 4 to 8 practice evenings and was wrong by 1.5 to 4 times. The test of thinking with three in had one chance in seven of saying yes to a true effect: 105 core hours that couldn't answer.

### 3.7 What the council knows, it knows before the first hand (lab)

A new ruler without any dice: at every decision after the flop against one opponent, each model picks the best bet, and the true player's own book says exactly what that bet is worth as if it were the last one ("the one-bet game", `readers/council.md`).

- **300 hands of watching are worth +2 to +13 there, out of 69 to 139 that somebody wins who knows the player by heart.** Nearly everything comes from the library of models, almost nothing from the notes. After the flop there is little to learn from: 33 to 91 answers to a bet in 300 hands, and nobody sees the cards that were folded.
- **After the flop the notes turn the wrong knob.** They make the worst hands fold first. At `formula` the forecast for bad hands goes from right (66, true 66) to wrong (78), and for good hands it hardly moves (13 to 15, true 68).
- **What is missing is his answer to our bet:** half to three quarters of it is how often he folds, calls and raises, the rest **with which hands he calls** (half of it at real people). Guessing his cards from what he did before is fine (0 to 1.4).
- **Our old measure for a good player model is a coin toss.** We screened models by how well they foretell moves ("bits"). Where played evenings clearly say which of two kinds of model wins more, the bits agree in 7 of 15 cases, the one-bet game in 14 of 15. I counted that again from the printed tables.
- **532 models are really four opinions.** Facing a bet after the flop the four kinds disagree in 32 to 40 of 100 moves (two of them only in 16), the models inside three of the four kinds only in 7 to 10. The 200 "amateurs" know two answers to a bet, the 16 learned types are 7 players. More models of the same sort won't help; one kind that is right will.
- **At the exam's kinds the notes learn the crowd, not the person.** Swap in the notes of somebody else of the same crowd: at the exam's three kinds that is better than a blank page (by 0.03 to 0.12 bits after 100 hands), at real people it is worse than a blank page for more than 100 hands. So the exam can't show what it costs when a player changes, and it flatters whatever learns a crowd.

### 3.8 The lock against cheats shuts out the oddest players, and no exam sees it

The lock `fits=10:0.2` closes the bold play against anybody whom no weak kind explains well. How often it does that in hands in which the notes call him unlike us (`runs/council/alone/told_cheat/upper/README.md`, 36-43 and 76-80):

| | Exam's three kinds | Real people | `gut`, written blind | Our own file |
| --- | ---: | ---: | ---: | ---: |
| Today's lock (10 + 0.2) | 0, 3, 2% | 15% | **41%** | 1% |
| The tighter one (10 + 0.1) | 0, 11, 10% | 27% | **50%** | 9% |

At mixed tables real people bring +14.8 ± 4.7 without a lock, +8.5 ± 3.7 with today's and +4.8 ± 3.4 with the tighter one; the exam's three lose nothing (0.1). **So the lock costs most against the very players the bot should generalize to, and the exam looks only where it is free.** The page says itself that `gut` was never played there. The bot's planning ahead has a lock of its own by the same count, and there more is at stake: without any lock the plan was worth +62.5 ± 13.0 at five `gut` (`runs/exam/told/PLANNING.md`, 21). What the locks leave of that: unknown, being played (E7). Where five weak ones sit together the lock costs real people nothing, because an older door is open anyway.

### 3.9 Real strong players aren't taken for weak ones more often than before (run for this review)

The bot got bolder three times in a week. Does it now fall upon real strong players too? Today's bot sat behind every chair of Pluribus's 10,000 public hands with five professionals each (as in `runs/real_strong/README.md`; nothing learns from these hands). The lines were written first.

| Cards seen as they were turned up | Council of 26 December | Today's bot |
| --- | ---: | ---: |
| Bold play open against Pluribus | 4.3 ± 1.1% of the hands | **2.8 ± 0.9%** |
| Bold play open against the five professionals | 7.5% | **5.4 ± 0.8%** |
| Chance of another move than its book's, all decisions | 0.25 ± 0.03% (1 in 400) | **0.52 ± 0.08% (1 in 190)** |

If every showdown is seen, 4.3%, 6.7% and 0.72 ± 0.13%. A warning was due over 15% or 1%, "no warning" under 0.5%: it lies just over the lower line. It is open less often and then moves more often. What that costs in chips these hands can't say.

**Tonight's braver form** (`deals=2&margin=0.7`, asked the same, read once on 1 January 2027 at 00:27 UTC): open in the very same hands (2.8 ± 0.9% and 5.4 ± 0.8%), for the notes and locks are the same; the chance of another move is 0.62 ± 0.10%, with every showdown seen 0.89 ± 0.17%. Under the 1% of the warning, and a little more than today's.

### 3.10 Our bot reads odd raises by a coin that anybody can look up (new, played for this review)

A raise that isn't in the playbook is read as one of its two neighbours, by a draw. The draw is there so that nobody can choose how he is read. But it is worked out from a fixed number in the public code and from the moves so far (`engine/crates/blueprint/src/table_play.rs`, 472 and `fn draw`), so whoever runs our code knows the answer for every chip amount. Checked by me on the real playbook: somebody opens to 2.5 blinds and is raised.

| Raised to | Read as | The opener folds |
| ---: | ---: | ---: |
| 7.50 | 7.50 | 43.5% |
| **7.60** | 10.63 | **66.7%** |
| 10.53 | 7.50 | 43.5% |
| **11.26** | 15.50 | **82.3%** |

The reader made a chart of such amounts, fixed it, and let a player use it among five of ours before the flop, where our best bot plays exactly this playbook (its council, asked by itself, changed no move in 21,228 hands with him). What he wins more than our own playbook in the same chair, on the same cards:

| He raises with hands that he would have folded | Hands | More, per 100 hands |
| --- | ---: | ---: |
| to the amounts of the chart | 1,102,903 | **+6.7 ± 0.6** |
| to amounts at most 0.4 blinds beside them | 1,069,373 | **-5.1 ± 0.7** |
| to the chart's amounts, and by the smallest step allowed when he is raised again | 608,197 | **+14.0 ± 1.0** |

The last line is a second gap: as a fifth raise the playbook knows only "all in", and it takes the smallest one for that. It then folds 48% and calls 52% for the wrong price.

**How much of this meets our best bot?** Less, and how much isn't known. It sits alone, so about a fifth of what five of ours lose (my reckoning, not played). After the flop it thinks, and the playbook in this test doesn't; what is certain without any play after the flop is +1.7 against five. On the river, against the thinking bot, looking the coin up is worth +0.6 ± 0.1 more (118 rivers, one decision). Nobody has done this to us. But the code is public, and **no check of ours could have seen it:** BR6 and both attackers are judged by what they win *more than from the old file R+*, and R+ has the same coin and the same gap.

**It also touches our tests:** the coin has no hand number in it, so a foreign bet size is read the same way in every deal, also on "fresh deals". Between two bots on one playbook that cancels out. Between two playbooks it doesn't, and no ± on our pages holds it. The reader looked for it with eight sizes one hundredth of a blind apart, on the same 260,318 hands: no difference found, at most about half a blind per 100 hands. So no old result has to be read again.

**The mend for the coin is built** and comes with this report: `coin-NUMBER` among the words of `read=` gives the draw a private number (off unless named, with a test; without the word every reading stays as it was). The app then picks a new number for each session. The second gap still needs its mend: never fold to a fifth raise more often than its price allows. Both are played against the same chart before any bot of ours gets them (section 11).

## 4. The ten most important limits today

In the order of what they cost, as far as anybody knows. "Known" = the size was measured. None of the sizes can simply be won back.

| | Limit | What is known about its size | Mended by |
| --- | --- | --- | --- |
| **L1** | **Against strong players we guess wrongly what they hold and what they'll do,** in pots of two after the flop | Told the outside bot's true chances, we would win +5.7 ± 0.9 more there (one opponent, one move at a time). Leaning wins back about 1.6 in whole evenings | I1, I2 |
| **L2** | **Our weak players are our own inventions.** The council fits its examiners | Half to three quarters of the last two big steps arrives at real people, of the newest perhaps a quarter (3.1) | I3, I7, E1 |
| **L3** | **The brake:** somebody who knows us can plan on moves that we never make | 22.6 ± 1.7 on the river for an enemy who knows everything (no real one has been seen) | I1 |
| **L4** | **The council is a light switch.** Fully on or fully off for each player, no middle | A restricted answer earned 6 times as much as an open-or-shut gate for the same risk, in a small game (arXiv 2607.28520). For us: unknown | I3, I6 |
| **L5** | **Three heads that don't talk.** The playbook, the thinking and the council each plan as if the others weren't there. The council's own later moves aren't in the thinking's picture of us (`engine/crates/search/src/over.rs`, 754-790) | Planning ahead mended a part of it and won +31.6 ± 1.4 at the exam's weak tables. The rest: unknown | I3, I6 |
| **L6** | **Newcomers and short visits.** Whoever sits down after us is never played boldly; everybody else only after 60 to 90 hands | A tenth of an evening's openness. For newcomers unknown, at most the whole +13.7 of mixed tables | I4 |
| **L7** | **The council believes its models too much, and by a different amount at each table** | A promised blind is worth 0.95 at one kind, 0.13 at another; about half of all promises never arrive (3.5) | I5, I7 |
| **L8** | **One playbook for one stack size.** Ours is made for 100 blinds | Lab: 3.6 ± 0.8 lost among strangers at 50 blinds, 5.8 ± 2.3 at 200. Of recorded real seats 37% had about 100 blinds, 36% had 71 or fewer, 13% more than 141 | I8 |
| **L9** | **Nobody in our tests changes, and the bot never forgets.** Hand 1 counts like hand 300 | Unknown for today's bot. The only test is from 23 December, with the timid council of that time (it still gained, `runs/council_full_size/RESULTS.md`). If other players of the same sort sit down, the old notes cost about 3 per 100 hands (3.3 ± 1.8, lab). A weak player who turns strong: unknown, and the bigger risk | I10 |
| **L10** | **Safety by ten small locks,** each tested alone against cheats that we wrote ourselves | The disguised cheat keeps 3 to 8 per 100 hands (the owner's line is 5). The one who saves up trust kept +0.7 ± 1.3 at the first of three tables (tonight, `runs/council/alone/told_cheat/saver/README.md` on claude/one-bot-1). A reader of our public code found a new way in within one evening (3.10). What a cheat finds that learns by itself: unknown. The price of the locks at odd players was never played (3.8) | I6, E4, E7, E8 |

## 5. The ten improvements with the most promise

Each one with its idea, what speaks for it, the test, the line for yes and no, the cost and how sure I am. "Unknown" stands where no figure exists; then the test is there to find it. Costs are core hours of our free machines (about 1,600 a day), $0 unless it says otherwise.

### I1. Mend the brake: hold rare moves back before the thinking, not after it
- **Idea (new):** the thinking makes its plan knowing which moves it may not make, instead of having them crossed out afterwards (3.3). Two rougher ways beside it: no brake at all where the bot leans, or a brake for bets and raises alone.
- **For it (hint):** a perfect enemy wins about 13 less, from today's thinking and from the leaning one, among copies and at a stranger's table (3.3, errors 2 to 3). What we win ourselves didn't change when leaning (-0.03 ± 0.19 among copies, +0.4 ± 1.0 at the stranger's). In a made-up river 92 to 96% of the hole closes. **Against it:** one stranger and 55 rivers are few. Without leaning it cost 0.9 ± 0.3 among copies.
- **Test:** `runs/lean_on_several/BRAKE.md` (the rough ways, running) and `INSIDE.md` (the new way, same 60,000 hands, tonight). Then the weak kinds and whole evenings.
- **Yes** if the enemy wins at least 5 less (3 errors) and we lose nothing (win less two errors above -0.3; no table clearly 0.5 behind). **No** if we clearly lose 0.3, or the enemy wins hardly less.
- **Cost:** 24 and 24 for the river, 60 to 80 for whole evenings. The flop and the turn need the same change in their own solver: a day. **Difficulty:** easy on the river (built), medium before it. **Benefit:** safety: about 10 less for the perfect enemy on the river; strength: unknown, probably between -0.3 and +0.3 by itself. It may set free what the brake holds back (leaning at 0.75, more bet sizes). **How sure:** seven in ten.

### I2. Lean on the books that this player resembles, on every street
- **Idea:** today's leaning gives five books the same say. After 100 hands the bot knows whose book fits a player better.
- **For it (shown):** four helper books beat leaning on our own book alone by 0.62 ± 0.22 in whole evenings. Told the outside bot's true chances we would win 5.7 ± 0.9 there; leaning brings about 1.4 of that. A coarse book among them helps. This summer's paper on strategy libraries says that few hands are enough if the library covers him.
- **Against it:** in the lab two sister books could be told apart only after about 176 hands, and the wrong sister wins only +5.4 where the right one wins +18.8.
- **Test:** `runs/strong_map/WHOM.md` (one decision at a time, running), then whole evenings with the six new books of tonight's library, **first as strangers nobody has met, only then as helpers**.
- **Yes** if it is 2.5 errors ahead of "all alike" at the three tables together and nowhere 2 behind. **No** otherwise; no second try with the same books.
- **Looked at and put off:** leaning by one coin a round (he is one of the books for the whole round, or he is free) instead of a coin at every decision, as today. By theory the better form when the books are known exactly; in a made-up river it won only about a tenth of what leaning wins.
- **Cost:** 35, then 80. **Difficulty:** medium. **Benefit:** unknown; the ceiling at the outside bot is about 4. **How sure:** three in ten.

### I3. The answer book: a playbook trained against weak players, used only when the council is open
- **Idea:** let the training itself find the best play against weak people, with every later decision in view, instead of trying single moves out by dice.
- **For it (shown, small files):** books practised with 10 to 20% weak seats won 6 to 33 more at weak tables than their sister without. They failed on 25 December because the lock of that time hardly let them play (section 8). Practice with half the seats weak, or nearly all of them, was never tried.
- **Against it:** it learns our made-up players by heart. So only tables whose makers it never practised with count.
- **Test (running in the lab):** `runs/council/answer_book/README.md` on claude/bold-rented-1: seven books of 20 minutes, honest tables only.
- **Yes** if behind the council, plan included, it wins at least 5 more by 2.5 errors, is behind nowhere, and is ahead at real people and the blind kind together. **No** if without the plan less than 2 is left for both strengths.
- **Cost:** about 40, later one full training (about $3.50 and an hour, asked for first). **Difficulty:** medium. **Benefit:** unknown. **How sure:** four in ten. The better form, one book for "he follows the weak ones with chance p" and a second set of numbers for the free opponent, is a bigger job (memory +33%) and comes after a yes.

### I4. Newcomers, and a faster start
- **Idea:** give whoever sits down later the same credit after 30 hands that the others get. And start an evening with what earlier evenings taught (simulated players only; notes on real people stay forbidden until the authorization record allows them).
- **For it (shown):** newcomers never get the bold play today; the first 60 to 90 hands are played half shut.
- **Against it (reckoned, not played):** somebody strong who knows us, takes all he can and comes back under a new name could win about 12 per 100 of his hands from the cure; 5 were allowed so far. The older door has the same weakness today: every new name gets its credit there again. Both are being played.
- **Test:** the plan stands (`runs/council/latecomers/`): how much of the lead at mixed tables is left when people come and go, then the cure and this cheat.
- **Yes** if the cure brings back at least half of what is lost (2.5 errors). What its cheat may take is the owner's to say. **Cost:** 140. **Difficulty:** easy. **Benefit:** at most the 13.7 of mixed tables; about a tenth of an evening for the faster start. **How sure:** seven in ten that the cure wins, four in ten that it is safe enough.

### I5. Take the luck out of the council's dice
- **Idea (new):** to judge a move the council plays it out on 24, then 72 sampled deals a kind of player (`engine/crates/council/src/playout.rs`, 28-37, 155). For each of these deals it also knows, for free, what the move would bring if it were the last bet; and that same figure can be worked out **exactly** over all hands and all players in 5 to 8 thousandths of a second. So subtract the lucky part of each deal and put the exact figure back. The answer stays right on average, and the noise shrinks.
- **For it (shown, lab):** in the one-bet game an exact sum wins 8.4 ± 1.4 more than today's dice at the exam's three kinds and 3.5 ± 1.7 more at real people; against tonight's form (twice the dice, less care) still 4.9 ± 1.2, but only +0.6 ± 1.1 at real people.
- **What I got wrong:** my own idea was to replace the dice by exact sums on the river. That is where the dice matter least (0.4 of the 4.9); six tenths lie on the flop, where no exact sum exists because the hand goes on.
- **Test:** 500 saved spots with 96 and 2,000 deals, with and without the subtraction. Then the usual evenings.
- **Yes** to going on if the error of a gain falls by 30% or more (worth twice the deals). **No** under 15%.
- **Goes with it:** two bans came in against cheats: no extra bluffs, and another bet size only where all four kinds agree. In the one-bet game with exact chances they cost 31 ± 4 at `formula`, 25 ± 3 at `learned`, 11 ± 5 at `amateur` and 3 ± 2 at real people. The better the council counts, the more they cost, so their price has to be asked again after this step. **A free first piece, found tonight:** where all four must agree, each kind's own error is taken off its own figure and the worst of the four counts (`fixed.rs`, 931), so luck gets four chances to stop a good move. Not taking it off there won, in the one-bet game, +2.6 ± 0.5 at the exam's three kinds and +1.2 ± 0.4 at real people on top of tonight's form; **repeated on unused evenings +2.0 ± 0.3 and +1.8 ± 0.5** (rule written before: at least +1.5 with 2.5 errors). It costs no time. Its price is safety: another size is the cheat's favourite move (7.2 ± 2.5 with the agreement of all four, 15.8 ± 3.8 without, `runs/council/worth_price/ALONE.md`), so it goes nowhere before the cheats have been played against it.
- **Cost:** half a day, 2 core hours, then 30. **Difficulty:** medium. **Benefit:** a few points at the exam's kinds, little at real people. **How sure:** five in ten.

### I6. One head instead of three: join the two halves that we already have
- **Idea (not new, and that is the point):** our own plan of 1 December had it (`runs/phase10/README.md`, 1.4; later step L3 of the roadmap, paused on 23 December): inside every solve the other one plays like our model of him with chance p, and as badly for us as he can otherwise; p grows with the evidence; a budget says how much we may risk. The council with its play-outs was built instead because it was quicker. **Since this week both halves exist:** the leaning in the thinking (`engine/crates/search/src/lean.rs`) takes any "book", and the council holds models that fit this very player. Nobody has put them together.
- **What it would mend:** open or shut (L4), three heads that don't talk (L5), ten locks (L10).
- **For it:** the theory puts the best trade in the middle of the dial; leaning works. **Against it:** on 26 December the thinking was lent the council's guess of the **cards**, and that brought only +0.41 ± 0.06 (`runs/council_river/README.md`). His **play** was never lent.
- **Test:** saved rivers of weak tables, worked out over all hands: today's council, and leaning at 0.5, 0.75 and 0.9 on its models; each against the true player and against the perfect enemy. A table of eight figures decides.
- **Yes** if one share wins as much as today's council at weak tables (at most 0.5 behind) while the perfect enemy wins at least 5 less. **No** if every share is dominated.
- **Cost:** three days, 40 core hours. **Difficulty:** hard. **Benefit:** unknown. **How sure:** three in ten, but it is the step that would make the design whole.

### I7. Tell the council how many are still in, and ask apart how somebody answers a raise
- **Idea (new here):** two of the council's four kinds of player model, the invented ones and the amateurs, **don't know how many people are in the hand** (`engine/crates/council/src/spot.rs`, 36-46: the number isn't among their facts). And the notes keep one number for "stays in against a bet", whether it's a first bet or a raise of his own.
- **For it (shown, lab):** facing a bet with two or more others in, real people fold 62 of 100; those two kinds expect 10 and 16 fewer, at `learned` even 24 and 36 fewer. 38 of 100 decisions after the flop at real people's tables are of this sort. His answer to a raise of his own bet is still 14 of 100 off after 300 hands at two of the exam's kinds: the notes never move it.
- **Test:** three more corrections ("against a bet with two or more others in", by street), first in the lab's forecast (1 core hour), then 64 evenings a kind.
- **Yes** at +3 or more by 2.5 errors at `learned` and real people together, and no loss of 2 errors elsewhere. **No** under +1.
- **Cost:** 5, half a day. **Difficulty:** easy. **Benefit:** unknown (better forecasts have failed to pay before, see section 8). **How sure:** four in ten.

### I8. A second playbook for short and deep stacks, used only while the council is shut
- **Idea:** the book for 50 blinds failed today, but not as a book. It is ahead among strangers (+1.53 ± 0.56) and over the weak tables together (+1.79 ± 0.68). It fails at one weak kind, because the council's play on top of it was built for the old book. So: new book while the council is shut, old book when it opens.
- **For it (shown):** our one book loses 3.6 ± 0.8 at 50 blinds and 5.8 ± 2.3 at 200 among strangers in the lab. More than a third of recorded real seats were that short.
- **Test:** one word for the shelf (leaning has the same one, `lean-when=shut`), then the same look as today's (`runs/stack_sizes/exam_50/`).
- **Yes** if it is ahead among strangers by 2.5 errors and at no weak kind 2 behind. **No** otherwise; then one book stays for good.
- **Cost:** a day, 20 core hours. For 200 blinds a new training (about $4, asked for first). **Difficulty:** easy. **Benefit:** 1 to 3 at tables with other stacks, nothing at 100. **How sure:** five in ten.

### I9. Let the flop's prices come from several books too (weaker)
- **Idea:** on the flop and the turn the thinking stops early and reads off what the rest of the hand is worth. Those prices come from our own book alone, even when the thinking leans on five.
- **For it (guess):** the flop holds 1.1 of the 5.7 that wrong guesses cost at the outside bot. The cut-off itself costs 1 to 2% of the pot.
- **Test:** parked since Christmas ("leaf tables from several files"). First the free half: how different are the five books' prices at the same flops? If they differ by less than 1% of the pot, drop it.
- **Yes** to building if the difference is over 2% of the pot in a tenth of the flops. **Cost:** 5, then 60. **Difficulty:** medium. **Benefit:** unknown. **How sure:** two in ten.

### I10. Forget, and notice when somebody changes (weaker)
- **Idea:** give old hands less weight, and start a player's notes anew when his play no longer fits them.
- **For it:** nothing in the bot forgets (`notes.rs`, `account.rs`: every hand counts alike). By our own pages the bold play stays open for another 100 to 200 hands after a weak player turns strong (guess, not played). That is the bigger risk, because then the council itself is wrong, not only its notes.
- **What we know (lab, one-bet game, played for this review):** if all five players are replaced by others **of the same sort,** the old notes cost 3.3 ± 1.8 after 30 hands and 2.9 ± 1.5 after 100, of about 60 that the council wins there. Notes that fade by half in 100 hands do better than that by 3.2 ± 1.3 and 2.1 ± 1.0. A hint, no more.
- **Against it:** both figures are small and not sure. So the question to ask is the other change, from weak to strong.
- **Test:** the lab still has tables for it (`--table change:KIND`): real people and `formula` who turn into our own file after 150 hands, 64 evenings each, today's bot with and without fading.
- **Yes** if without fading the bot loses over 5 after the change (2.5 errors) and fading brings back half. **No** if the loss is under 5 with an upper end of 10. **Cost:** 7, then 60. **Difficulty:** easy. **Benefit:** unknown; 0 against people who don't change. **How sure:** four in ten.

## 6. The ten greatest chances to learn faster

One exam costs 280 to 590 core hours; our free machines give about 1,600 a day. A1, A2 and A6 are being built since tonight. Savings are in core hours of an exam like the last one (482). "Now" = no rule changes. "Owner" = needs the owner's yes.

| | What | Saves | Shown? | Cost, difficulty | Accept / reject |
| --- | --- | ---: | --- | --- | --- |
| **A1** | **Read each question in four looks and stop when it is settled** (`tools/sequential.py`, allowed for wins since 3 December, never used). *Now* for the two win questions; *owner* for the limits. Never for attackers or BR6 | 99 now, 308 with the limits | Yes: replayed on the last two exams' rows; in 18 tests with the lead taken out it lets through at most 0.1 point more than one look | Hours are played in quarters; half a day of work; small | Accept if the next exam's program, on old rows, gives the same verdicts. Reject if any verdict turns |
| **A2** | **Size a veto by what it must hold,** not by how exact we'd like it: 99% chance to hold at half of the expected lead | 133 | Yes, on the last exam | 0; easy | Accept unless a veto that should have rung stays silent on old rows |
| **A3** | **All small dials behind one chair, one shared set of play-outs.** Dials like `margin` act after the play-outs are done, yet every form asks them anew | 8 dials for the price of about 2; error 0.51 instead of 1.44 in the same hours | The double work: yes, in the code. The saving: reckoned | A day; medium | Accept if a dial we know (`margin=0.7`, +7.6) comes out within 2 errors |
| **A4** | **A bank of priced decisions:** pay once for 256 evenings, then judge any new caution rule in minutes. Choose on one half, judge on the other | about 100 for each later dial | Hypothesis. Known to miss about 2 of 12 | 135 core hours once; medium to hard | Accept if it gives back two known dials within 2 errors; reject if it misses one by more than 3 |
| **A5** | **No lab step for the council.** A lab evening costs as much as a real one, and the lab's yes came true 17 of 18 times | one stage of two | Yes (110 pairs) | 0; a habit | Lab only for building and for training. Safety prices never from the lab: they were 1.4 to 1.8 times too low |
| **A6** | **Look at the noise after a quarter:** a program prints errors and seconds, never a mean, and splits the remaining hours anew | would have saved the 105 that couldn't answer | Yes: planned noise was wrong by 1.5 to 4 times | Hours of work; easy | Always |
| **A7** | **Look more closely at middle pots at strong tables** (`--whole-from` 20 to 8) | 20% of the strong tables | For one pair of bots | One setting | Accept if the noise forecast of A6 falls by 15% |
| **A8** | **The one-bet game as the first screen for new player models** (3.7): no dice, 2 to 5 minutes of one core a table, instead of the forecast measure that is a coin toss, or whole evenings | 40 to 100 for each model that fails | Yes, on 15 clear pairs found afterwards | It exists; a day to put it into the kit | Accept if at least 8 of 10 further pairs that evenings have separated come out in the same order; reject at 6 or fewer |
| **A9** | **Machines that start by a sign and keep their files open.** One small file on one branch, and all waiting machines begin by themselves; one long-lived program instead of loading 65 to 97 seconds before every ten minutes of play | 20 to 40 minutes an exam, a dozen messages, 10 to 15% of the hours | The sign: tried tonight, the first machine began after 30 seconds. The open files: estimate | The sign: done. The rest: a day | Accept if 8% or more |
| **A10** | **Riders:** every exam carries, without a vote, real people, a blind kind, B0 and one strong player nobody has met | Four later tests | A habit | 40 to 80 core hours an exam | Always, until the owner gives them a vote |

**Cheap screens: which can be trusted?** (110 pairs of a cheap test and the dear one after it, `readers/transfer.csv`)

| Cheap test | What it foretells | Sign held | Of the size |
| --- | --- | ---: | ---: |
| Council in whole evenings on the lab file, weak tables | the real file | 12 of 13 | 1.19 ± 0.06 |
| Council without the thinking, real file | the exam with it | 4 of 4 | 1.03 ± 0.04 |
| Lab file at strong tables | the real file | **5 of 12** | not foretellable |
| One decision at a time, strong tables | whole evenings | **2 of 8** | not foretellable |
| A new playbook by itself | the whole bot | 2 of 4 | about a fifth to two fifths |

**A free alarm to try:** the five changes whose gain was about equal at all three strangers were all adopted in the end; the five uneven ones were all dropped, or their gain was gone in the whole bot. Found afterwards, so it is only a hypothesis. We print it beside the next five readings and drop it at the second miss. Tonight's leaning is even (chi² 4.1 on the river, 0.2 on the turn).

**What teaches most per core hour** (gain times chance is judgement, the hours are from pages):

| Question | Core hours |
| --- | ---: |
| Is the brake still needed when the bot leans? | about 24, running |
| Does it help to lean on the book that this player resembles? | about 35, running |
| Do weak players' practice books win behind the new door? | about 40 in the lab, running |
| All the council's small dials behind one chair | 43 to 85 |
| Real people, B0 and an unknown strong one beside `next`; the same without the council's relatives | 207, tonight after the exam |
| Poor value: another look at thinking with three in (98 to 420), "more care" alone (105, **stopped tonight**), the small-bets mend (1.4 to 9 million hands) | |

## 7. Bugs, flaws and misleading claims

### Bugs (none changes a decision that was made)

| | What | Size | Mend |
| --- | --- | --- | --- |
| B1 | A helper playbook that no longer knows the hand counts as somebody who checks or calls with everything (`engine/crates/search/src/lean.rs`, `rows`; only our own file is asked whether it can follow, `over.rs:542-575`). Shown on a hand: with 7h6h four files fold 71 to 100%, `other` "calls 100%" | Only the file `other`: 0.3% of the turns, 0.6% of the rivers, with a tenth of the weight. It is in tonight's exam | Leave a file out where it has lost the hand. One line and a test, after the exam |
| B2 | The account ranks the weak kinds in the wrong order, and raise sizes tell the council nothing (`runs/council/pays/`, found by the audit of 30 December) | Small since the told door has no account | Drop or mend with the next change of the council |
| B3 | `app/play/score.py` prints a ± that is too small under about 1,000 hands; `tools/weakness.py` finds weaknesses where none are | Only what a person reads on the screen | A minimum number of hands, and a correction for many looks |
| B4 | `docs/research/exam_ledger.csv` stops after 14 entries: the last six exams aren't in it, though `seeds.json` says that each use is one line there. Two exams of 31 December name the same judging people (1,316,742 and 743) | Nobody can count from it how often the judging people were used | Write the six lines; one pair of people for one exam |
| B5 | The rows of two exams that chose a best bot (26 and 27 December) aren't on the main branch, so the command in `runs/exam/thinker/RESULTS_FOUR.md:54` can't be run | They lie on a helper's branch | Bring them over |
| B6 | One of the four kinds of player model (`learned.rs`, 86-92 and 152) takes a bet of nine tenths of the pot and an all-in for the same bet: its last price class starts at 0.32 | Its forecast for our very big bets is wrong, by how much nobody measured. The hands given to the river's solve come from the models without what the notes corrected (`agent.rs`, 779-803); the whole word is worth +0.41 ± 0.06, so little hangs on it | One more price class with the next change of the council |
| B7 | **The coin by which odd raises are read is public** (3.10) | +6.7 ± 0.6 per 100 hands for a player with a chart among five of our playbook; for our best bot less, not measured | Built with this report, off unless named: `coin-NUMBER` in `read=`, a private number for each session |
| B8 | **The smallest fifth raise is taken for an all-in** (3.10; `table_play.rs`, `read_action`: with one raise on the menu every size is that raise) | On top of B7 it adds +7.1 ± 0.5; with our own playbook's raises it comes up twice in 1,000 hands | Never fold more often than the price allows; better, two lines more in the next `big-raises.patch` |
| B9 | The ruler for single moves asks players made of real people as if every hand were the first of their evening (`runs/council/rest/more_planning/more_price.rs`; found tonight by the helper who measures the lock). They have moods | Every figure at real people in `MORE_DICE.md`, `MORE_DICE_REAL.md`, `MORE_PLANNING.md`, `DARING.md` and for the tighter lock; how far off isn't known yet. The three exam kinds have no moods | Being worked out again from the rows, with a test |

### Flaws of method

1. **The exam's weak players are cousins of the council's own models** (3.1). The lab's rule was to leave the cousin out when a version is chosen (`runs/council/next_version/EXAM_KINDS.md:31`). It was given up on the evening of 29 December, and everything since was chosen with the cousins in.
2. **No strong opponent is kept back.** Three strangers and our own bot sit in development and in the exam. All but one of them are ours, and none of the strangers thinks.
3. **Nobody ever leaves the table** (3.2).
4. **The floor got lost.** B0, the old rule bot, is the project's floor by its own rules. It sat beside neither of the last two best bots. The last time it sat at tables of players made of real people it was ahead of our best bot of 25 December by 3.8 ± 2.3 (45.7 against 41.8, `runs/exam/after/RESULTS.md`).
5. **Each exam is measured against the last winner,** so a loss at one table hides in the next win. B was 2.2 ± 0.5 worse than its forerunner at mixed tables; `next` then won 13.7 there, of which about 2.2 are that loss won back.
6. **Forecasts of noise from a few practice evenings** were 1.5 to 4 times too small, and nobody looked before the end (3.6).
7. **What all our playbooks do wrong, no check can see.** BR6 and both attackers are judged by what they win *more than from R+*, and R+ is one of ours. The attacker wide-t even has about 150 per 100 hands of room: he may win 20 more than from R+, but he wins 131 ± 35 less from today's playbook (`runs/exam/fourth/RESULTS.md:23`), so a new hole of that size would pass. Free mend: hold him against the bot before.
8. **"Fresh deals" throw the same coin again** (3.10). A foreign bet size is read one way for ever, and no ± holds that. It matters only where two playbooks are compared, and there it is at most about half a blind per 100 hands.
9. **"The lock holds" is a mean over three cheats and six kinds of tables.** Whoever sits down picks the best cheat, not the mean. The wild one alone would take +9.1 ± 2.6 beside strong strangers, over the owner's 5; the page says so itself (`runs/council/alone/told_cheat/dice/README.md`). And every cheat we played was alone. Two friends who pay each other beat every price at the old door (`runs/council/alone/BREAK_IT.md`, plan 4); nobody has tried them at the new one (E8).

### Sentences to correct (my own among them)

| Where | It says | It should say |
| --- | --- | --- |
| `CLAUDE.md`, 31 Dec | "33.3 ± 1.7 more among five weak ones (three kinds alike)" | +44, +37 and +19 at the exam's three made-up kinds, not alike. At players made of real people the new part of it is worth +14 to +26, by two tests that don't agree yet. Evenings of 300 hands in which nobody leaves |
| `CLAUDE.md`, 31 Dec | "the attackers take less from it" | These attackers play without a history, so the council never opens against them. It says nothing about the new risk |
| `CLAUDE.md`, 30 Dec | "wins 21.7 ± 0.8 more at weak tables" | and about 10 at players made of real people (`runs/council/sealed/README.md` asked for exactly this), 2.2 ± 0.5 less at mixed tables |
| `CLAUDE.md`, 29 Dec | "clearly ahead of our copy of Pluribus" | The copy thinks with a playbook two versions older, which alone is worth +3.51 ± 0.06. "Ahead by less than its newer book is worth." The line about the real Pluribus is a guess from four guesses |
| `runs/exam/told/FROZEN_NEXT.md:53` | the attacker wide-t wins "22.5 less than from the fixed file" | less than from **the bot before** (`RESULTS.md:87`) |
| What I told the owner on 31 December | "about 33 more at tables full of weak players" | the same three limits as in the first line |

The five lines on our own pages are corrected in the same change that brings this report. `README.md` makes no claim of strength, and none has to be corrected there.

## 8. Ideas we rejected: which deserve another look?

### Worth another look, because the reason for the "no" has gone

| Idea | Why it failed then | What has changed | New hypothesis and test |
| --- | --- | --- | --- |
| **A playbook practised with weak players** ("two files", 25 December, `runs/council/two_files/README.md`; `runs/trainer_hands/weak_seats/`) | The second book's own hands won 5 to 8, but the lock let it play in only 27 to 44% of the hands, and the dearer price of the lock ate 4 to 8. By itself the book lost among strong players and paid attackers more | Behind today's door the council is open at about nine tenths of its later rate after 60 to 90 hands (six tenths at `learned`, 3.2), there is no price to pay, and the book would never play against strong ones. Practice with **half or all** seats weak was never tried (then: 5 to 20%) | It wins at least 5 more than today's council at kinds it never practised with. **Running in the lab** (I3) |
| **Thinking without the brake** (`known=0.01`, 27 December: kept, because without it the bot lost 0.9 to 2.1 among strangers) | Our guess of a stranger's cards was wrong, and the brake caught it | The bot now leans on five books, which mends the same mistake at its root. Never measured together. And the brake can also work **inside** the solve, which nobody had thought of | An enemy who knows everything wins at least 5 less, and we lose nothing at strangers' tables. First looks: 17.0 ± 4.0 less without it, 13.8 ± 2.8 less with it inside. **Being played** (I1) |
| **Three more bet sizes** (+0.36 ± 0.05 on paper, -0.01 ± 0.06 in the bot, `runs/exam/thinker/more_sizes/README.md`) | Unknown. The page itself suspects the brake, which only lets through what the book does anyway | If the brake goes, the sizes can show what they're worth | After I1, as one more arm, not before |
| **The book for 50 blinds** (refused twice today, -3.06 ± 0.96 at one weak kind) | It bets less on the flop, and the council, built for the old book, wins less on top of it | It was **ahead** among strangers (+1.53 ± 0.56) and over all weak tables together (+1.79 ± 0.68, free check). So: this book only while the council is shut. The leaning code already has such a word | One word in the shelf, then the same look, 20 core hours |
| **How much say each of the four kinds has** (25 December: the vote by record lost 28 ± 9 at one kind and won 15 ± 7 at another, all of it in a few huge pots) | Measured on a council that has changed five times since, and in plain chips | The ruler is about four times calmer now | One of the arms of A3. Low hopes |
| **A solve that can't be attacked** ("safe re-solving", worth 0.05, `runs/safe_river/README.md`) | Measured while the brake opened the river by 20 | Once the brake is gone the rest of the hole is what the safe solve is for | Only if I1 says yes |

### No answer yet, though they are filed as "no"

- **Thinking with three or more in** (+0.30 ± 0.22). The run was planned for an error of 0.06 and got 0.22: a true +0.3 had one chance in seven of being seen. Not failed, not seen. A repeat costs 100 to 400 core hours for 0.3 bb/100, so it stays off; only a version that wins more (several helper books with three in: +1.34 ± 0.18 in the lab, tonight) should be asked again.
- **The small-bets mend** (it works against the ten tricks; its cost elsewhere needs 1.4 to 9 million hands to see).

### Dead, and please leave them dead

- Finer card groups, four times and eight times the practice: level once the bot thinks. **A playbook's lead by itself is no forecast** (4 pairs: one fifth of it was left).
- Thinking before the flop: -0.08 ± 0.06 in the lab, twice asked.
- Learning how weak players answer a bet: it guesses better (+0.078 bits) and plays no better (-2.0 ± 1.4). A better guess isn't better play.
- A learned judge over the four kinds: doesn't carry over to a kind it hasn't seen. Pricing their disagreement in any other way loses to the plain average too (one-bet game).
- One more number for each player, learned within one evening ("how much does he look at his cards", three forms): +0.2 ± 1.3, +0.5 ± 1.1 and +0.7 ± 1.2 at the exam's kinds. Only over 2,000 hands does it begin to show, so it belongs to a memory over many evenings.
- Exact sums on the river in place of the council's dice, my own idea of tonight: the river holds a tenth of what the dice cost (I5).
- Learning from shown hands, from hands thrown away at showdown, or from the others at the table: 0.000 to 0.005 bits. Other people's bet sizes: +0.9 ± 0.2 for somebody who knows them by heart, too small for now.
- Practising with the house's cut; a shallower book at 100 blinds; a book for five, four or three players.
- The forms of payment and coin tricks against a cheat (clean purse, company, same floor, loaded coin, upper line): each closed by its own test.

### Old rules with an expiry date

A rule is measured once, on the bot of that day, and then nobody asks again. These sit in today's bot although the thing they were made for has changed. The list is the cheapest research we have, and it gets a line with every new best bot.

| Rule in today's bot | Set on | Why it may have expired | Asked again in |
| --- | --- | --- | --- |
| **The brake,** `known=0.01`: no move that the book makes less than once in a hundred | 26 and 27 December, for a bot that didn't lean | Leaning mends the same wrong guess | I1, running |
| **`blind=0.2`:** a fifth of the time the thinking counts on somebody whose cards it can't guess | 26 December, before leaning | Leaning is a second doubt on top of the first. Two cushions, measured one by one | one more way when I1 moves on to the turn |
| **`hedge=0.3`:** a move counts for less if it loses against copies of our own file | 24 December, against cheats, when the council had no lock. Its own test that day: "the hedge is cheap. It just doesn't do the job" (`runs/council/PLAN.md`, 484-509) | The told bot knows that no copy of ours sits there, and the gate lets nobody in who plays like our file. Doubling it cost 0.9 to 1.6 | an arm of A3 |
| **The gate at 95%** | 23 December, when it was the only guard | A second lock stands beside it now, and the gate is what makes the start slow (3.2) | an arm of A3 with its cheats beside it. It loosens safety, so the owner decides with both figures |
| **No extra bluffs; other sizes only if all four kinds agree** | 30 December, against a cheat who knows us (`runs/council/worth_price/ALONE.md`) | The lock that shuts out whoever fits no weak kind (`fits=`) came a day later. And the better the council counts, the more the bans cost (I5) | after I5, with its cheats |
| **Holding back only the bets,** `only=raises` (turned down on 27 December) | before leaning | It closed three quarters of the river's hole by itself | way c in I1, running |

## 9. Unconventional ideas, and what this year's papers offer

I went through about sixty abstracts of 2026 and four papers in full text. What matters for us:

| Paper | What it says | For us |
| --- | --- | --- |
| Li and Huang, *Agents That Certify Their Own Exploits* (July 2026, arXiv 2607.28520) | Exploit through **partly** restricted answers, and before playing compute what the finished strategy could lose at most; play it only if that is inside one budget. In a small game 6.2 times the gain of an open-or-shut gate, and never over the budget; mixing a best answer in by coin overshoots it 14 times | It describes our council's weakness exactly: ours is an open-or-shut gate. Leaning at 0.5 is the good form. Points to I3 (books with half trust) and to one budget in place of ten locks (I6). Two players and small games only |
| Safe Subgame Resolving in Multiplayer Games (November 2026, arXiv 2611.25981) | The first safety promise for solving part of a hand with **more than two** players, checked after each solve; without the check solves did harm in 12 to 100% of the cases in small games | Our solves are unchecked. A check on our river solves costs one more pass each. Worth an offline count of how often we would fail it (I6) |
| Nguyen, Seo and Wang, *Scalable Opponent Strategy Estimation* (November 2026, arXiv 2611.40619) | Fit a stranger as a mixture of a library of playbooks. If the library covers him, very few hands are enough; if not, it stays wrong for good | It is our "whom does he play like", with a proof. The warning counts double: our library has four recipes |
| *When Not to Exploit* (December 2026, arXiv 2612.08993) | Players who remember win a lot from fixed weak opponents and **nothing** from ones who adapt; the choice of when to exploit is the weak spot, worst at six-player tables | None of our opponents adapts (L9, I10) |
| *SafeAdapt-Poker* (October 2026, arXiv 2610.20473), *Showdown Censoring* (July 2026, arXiv 2608.09954) | Old evidence misleads once a player changes; cards that are folded unseen bias every count made from shown cards | Our notes never forget. Our account books only shown hands |
| *AV-AIVAT* (August 2026, arXiv 2608.06362) | Stop a match as soon as it is settled without cheating, by sequences that hold at every moment | Same idea as our own four looks, which no exam uses (6, A1) |
| Kim and Sandholm (May 2026, arXiv 2605.14261) | A luck correction tuned on the data it corrects can be made to say anything; fix it first | We do fix ours first. Sound |

**Read and dropped:** *Correlated Chance Sampling* (July 2026, arXiv 2607.27035) promises 19 to 34% less error from one changed line in the trainer. That is for toy games. In four real hold'em endgames the paper itself finds +0.05 to +0.74%, none of it certain, and our trainer already plays all of our hands of a deal at once. Not worth a test.

**Ideas we had never discussed, best first**

1. **Hold the rare moves back before the bot thinks, not after it** (I1, built tonight), or take that brake off where the bot leans (the word for it was in the code, unused).
2. **A stranger that nobody has met, by dice:** its recipe drawn at random after the bot is frozen, sealed until the exam. An hour of a free machine each. It is the only honest answer to "do we fit our own exam?"
3. **The outside bot with its own thinking switched on.** Its author claims +8.7 ± 1.4 for it. Our connection to it has the switch (`outside:...?search=on`), and every game so far was played with it off.
4. **Seven makers instead of three.** Each weak crowd written by a fresh session that has seen neither exam nor council, an hour each. More evenings can't mend three makers; seven makers can (3.1).
5. **An attacker that learns against the whole bot,** locks and memory included, on the small practice file. BR6 only ever attacked plain playbooks.
6. **A bank of priced decisions:** pay once for about 146,000 decisions, then read any new rule of the "how careful" kind in minutes (6, A4).

## 10. What a world-class outside team would say about us

1. **"You have no measure of how far you are from perfect play."** We attack plain playbooks (BR6, LBR) and single rivers. Nobody has a figure for the whole bot, with its thinking, its council and its memory. They would build an attacker that learns against the whole bot.
2. **"You test on your students."** Two of three strong opponents are our own trainer's files; the weak ones were written by the same project that wrote the council. They'd keep half of all opponents in a locked room, and throw a crowd away once it has judged three times.
3. **"You have never beaten anybody independent at six-max."** The one real outside bot sits there with its thinking off. In two-player games we beat Slumbot by 12.5 ± 8.4, which is no proof either.
4. **"Your exploiting is hand-made."** They'd start from a restricted best response against a population (one training, one dial for trust, one safety figure) and ask our council of play-outs to beat it.
5. **"Your search is unsafe and you don't say so."** True. It is what Pluribus did too, but they would write it into the first line and measure it.
6. **"You are too careful in the wrong place."** More than half of the last exam's computing went into one veto that never came close, while the questions that decide (strong players, real people) get a small table or none.
7. **"Your process is better than your scale."** Rules written first, one look, raw rows kept, everything repeatable: most published work isn't that clean. They'd copy it.

I agree with 1, 2, 4 and 5 without reserve. On 3: the outside bot's own thinking costs 16 to 32 cores for each table; it can be done for a few hundred hands on a rented machine, and it is on the list (E3).

## 11. The roadmap

**The order follows one rule:** first find out what is true about today's bot, then finish what is already half proven, then build the one new thing. Everything is free ($0) unless a price stands there. Dates are the latest ones.

| By | What | Core hours | Effort | What it decides |
| --- | --- | ---: | --- | --- |
| **1 Jan** | Tonight's exam: leaning on four books, twice the dice, a little less care | 393 | running | whether the owner is asked to take it |
| 1 Jan | **I1**, the brake on the river: inside the thinking, off, or for raises alone; all on the same 60,000 hands | 48 | half of it running, the rest after the exam | whether the river's hole closes at no cost. Yes: the turn (20) and whole evenings (80) by 3 Jan |
| 1 Jan | **E1** The night kit: `next` beside the bot before it and B0 among real people and the blind kind; the same without the council's relatives; an unknown strong bot | 207 | the plan stands | what the headline really is |
| 2 Jan | **I4** Newcomers: the price, the cure, its cheat | 140 | the plan stands | whether mixed tables stay +13.7 |
| 2 Jan | **I3** The answer book in the lab; **I2** leaning by resemblance, tonight's library first as strangers | 120 | the plan stands; running | which of them gets a full training or whole evenings |
| 2 Jan | **B7, B8** The private coin, and a fair answer to a fifth raise; then the same chart once more, also against five of the whole bot (20,000 hands) | 29 | half a day | whether the way in that we found tonight is closed, and what it was worth against the real bot |
| 2 Jan | **A1, A2, A6** The next exam's program: four looks, smaller vetoes, a noise look after a quarter | 0 | half a day, being built | the next exam costs about half |
| 4 Jan | **I5** The luck taken out of the council's dice; beside it the one number that lets luck stop good bets, with the cheats | 32 and 64 | half a day | whether twice the dice come for free |
| 5 Jan | **A3** All small dials behind one chair | 85 | a day | the last few points at weak tables, chosen at real people too |
| 7 Jan | **I6** One head: leaning on the council's own models, on saved rivers | 40 | three days | whether the design changes, or stays for good |
| 8 Jan | **E2** New opponents: three weak crowds written blind, one of them changes its play; two strong strangers drawn by dice after the bot is frozen | 30 | two days | nothing by itself: they judge the last exam |
| 8 Jan | If I3 says yes: one full-size answer book | 10 | **about $4, asked first** | |
| 10 Jan | **E3** The outside bot with its own thinking on, some hundred hands | rented | **$5 to $10, asked first** | how we stand against the one strong bot that isn't ours |
| **about 12 Jan** | **The last exam, everything together:** today's rule, plus real people, the new crowds, the unknown strangers, newcomers, 50, 100 and 200 blinds | 250 with four looks | | the finished bot |

A second try for one or two of these moves the end to 15 to 20 January, as the owner was told this morning.

**Money:** about $75 of the plan's $170 is spent. This roadmap needs $9 to $14 more, each asked for by itself.

**What stops meanwhile:** more care for raises alone (stopped tonight); thinking with three in as it is; the small-bets mend; any training on a playbook's lead by itself; new coins, purses and lines on the council's locks.

### Tests of the evidence itself

| | Question | How | Stands if | Falls if | Core hours |
| --- | --- | --- | --- | --- | ---: |
| **E1** | Is "33 more at weak tables" true for people? And are we ahead of B0 there? | `next`, B, the bot of 27 December and B0 at five real people (400 evenings) and at the blind kind (200); the three exam kinds with and without the council's relatives (60 each); `next` with five of the week bots (170) | the lower 95% end of `next` less B is over 25; B0 is beaten by 2 errors | the upper end is under 25 (the reader's forecast: 14 to 17; our older test says 26) | 207 |
| **E2** | Do we fit our exam? | Three weak crowds written by fresh sessions that see neither exam nor council; two strong strangers whose recipe is drawn by dice **after** the bot is frozen | the lead at the new makers is at least half of that at the old ones | it is under a third | 30 |
| **E3** | How do we stand against a strong bot that thinks and isn't ours? | The outside bot, its own thinking on (`outside:...?search=on`), a few hundred hands with all luck taken out, on a rented machine | we aren't behind by 2 errors | we are; then this opponent leads the work | $5 to $10 |
| **E4** | What does a cheat find who learns by himself? | An attacker trained on the small practice file, who knows how each amount will be read and whether the bold play is open to him; then frozen, 10,000 hands against five of the whole bot | he wins nothing (the best learner so far loses to the thinking bot) | he is over 0 by 2.5 errors: his play shows the hole | 15 to 60, three days |
| **E5** | Does leaning also beat a strong player who thinks? | `second` with our thinking on top, on real rivers, as in the brake test | still 2 errors ahead of today's thinking | level or behind: then the pages have to say "against bots that don't think" | 5 |
| **E6** | What is left after the house's cut, and at other stacks? | Recount the rows with the cut; 50 and 200 blinds beside 100 | reported, no line | | 10 |
| **E7** | What do the locks cost at odd players? | Five `gut` together and real people among strangers, with today's lock, the tighter one and none, 64 evenings each | the tighter lock may go in if `gut` loses under 3 (upper end under 6) | it loses over 5 by 2.5 errors | 7 |
| **E8** | Do two friends who pay each other get past today's lock? | On the small practice file: one dresses up as a weak player in cheap pots against the other, then takes what he can from our bot | they keep under 5 after their costs | over 5 by 2.5 errors | 10 to 15 (a guess) |

## 12. Where I disagree with the request

1. **"Maximize decision quality, robustness, generalization and research efficiency simultaneously."** They pull against each other, and we have measured it: leaning at 0.75 instead of 0.5 wins 0.7 more and gives a perfect enemy 9.0 more; `margin=0.7` wins 7.6 at the exam and nothing at real people. Somebody has to say how much of one buys how much of the other. That is the owner's line (5 per 100 hands for a cheat), and it should stay a line and not become a formula.
2. **"Estimated expected benefit for each recommendation."** For half of the ideas nobody knows. Then the table says "unknown" and names the test that finds out. A made-up number would be repeated by the next reader as a fact.
3. **"Ten of each."** The first five or six of each list are strong. The rest is there because it was asked for, and it is marked as weaker.
4. **"Look for ideas we have never discussed."** Useful, and section 9 has six. But look where tonight's best finds came from. Somebody asked an old rule again after the bot around it had changed, and that led to the new cure (I1); the other one is a failed idea whose reasons for failing are gone (I3). **Asking old answers again after a big change is the cheapest research we have,** so it becomes a habit: with every new best bot, a list of which old answers it might have overturned (the end of section 8).
5. **"An independent review."** Five fresh readers did the reading, without my conclusions, and several of my own claims fell (the headline, "nobody has tried a second book", the exact sums on the river). But they are the same kind of mind as I am. Real independence is somebody else's bot at our table (E3), and people.

## 13. Decisions that belong to the owner

Nothing here is urgent, and nothing below is done without the owner's word. Until then things stay as they are.

| | Question | For | Against | My advice |
| --- | --- | --- | --- | --- |
| **D1** | May players made of real people, and weak kinds written blind, **count** in future exams, not only sit beside them? | It is the one cure for "we fit our own exam" (3.1). It would have caught the difference between A and B | Rules get stricter, so some versions that pass today would fail. The people are from 2009 | **Yes** |
| **D2** | May an exam's **limits** be read in four looks, as its win questions already may? | 308 instead of 99 of 482 core hours saved. Attackers and the check for holes stay as they are | A limit is there to protect; four looks need their own bars, which must be written into the rule | **Yes** |
| **D3** | May the paused roadmap step L3 come back in its small, free form (I6: one head instead of three)? | Both halves exist since this week | Three days of work, three chances in ten | **Yes, after I1** |
| **D4** | Later, each asked for by itself: one full training of an answer book (about $4), the outside bot with its own thinking on a rented machine ($5 to $10) | Only if the free tests before them say yes | Money | wait for the free tests |
| **D5** | How safe is safe enough: today's lock or the tighter one? | The tighter one takes the disguised cheat from about 5 to 1 to 3 per 100 hands | It costs 1 to 2 per 100 at weak tables with the braver form, and more at odd players (3.8, being measured) | wait for tonight's two figures |

## 14. Sources, programs, seeds

- **The readers' full notes** lie beside this page in `readers/`: `evidence.md`, `efficiency.md` (with `transfer.csv`, 110 pairs of a cheap and a dear test), `search.md`, `council.md`, `attack.md`. Where they and this page differ, this page is the later one.
- **Programs** of the readers: `programs.tar.xz` (evidence, search, council, attack) and `readers/efficiency_programs/`. They read saved rows or play with the finished engine; none of them is part of it.
- **Seeds:** practice ranges only, and 1,322,921 to 960 for the brake test (`runs/lean_on_several/BRAKE.md`). No sealed people (1,317,862 to 880) and no held-out table.
- **Papers:** section 9 names them; all were read as abstracts, four as full texts.
