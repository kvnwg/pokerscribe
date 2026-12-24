# PokerScribe audit: what to change

23 December 2026

**How to read this.** Win rates are big blinds won per 100 hands. "±" is one standard error: luck alone could easily move a number that far. **M** means I or the project measured it. **E** means it's my estimate. "Lab" means a small practice version of the bot, trained on a free computer. The audit cost $0 and changed nothing in the project. The technical details are in the appendix.

## The short version

**PokerScribe is solid work, but it's aimed at the wrong test.** The maths is right, the project catches its own mistakes, and the computers are cheap. This is what I'd change:

- **Fix the exam first.** Our strong test opponents are all relatives of our own bot. Today I built a bot that wins 33 against them and nothing against strangers (-6 ± 3; M, lab). Our strength tests would have let it through.
- **Search just won the paid test you launched last night:** +8.0 ± 2.0 among strong files, at full size (M). But they were all copies of its own file. **Update, the same evening:** it also wins against strangers, +4.3 ± 1.7 (M, lab).
- **Add the council.** That's a set of very different pictures of weaker players. The bot leaves its plan only when all of them agree. It gained at all 16 kinds of weaker tables I tried, by 6 to 59, and hardly ever acts against strong ones (M, lab). A test for $1 to $3 shows whether that holds at full size. **Update, the same evening:** it holds, +7 to +42 at all 12 kinds tried on the full-size file (M).
- **Build a faster trainer.** It needs about 24 times less computing (M, lab, one run). **Update, the same evening:** two more runs say the same, about 23 times (22.6 to 23.5).
- **Do fewer things at once.** Our time goes into waiting, not into computers.

Against strong players, search is our best hope. Nothing else I tried did much there. My plan takes about a month and $50 to $170 (E).

---

## A. Where the project really stands

### What's strong

- **The maths is right.** The engine matches exact answers on small test games. I recomputed the main search result from its 210,000 raw hands, and it matches the record.
- **The project catches its own mistakes.** Playing only the most likely move looked 2.5 better in matches. A $3.32 check then showed that a trained attacker would win 254 more against it, so it was dropped (M).
- **Rented computers are cheap.** From 26 November to yesterday, all of them together cost about $173 (M).
- **The gains are real.** At tables of weak bots, reading odd bet sizes better gave +21.8, search gave +4.8 to +8.7, and four times more training gave +1.6 to +1.9 (M).

### What's weak

- **The big exam asks for the wrong thing.** It has six conditions. One is beating B0 at tables of weak bots. B0 is a list of rules for taking money from weak bots. Our training only teaches the bot to be hard to beat.
- **The bots in our tests don't act like people.** The table below shows how far off they are.
- **Our strong test opponents are all relatives.** They sort cards into the same groups as our bot, so they share its mistakes. In my lab that made a bot look 33 better when it had gained nothing (section C, 2).
- **We've used the same seven bot tables about 60 times** to pick winners. That flatters the best ones by about 1 to 2.4 (E). The printed error also leaves out the luck of which tables we chose. For our best file it's ±0.3 for the cards and ±1.6 for the tables (M).
- **Search went into an $11 test with a fault.** In pots of three or more it played worse than the simple file it replaced. A ten-minute check of its answers would have caught that (E).
- **Effort is spread too thin.** Since 5 December, 9% of the code we merged went into the best bot or its exam, and 64% isn't used by anything yet (M, my labels).
- **The automatic checks don't notice weak play.** In 35 failed runs, none was about playing strength. We planted six small faults in the test bots, and their own tests caught one (M).

**How players act after the flop** (M). The real numbers come from 218,797 online hands from 2009 that the project had already counted.

| Player | Bets when checked to | Raises when facing a bet |
| --- | --- | --- |
| **Real online players** | **36%** | **10%** |
| Our seven test tables | 2% to 61% | 0% to 3% |
| Our own trained bot (lab file) | 45% | 14% |

### The biggest missed opportunities

1. **Better trees that were ruled out by training cost.** The "tree" is the list of moves the bot knows. Bigger ones were dropped, because today's trainer needs too long to fill them. With a faster trainer I gave seven bigger trees the same computing time as ours. None was worse among strong files, and the best one also wins more at weaker tables (M, lab).
2. **Real recorded hands.** The project built tools for them, then shelved them. Today they gave us the best model of real people we've had, in about an hour.
3. **Checking files we already own.** The 4,096M file is our best base. It was finished on 30 November and first checked on 17 December, for $0.45 (M). In between, we bought $21 of search work on a weaker file.

### Is our whole approach wrong?

I looked hard for a better one, because you asked. **Mostly no.** Two other open projects have built six-player bots, and both use our design. I read about 80 papers and theses, and none shows a better one for six players.

**But we've been pushing on the part with the least left.** Most of the effort went into the stored strategy: the file the bot plays from. Here's what each road still offers:

| Road | Against strong players | Against weaker players |
| --- | --- | --- |
| Train today's file four times longer | About +0.65 (E) | +1.6 to +1.9 (M) |
| Teach it more moves (a bigger tree) | 0 to +1 (M, lab) | -2 to +9 for the best all-round tree (M, lab) |
| Think ahead during play (search) | **+8.0 ± 2.0** (M, full size), but only among copies of its own file. Two other projects report +6 and +9, also among copies | +4.8 ± 0.7 (M, full size) |
| Several pictures of weaker players (the council) | About 0. It hardly ever acts there (M, lab) | +6 to +59 (M, lab) |

**Against weaker players, the next big gain is at the table: the council.** The file needs one more upgrade, a better tree. Then we should freeze it.

**Against strong players, search is the best hope.** Our file is close to what its design allows. Search's +8.0 is by far the biggest gain among strong files that we've measured at full size. **Update, the same evening:** in the lab it also beats strangers, +4.3 ± 1.7, against +5.6 ± 2.6 among copies (M). At full size nobody has tried that yet.

The one truly different route is self-play with a neural network on graphics cards. It now beats or matches one well-known two-player bot for $180 to $420 a run. Nobody has shown it with six players, so I'd keep it as a small side bet.

### Where the records don't match the code

| The record says | The code says |
| --- | --- |
| The faulty search setting must never launch again | The launch tool for the big exam still writes that exact setting |
| The error of pooling tables that share the same cards is fixed | The comparison tool still does it. Later tests avoided it by hand |
| New versions get a row in the leaderboard | It stops on 2 December: no 4,096M file and no search version |

### Old assumptions that no longer hold

| Assumption | What I found |
| --- | --- |
| Training bigger trees costs too much | It costs about 23 times less with the new trainer at lab size (M, three runs: 22.6 to 23.5) |
| The gap to B0 will close as the bot gets stronger | Four times more training closed about 2 of 15, and search closed 5. Nearly all of the rest is at one table, the calling stations: without it we're 1.8 behind (M) |
| Scores at bot tables show strength | You can gain 45 to 231 there by learning the recipe of the bots, and get worse everywhere else (M, lab) |
| Playing among copies of itself shows strength | It can be badly wrong. The same bot read +33 ± 4 among copies and -6 ± 3 among strong strangers (M, lab) |
| Small lab runs predict full size | They get the direction right more often than the size. One of my own lab gains of +79 vanished on a better lab file. The lab's +10 ± 6 for search did match today's +8 ± 2 |
| Free lab runs save money | They saved about $43 since 2 December and cost 5 to 9 days (E) |

---

## B. Efficiency improvements

| # | Improvement | Expected time savings | Quality impact | Effort | Risk | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | **A faster trainer** that updates every possible hand at once | A lab question that took 5½ hours takes about 14 minutes (M, one run). Lab runs used about 100 of the last 242 hours | None if it passes its checks: same game, same rules, same kind of file | 2 to 3 days, $2 to $5 | Not tried at full size on 64 cores | 1 |
| B2 | **Short sessions**: one job each, handed over in a one-page file | More work done in the same time (E) | Same or better: a fresh session reads today's facts | Half a day | A handover leaves something out | 1 |
| B3 | **Three projects at most**, and run the test most likely to kill an idea first | L3 would have ended a week sooner (E) | None: same tests, fewer questions | Half a day | We park something that was right | 1 |
| B4 | **One standing test job**, with the bot tables moved into the fast engine | About 300 times less computing for those tables (M, lab). A full scorecard in about 25 minutes for $1 (E) | Better: every file gets the same test | 2 to 3 days | A hidden bug would hit every score | 1 |
| B5 | **Check search answers before paying**, against a nearly perfect solve | Minutes instead of an $11 run | Better | 1 day | Covers rivers only so far | 1 |
| B6 | **Test candidates together and stop early** when the answer is clear | About half the hands for trained files (E) | Same, if the stopping points are fixed before the run | 2 to 3 days | Needs a rule change | 2 |
| B7 | **Play B0's hands once and store them** | B0 plays about 9 hands a second and is replayed in every test. Storing them costs about $2.80 and pays back after about 14 tests (E) | Same numbers | 1 day | None: B0 is frozen | 2 |
| B8 | **Rent a machine** when a free run would hold us up for over 4 hours. At most $75 a week and $25 a job | Less needed once B1 works | None, if these quick runs never adopt anything | Your OK | More tries means more lucky passes | 2 |
| B9 | **Start cloud runs without your laptop** | 2 to 9 hours a run (E). Today's result waited five hours for the computer that fetches it (M) | None | 1 day | Only step two needs new cloud access | 2 |
| B10 | **Run only the checks a change needs**, and everything every night | From 43 minutes to about 12 (E) | Better, with three quick strength checks added | 1 day | A break shows up at night, not before merging | 2 |
| B11 | **One page of plan for small runs** | 5 to 10 hours a paid run (E) | None: the independent review stays above $10 | Half a day | A flaw nobody sees | 3 |

### Which are real savings, and which are just less evidence?

| Kind | Items | How we check that quality holds |
| --- | --- | --- |
| Same evidence, less computing | B1 | Same answers as today's trainer on exact games. Then a match at full size, and two attackers that must not win more |
| Same evidence, less computing | B4, B7 | The new job must first repeat a known result: the 4,096M test. The fast copy of the bots already gives the same answer on 10,582 of 10,583 fixed decisions (M) |
| Same evidence, less waiting | B2, B3, B8, B9, B11 | Count faults found per review, and the hours from question to answer |
| Better evidence for less | B5 | Compare the move played with a nearly perfect solve on at least 20 real spots |
| **Less evidence, on purpose** | B6 | Stopping points written first. On the lab's own hands, early stopping gave false passes 2.2% to 2.8% of the time, against a target of 2.5% (M) |
| **Less evidence before merging** | B10 | The full set still runs every night. If main breaks twice in two weeks, undo it |

### Inside the machine

| Topic | What I found | What to do |
| --- | --- | --- |
| Bottleneck | Today's trainer mostly waits for memory. A third of its time goes to looking things up (M) | B1 works on whole rows, so it waits less |
| Memory | The trainer's tables take 35.5 GB. Search's tables take 118 GB for one base, and cost $9.85 to rebuild (M). A bigger tree makes both bigger | Price search's tables **before** choosing a tree |
| Many cores | Four cores reach 76% to 93% of perfect sharing (M). Nobody has measured all 64 | One minute at 1, 8, 32 and 64 cores on the next paid run |
| Use of the rented machine | It was working 14% of the time (M) | Faster computers won't help. Better queues will |
| Checkpoints | They work, and saved many interrupted runs. But training the same file twice gives two different fingerprints, because the time taken is stored inside | Leave the time out of the fingerprint |
| Reusing results | Tests start from zero each time | One fixed reference file (R+), and B0's stored hands |
| Parts that don't fit together | A bot's name is read in six places, each with its own list. There's no place to remember a player between hands | One list of names, as part of B4. The memory can wait: it added almost nothing (section C, 1) |

### Can twelve months of work fit into three?

**Not by speed alone.** Shorter sessions help (E). The faster trainer removes most of the waiting, which is about 40% of the clock, but not the thinking.

**For the main line of work, about three times faster is realistic (E).** Half of that comes from the savings above. The other half comes from doing fewer things: most of the code since 5 December went to work that nothing uses yet.

**What would prove me wrong:** after two weeks, the usual time from a question to a full-size answer should be under 36 hours. It was about two days, and up to 15. If it isn't, the delay is in deciding, not in the tools.

**What deserves twice the time:** the exam. Every other choice hangs on it. Today's strength tests would have taken a bot that gains nothing for one that wins 33.

---

## C. Quality improvements, ranked

| # | Improvement | Against strong players | Against weaker players | Reliability | Does it carry over? | Proof so far | Cost to find out |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **The council** | About 0. It hardly ever acts there (M, lab) | **+6 to +59** (M, lab). Plan with +5 to +10 against real people (E) | Lost at none of 16 kinds of weaker tables | **Yes.** Every test took away the models that knew the players | Eight lab files, two of them with all 200 card groups | $1 to $3 |
| 2 | **A new exam with real strangers** | No strength of its own | | **The biggest gain here.** It stops us from adopting the wrong bot | It's the only test of that | Checked on nine cases, on paper | $8 to $18 |
| 3 | **Search** | **+8.0 ± 2.0**, and +10.4 ± 2.2 with big pots too (M, full size), but only among copies of itself | +4.8 ± 0.7 (M, full size) | The attackers haven't been tried on it yet | **Yes, in the lab:** +4.3 ± 1.7 | One full-size run, finished today | $0, done |
| 4 | **A better tree, with the faster trainer** | 0 to +1 (M, lab) | -2 to +9 (M, lab) | Odd-size attacker wins about 28 less (R) | Level or better on every test | One training each | $5 to $25 |
| 5 | A trained attacker as pass or fail | None | None | It caught the worst change so far, which lost 254 to it | Plain files only | Used twice | $2 to $4 a file |
| 6 | More training on today's tree | +0.65 for $12 (E) | About +1.6 last time (M), most of it at one table | No change | Partly | Full size | Skip for now |
| 7 | Self-play with a network on graphics cards | Unknown with six players | Unknown | Unknown | Unknown | Two-player papers only | $0 for the toy version |
| 8 | Weak players in the training | **-6 to -122** (M, lab) | +45 to +231 at the bots it practised on | Easier to attack | No | Seven lab files | Don't |

### 1. The council: several pictures of weaker players

**This is the most promising new part I found today.** The bot plays its stored strategy. After it, a council of very different models of weaker players gets a say: made-up players, types learned from real hands, copies of single real people, and loose amateurs. For each move the bot could make, it deals the others hands that fit what they did, and plays the hand out many times with each model. It only leaves the stored strategy when **every** model says that another move wins more. That takes about 15 thousandths of a second.

I tried it at 16 kinds of weaker tables, on lab files with 10 card groups and with all 200. The models that know that kind of player were taken out first, or never existed.

| Who sits at the table | Gain over the plain file (M, lab) | The same with all 200 card groups |
| --- | --- | --- |
| Single real people, copied from recorded hands | +8 ± 2, or +9 ± 1 on a quieter measure | +3 ± 3, or +10 ± 1 on a quieter measure |
| Average players | +21 ± 4 | +21 ± 5 |
| A sensible tight bot | +15 ± 2 | +9 ± 3 |
| Our simulator's calling stations | +59 ± 8 | +38 ± 8 |
| Its other six kinds of tables | +17 to +23 | |
| Loose amateurs, two kinds | +35 ± 9 and +27 ± 9 | |
| Player types learned from real hands | +17 ± 5 | |
| Five unlike players | +12 ± 4 | |
| Players learned from professionals' hands | +11 ± 6 | |
| **Copies of our own file** | 0: it changed no move | |
| **Strong strangers** | +1 ± 1: it changed 1 move in 400 | +1 ± 1: it hardly ever acts |

**What I take from it:**

- **It gained at all 16 kinds of weaker tables.** Over our seven practice tables it adds 25 ± 3 to a lab file. For scale: B0 leads our full-size file by 14.6 there (M).
- **It mostly holds with all 200 card groups**, as at full size. Average players and calling stations stay beaten. For single real people my two measures disagree: +3 ± 3 in play, +10 ± 1 on the quieter one.
- **It adds to a better tree.** On a lab file with another tree it gained as much.
- **It doesn't need to remember anybody.** A version that forgets who it's playing does almost as well: +8 to +38 at the five kinds of weaker tables I tried. So the bot needs no file on any person. That's simpler, and it stays clear of the rule about notes on real players.
- **It's for weaker players only.** Against strong ones it does nothing useful. Among copies of its own file it changed no move in 73,755 hands. Among strong strangers it changed 1 move in 400 to 700, for +1 ± 1.

**Why must they all agree?** Because each model alone was a disaster somewhere. I built four readers that trusted a single model. Every one won big at the players it knew, and lost 22 to 303 at players it didn't (M, lab).

**What's not proven:**

- **Full size.** These are lab files. (Update, the same evening: tested on the full-size file, and it passed. At copies of single real people it's now +7 and +9 in play, ± 0.6. See `../council_full_size/RESULTS.md`.)
- **The size of the gain against real people.** Plan with +5 to +10, not +59. At tables of single real people it won 6.4 ± 1.5 over all my runs together, and 3 ± 3 on the finest cards.
- **B0 is still better against very loose players.** It beats our file by 171 at the loose amateurs. The council gets 23 to 58 there.
- **An opponent who knows how it works.** In a toy game such an opponent won far more from a bot like this than from a plain one (M).
- **Players who fake.** I had five players play weakly for 150 hands and then switch to our own strong file. In five such tests the council never clearly lost after the switch: +1 ± 3 to +19 ± 8 (M, lab). A cleverer faker is untested.

**The model of people itself is also new.** I built it from about 35,000 real hands. How surprised is each model by the moves of players it has never seen? Less is better (M).

| Model | Surprise a hand, compared with the learned types |
| --- | --- |
| A small network that copies single real people | 0.08 to 0.11 less |
| 8 types learned from real hands | 0 |
| My 300 made-up weak players | 0.13 more |
| Our own trained file | 0.20 more |
| The bots in our simulator | 0.23 more |
| Hand-written amateurs | 0.30 more |

So the bots we test with are a poor picture of real players. The learned ones should join the new exam.

All of this stays offline, with recorded hands and bots.

### 2. A new exam

**The best reason to change the exam came today.** I gave the bot a quick thinking step. It deals the others likely hands, plays each of its moves out 200 times, and leans towards the best one.

| Who else is at the table (M, lab) | Thinker minus the plain file |
| --- | --- |
| Five copies of its own file | **+32 ± 2** with 10 card groups, **+33 ± 4** with all 200 |
| Five relatives: another tree or another trainer, the same card groups | **+23 ± 3** and **+19 ± 3** |
| Five strong strangers: other card groups | **+5 ± 2** with 10 card groups, **-6 ± 3** with all 200 |

It also won the other way round: a plain file among five thinkers did 33 to 38 worse than a thinker in the same seat. So it would have passed our strength tests. But its win came from knowing our own file's exact mistakes, and a stranger makes other ones.

**All our strong test opponents sort cards the way our bot does.** With six players, our search has only ever met copies of itself and the bot tables. So on the day I wrote this nobody knew whether it helps against strong strangers. The test is read now (3, below).

**Nine straight answers about today's tests:**

| Question | Answer |
| --- | --- |
| Do we play enough hands? | For plain files yes, since your decision of 22 December. For bots that search, no: they're too slow |
| Is the maths of the error bars right? | For the luck of the cards, yes: I recomputed it from the raw hands. Two other errors aren't printed: the luck of which tables we chose, and the luck of a training run |
| Are comparisons fair and repeatable? | Yes. I replayed the reading of the judged search run and got the same file, byte for byte (M) |
| Are the opponents varied enough? | No. All our weak bots are one formula with different numbers, and all our strong ones sort cards the way we do |
| Do gains carry over to new opponents? | Some do. Reading odd bets better did. The 4,096M gain comes mostly from one table |
| Do linked hands make us too confident? | Once. The 1 December gate printed an error 31% too small, because its tables shared cards (M) |
| Are practice and exam kept apart? | On paper. But every number of the held-out bots lies inside the range of the practice bots (M), so it's nearly the same exam twice |
| Could cheaper tests be as reliable? | Yes, for attackers: stopping early when the answer is clear would cut their part of the big exam from about $134 to between $50 and $100 (E) |
| Can the scores hide weaknesses? | Yes, twice. At the bot tables, faulty search looks 3.9 ± 1.1 better than sound search (M, full size). Among strong copies it loses about 25 (lab). "Only the likeliest move" gained 2.5 among copies while an attacker won 254 more |

**One score hides too much, so the exam should ask three separate questions.**

| Question | Opponents | To pass |
| --- | --- | --- |
| Does it beat strong players? | **Strangers**: files that sort cards differently, and an outside bot | No more than 0.75 below today's best file, and no more than 0.75 below one fixed file that never changes. For a bot that searches, the limit is 3 |
| Does it beat weaker players? | At least three kinds of players: random bots, amateurs, and players learned from real hands. A new table every 300 hands | Not clearly worse at **any** kind |
| Is it hard to beat? | The two attackers we use now. For plain files, a trained attacker too | They win no more than today's limits, measured against the fixed file |

A new version is adopted if it clearly wins the first or second question and fails none. "Clearly" means 3.3 standard errors.

**Three honest warnings:**

- **It isn't stricter everywhere.** Today's rules ask for the same win twice on fresh cards. Mine asks once, with a higher bar. A lucky file would pass 1 time in 1,000 instead of 1 in 25,000 (E). In return, a file that's truly 1 better passes almost always, instead of 37% of the time (E).
- **For a bot that searches, it's still weak.** One that's truly 3 better everywhere passes about half the time (E). Searching bots are slow, so we can't play enough hands.
- **B0 stays as a bar.** Any claim that we beat weak players must beat B0's score at every kind of player.

This takes three of the four rule changes you've had waiting since 22 December, and leaves the fourth out: the fcpa6 attacker keeps its veto.

### 3. Search

Search is the project's own way of thinking at the table: it solves the rest of the hand like a small game.

**The paid test you launched last night is done, and search won** (M, full size, about $7.70):

| Version | One seat among five copies of its own file | At the seven bot tables |
| --- | --- | --- |
| Search in two-player pots only | **+8.0 ± 2.0** | +4.8 ± 0.7 |
| Search in bigger pots too, with the repair | **+10.4 ± 2.2** | not tested |
| The version from 13 December, with the fault in bigger pots | about -25 (lab) | +8.7 ± 1.2 |

**What it means:** the repair works, and search is worth having. By the plan's own rule it goes forward once the two attackers have been tried on it.

**What it doesn't mean yet:** that search beats strong strangers. The five others were copies, the same kind of test that fooled me today. There's a reason to hope. The quick thinking step hunts for one opponent's mistakes. Search looks for play that nobody can beat, so it should keep more of its win. But hope isn't a test.

**So I started that test.** It plays search against lab files with other card groups, on the free machines, and I wrote down how to read it before it began. It cost nothing.

**The answer (update, the same evening): search also beats strangers.** It won +4.3 ± 1.7 more than the plain file among strangers and +5.6 ± 2.6 among copies (M, lab, 49,000 deals). By the rule written down before, that counts as "it carries over". It's a yes, not a strong one, and it's on small lab files. The full-size exam still has to confirm it (`programs/x32/README.md`).

**Three faults are left,** all found with free checks (M, lab):

- **Too little thinking on the river with three or more players.** Today's setting gives up 13 ± 5% of the pot. Eight times more thinking takes 0.4 seconds and gives up 4 ± 1%.
- **It misreads weak opponents.** At four of our seven tables, its guess of their cards is worse than no guess at all. The quick thinking step reads people the same way, and that cost it over 100 at tables of average players. Search has never been tried there.
- **It reads a limp as a raise**, so it gives limpers hands that are too strong.

**What I'd do next:** wait with the search plan's next two paid runs. They're for today's file. Choose the tree first, then buy search's tables once.

### 4. A better base file

**The tree is the list of moves the bot knows.** It can't make a move that isn't on the list, and when somebody else makes one, it has to round it off. Today's tree lets only the small blind limp (just call before the flop), and it knows few re-raise sizes.

With the fast trainer I gave today's tree and seven others the same computing time, then tested them on the same deals (M, lab, one training each; I repeated one pair, and it came out the same). Every number is "other tree minus today's".

| What it adds | Size | Among strong files | At six weaker tables | Pot-size attacker wins | Odd-size attacker wins |
| --- | --- | --- | --- | --- | --- |
| Limps from every seat | 2.5 times | +1.2 ± 0.2 | 0 to +16 | **6 more** | 12 less |
| **That, and one more raise size in big pots** | 3.5 | +0.7 ± 0.2 | +2 to +11 | 2 more | 21 less |
| **Those, and raises that grow with the limpers** | 2.8 | +0.2 ± 0.2 | -2 to +9 | no change | 28 less |
| Limps from the last seats only | 1.2 | +0.1 ± 0.2 | **-23** to +1 | no change | no change |
| Three more re-raise sizes | 3.2 | +0.2 ± 0.2 | **-22** to 0 | no change | **88 less** |
| Last-seat limps and re-raise sizes | 3.8 | +0.2 ± 0.2 | **-51** to -3 | no change | **78 less** |
| Everything | 6.4 | -0.2 ± 0.2 | **-23** to +4 | no change | 60 less |

(Attackers' errors are 1 for the pot-size one and 5 to 8 for the odd-size one. "21 less" and "28 less" come from the project's own lab.)

**What I take from it:**

- **Against strong players, the choice of tree hardly matters.** That surprised me.
- **Letting every seat limp pays at weaker tables.** The cheap version, only the last seats, loses there.
- **More re-raise sizes are a trade.** The bot gets much harder to attack with odd sizes, but wins less from very loose players, at least after a short training.
- **Two trees are level or better on every test.** Both let every seat limp and add a raise size in big pots. The one whose raises also grow with the limpers is smaller and safer. The other may win a bit more at weaker tables. Three free lab trainings of each would settle it.
- **Everything at once isn't better**, and it's twice as big.

**The catch:** search needs its own tables, and they grow with the tree. For these two they'd be about 330 to 410 GB instead of 118. That fits a rented machine, not your Mac.

**More training on today's tree is nearly used up.** Four times more would add about 0.65 among strong players for $12 (E).

### 5. Two things that look great and aren't

**Thinking alone, with our own file as the only picture of the others.** Among copies it wins 33. Among strong strangers that's gone. At a table of average players it does 112 to 143 worse than the plain file (M, lab), because it believes that everybody plays like we do.

**Putting weak players into the training.** Seven small files got the same computing time as a normal one.

| Share of practice | At our bot tables | Among strong players |
| --- | --- | --- |
| 10% random weak bots | +45 | -6 |
| 25% | +77 | -20 |
| 50% | +204 | -122 |
| 50%, mixed in seat by seat | +231 | -96 |
| 10% players learned from real hands | +11 to +35 | -6 |

(M, lab. The errors are 1 to 6.) What it gains at weak tables, it pays back among strong players. Against single real people, the 10% files gained only 3 to 6. Even the smallest dose would fail the new exam's first question.

---

## D. Stop doing

| Stop | Why |
| --- | --- |
| Buying the big exam (S1b) as it's written | It can't be passed by the bot we have. Even with today's search win we're 9.8 ± 1.3 behind B0 at the bot tables (M). A failed try costs about $41, a full one $130 to $250 |
| The search plan's next two runs, for now | They'd buy search tables and attackers for today's file ($10 and $17 caps). A new tree means buying both again |
| Training against weak players | It pays back among strong players what it gains (section C, 5) |
| Any thinking step or opponent reader that trusts one picture of the others | It wins big where the picture is right, and loses up to 303 where it's wrong (M, lab) |
| Calling a win among copies a sign of strength | +33 ± 4 among copies was -6 ± 3 among strangers (M, lab) |
| Judging a big tree after a short training | The tree with extra re-raises started 7.5 behind and was within 1.0 ± 0.5 after enough training (M, lab) |
| More training on today's tree, and more card groups | Four times more training would add about 0.65 among strong players for $12 (E). Card groups cost only 0.3 to 0.4 on the turn and river (M) |
| New limp studies | The question is answered: limps from every seat are worth having at weaker tables, if two extra raises come with them (M, lab). Train that tree once instead |
| L3 in its current form | It acts only in two-player pots after the flop. That's a tenth of the money at the calling-station table (M). The test that stopped it took 3 hours and ran last, after 245 |
| Preflop search as a way to beat weak tables | -0.75 ± 0.56 at full size (M). Keep the code: in the lab it cut what the odd-size attacker wins by 85 ± 7 |
| The neural ladder (N0, N1) and growing the spot bank | Nothing in the next two months uses them. Keep one find: today the spot bank showed that the bot sometimes reads a bet as all-in when it isn't. Fixing that may be worth up to 0.75, and testing it is free |
| Free lab runs over 4 hours that hold up other work | About $43 saved, 5 to 9 days lost (E) |
| Sessions that stay open for weeks | Most of their effort goes into re-reading |
| One average over seven fixed bot tables as the headline | One table, the calling stations, holds half of the noise, and 79% to 95% of the 4,096M gain (M) |
| Long plans for small runs | About 2,900 words for every dollar of computing (M) |

---

## E. New roadmap

Three projects at a time, no more: **a stronger bot** (phases 1, 4, 6), **a better exam** (phase 2) and **the council** (phases 3, 5).

Times are calendar days with AI sessions working. All times and costs are estimates. The appendix has every step, how each result is tested, and what depends on what.

| Phase | Dates | What | Needs | Work and cost | Done when | Give up if |
| --- | --- | --- | --- | --- | --- | --- |
| **0. Decide and tidy** | 24 to 26 Dec | Your decisions (section J). Finish the limp runs. Park the side projects, one page each. Fix two bugs | Your OK | Half a day, $0 | Nothing is running that no phase needs | |
| **1. The faster trainer** | 26 Dec to 1 Jan | Build it into the real code, with its tests | 0 | 2 to 3 days, $2 to $5 | Same answers as today's trainer on exact games. At full size it matches our 1,024M file with at least 4 times less computing, and the attackers win no more | Under 2 times at full size: keep it for the lab only |
| **2. New exam and test job** | Beside phase 1 | Bot tables in the fast engine, three kinds of weaker players, strong strangers that sort cards differently, the outside bot | 0 | 4 to 5 days, $8 to $18 | It repeats the 4,096M result. Known bad bots fail, today's thinking step among them. Known good ones pass | It passes a known bad bot: fix it before use |
| **3. Two entry tests** | 23 to 30 Dec | **Both passed on 23 December.** **a.** Search against strong strangers, on lab files. **b.** Today's council, unchanged, on our full-size file, with and without its memory | 0 | 1 day, $1 to $3 | **a.** Search gains at least 2 standard errors from strangers. **b.** The council loses at no kind of player left out of its models, and nothing among copies or strangers | **a.** No gain: phase 6 is off. **b.** It clearly loses at one kind, twice |
| **4. Choose the tree, train once** | 2 to 8 Jan | Three free lab trainings each of the two best trees. Then one full-size training of the winner | 1 and 2 | 3 days, $5 to $25 | The new file passes the new exam | Neither is stronger, or as strong and harder to attack |
| **5. The council in the real code** | 2 to 9 Jan | The code with tests, then the new exam. Memory only if phase 3 shows that it pays | 2 and 3 | 4 to 6 days, $5 to $15 | It passes the new exam, and players who fake weakness can't make it lose | It fails the exam twice |
| **6. Search on the new base** | 8 to 15 Jan | Only if test 3a passed: more thinking in big pots, better card reading, search tables for the new file, then one paid test | 3a and 4, and the base stays fixed | 3 days, $0 or $20 to $45 | It beats the plain file in the new exam | It fails the free checks twice: ship without it |
| **7. Put it together** | 15 to 23 Jan | The full exam, once | 4, 5 and 6 | 2 days, $30 to $60 | It passes all three questions | It fails one: ship the best single part |
| **Side bet** | After 15 Jan | Three-player Leduc with the new self-play methods | | $0 | It beats our table solver at equal computing | It doesn't |

**Total:** about $50 to $170.

---

## F. The five changes to make first

1. **Replace the big exam before anyone buys it, and put real strangers in it.** It decides what everyone works on. Today's version asks the wrong question, and its strong opponents share our bot's mistakes, so it can pass a bot that has gained nothing.
2. **Build the faster trainer into the project.** It removes the longest wait we have. It makes strangers for the exam cheap, and it lets us train the better tree. Two to three days.
3. **Test the council on our full-size file.** One day and $1 to $3 decide whether the best new part of this audit is real. If it is, it earns more against weaker players than search did, and needs no new training. Done the same evening for about $2.50: it's real.
4. **Play search against strangers before it gets another dollar.** Done the same evening, and search passed. That test decided whether the $27 that the search plan asks for next, and the $20 to $45 after that, make sense.
5. **Three projects, short sessions.** Most of our time goes into waiting and into things that nothing uses yet. Fix the launch tool on the same day, because it still writes the faulty search setting.

---

## G. How I tried to prove myself wrong

| What I believed | The strongest attack | What happened |
| --- | --- | --- |
| A quick thinking step is the biggest gain of the audit | Let it play strong files that sort cards differently | **The attack won**, at the very end of the audit. +33 ± 4 among copies became -6 ± 3. It's out, and the exam changed |
| One model of weak players is enough | It only knows bots shaped like mine | **The attack won.** On a better file it lost 38 to 91 at a table it didn't know. Now several models must agree |
| The council wins because it reads people | Take away its memory of the session | **The attack won.** It does almost as well without. That makes it simpler |
| The council only works on coarse lab files | Train two files with all 200 card groups and repeat it | It held for average players and calling stations. For single real people it's less clear: +3 ± 3 in play, +10 ± 1 on the quieter measure |
| Bet sizes are a closed question | Only the turn and river were ever measured | **The attack won halfway.** More sizes make the bot much harder to attack, but hardly change its strength |
| A better tree is the biggest lever | Train seven of them with equal computing | **The attack won.** Among strong files they gain 0 to 1.2. It's worth one more training, not more |
| Weak players in training could do the same job | Test them on other kinds of players | **The attack won.** Seven files, all paid it back among strong players |
| The new trainer is 37 to 80 times faster | That's early in training, against the slower of our two memory layouts | Half right. Late in training, against the faster layout, it's 24 (M, one run). With an attacker as the judge, the early lead was smaller: 15 to 21 |
| We can go three times faster | Faster computers don't make decisions faster | Cut to 1.5 at the same work. The rest is doing fewer things |
| Limps are worth 4.6 among strong players | I went back to the source | **I was wrong.** It was measured at bot tables. With two extra raises, limps are level to +1 among strong files, and up to +9 at weaker tables (M, lab) |
| B0 leads only because it was tuned on our bots | Let it play others | Mixed. It also wins big from amateurs I wrote. Against players learned from real hands it's level with our file (+2 ± 15) |
| Another team fixed the same two search faults and went from -15 to +9 | Their fault was in two-player pots, ours is in big ones | Dropped as evidence |
| The new exam is strict | It asks once instead of twice, and is weak for searching bots | True. The report now says so |
| The new exam is sensible | I built it after seeing the cases it must judge | True. Its first use is a trial run that decides nothing |

**Two separate reviewers attacked the draft.** One checked 149 claims against the files: 90 held, 36 needed a caveat, and 21 weren't supported as worded. I fixed them. The other attacked the plan and changed it.

**What an outside expert would still criticize:**

- Almost everything is measured against bots we wrote.
- Most of today's new results come from small lab files, often one run each.
- The real hands are from 2009.
- Nobody outside the project has checked our work with their own bot.

---

## H. If I started from scratch today

1. **Write the exam first**, with players learned from real hands, strong strangers and one outside bot.
2. **Build the faster trainer in week one**, and use it to choose the tree before the first big training.
3. **Train one good base on a rented machine**, and stop there for a while.
4. **Add search for two-player pots**, checked against nearly perfect solves and judged among strangers from day one.
5. **Run two or three projects at a time**, one page each.

I'd keep the engine, the solvers, the attackers, the cloud tools, and the habit of writing rules down before a run. I'd skip most of the two-player gates, the limp ladder, preflop search, L3 and the neural ladder.

---

## I. What I don't know

- **How strong the bot is against a strong outside six-player bot.** Nobody has measured it. A free one exists.
- **Whether search beats strong strangers.** I'll know tonight.
- **Whether the faster trainer keeps its lead** at full size, on 64 cores. In the lab, two attackers lean slightly against its files.
- **Whether the lab's best tree is also the best at full size**, and whether search's tables still fit in memory with it.
- **How much reading opponents gains against real people.**

---

## J. Decisions I need from you

**The owner said yes to all ten on 23 December 2026.** After an outside review the same day, four things changed: `OUTSIDE_REVIEW.md`. Number 6 is not carried out: the second test stays.

| # | Question | My answer |
| --- | --- | --- |
| 1 | Replace the big exam (S1b) with the three-question exam, strangers included, and build it for up to $18? | Yes |
| 2 | Build the faster trainer, choose a better tree with it, and train that tree once at full size, for up to $30 in all? | Yes |
| 3 | Test the council on our full-size file (cap $5) and, if it passes, build it for offline play? | Yes |
| 4 | Merge the three finished pieces that are waiting (L3, neural ladder, spot bank), then pause those projects and new limp work? | Yes |
| 5 | Allow up to $75 a week of cloud spending, $25 a job at most, to test ideas? Adopting a version keeps its own rules | Yes |
| 6 | Ask for one clear win instead of the same win twice? This changes a rule in CLAUDE.md | Yes |
| 7 | Add the trained attacker (BR6) as a pass or fail check for plain files: at most 5 more than it wins from the fixed file? | Yes |
| 8 | Use recorded hands again, offline only, for test opponents and research? That work was shelved | Yes |
| 9 | Save this audit's evidence and test programs in the project's research folder? It's public, so without the usage figures | Yes |
| 10 | Hold the search plan's next two paid runs ($10 and $17 caps) until the new base file exists? | Yes |
