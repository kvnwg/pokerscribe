# The council on the outside bot's file B

24 December 2026, $0. **Status: the council pays on B. At the three weak kinds it wins 14.3 ± 0.9 bb/100 more than plain B** (section 4), played on B's real file with our own reader.
Nothing is adopted by it. One check of that figure is still running. The older page, for the way through B's server, is in this file's history.

**Three things to know:**

1. **The council needs nothing from B that our reader can't give**, and the reader even says where B has no stored answer.
2. **Those gaps are now treated.** Without that, the council takes a good player for a weak one. At the exam's weak tables they are rare
   (0.23 to 0.29% of our decisions), at a table of calling stations a third.
3. **One point of the treatment is different from what I had proposed.** Writing nothing into the notes about a hand with a gap was worse than writing
   it down with the gap counted in the player's favour (section 3).

## 1. What the council asks of the file underneath

| It asks for | When | Does the reader give it? |
| --- | --- | --- |
| The chances of the hand we hold | At each decision of ours | Yes |
| The chances of **every** hand at another player's move ("would a copy of our file have done that?") | With memory always, and again when the hand is over | Yes, all of them in one question |
| The chances of one hand after the other, while copies of the file play the hand out (the hedge) | When all kinds of model want another move | Yes |
| Whether an answer is stored at all | Wherever it asks one of the first two | Yes, new: `Reader::unstored`. Our own files always have one |
| The betting tree and the card groups | Never | Not needed |

## 2. What is different about B

| | What it means for the council |
| --- | --- |
| **Other bets in its tree** (before the flop 40, 60, 100 and 200% of the pot, after it 50 and 100%, and all in) | Nothing to change. The council tries its own list of sizes on any file. The reader reads a bet that isn't in B's tree as B does, for each seat by itself |
| **Its own card groups**, 200 a street | Nothing to change. The council asks about hands, never about groups |
| **Situations without a stored answer.** B plays a simple rule there | The one real difference: section 3 |
| **After a move of the council B is off its own path**, and so are all copies in the hedge | Hardly anything: 0.2 to 0.4% of the council's decisions are in a gap, and as many of plain B's in the same sessions |

**What the hedge's "copies of our own file" are now: copies of B, the rule included.** That is right, because B and a copy of it really play the rule. Only where the
council asks "was that one of us?" does a gap mean something else.

## 3. Where B has no stored answer

There the bot counts 400 random endings against the price and makes one move. The council would read that as "our file always makes this move here, and never
another one". A strong player who doesn't follow the rule to the letter then looks unlike us, the gate opens, and an attacker can choose such spots.

**The treatment** (`engine/crates/council/src/gaps.rs`; on by itself for B, and our own files have no gaps, so nothing changes there):

1. **A gap never speaks against anybody.** For the gate and the notes, a move in a gap counts as if our file would surely have made it, whatever it was. However somebody
   fills B's gaps, the gate can't open on them because of that more often than it says it does (1 in 20).
2. **The council is quiet.** B's own move is made if our own hand has no stored answer, and for the rest of the hand if at a move of a player still in more than
   one in twenty of the hands that player could hold had none.

**Why not "write nothing into the notes"**, as I had proposed: such a hand usually says "like our file", and that was then lost. On the toy with the hole
(five players who play exactly our file as it would be without the hole; 40 sessions, 200 players, cards 1,317,111):

| How often the gate is open against them after | 25 hands | 50 | 100 | 150 | 300 |
| --- | --- | --- | --- | --- | --- |
| The rule taken at its word (`quiet=off`; the older run, 120 players) | 27% | 31% | 63% | 83% | **94%** |
| Quiet, and nothing written down (my proposal) | 0 | 1.0% | 0.5% | 0.5% | 0 |
| **Quiet, and written down with the gap in the player's favour (built)** | 0 | 0 | 0 | 0 | **0** |
| Only the first point, never quiet (`quiet=1`) | 0 | 0 | 0 | 0 | 0 |

**How often it happens on B** (`council/examples/gaps.rs`: plain B plays, and every hand is read again. Weak tables 1,316,638, cards 1,317,130):

| Table | Our decisions | Our own hand has no answer | Quiet for another's move, at 1 in 100 | At 1 in 20 | At 1 in 5 | Quiet in all, at 1 in 20 |
| --- | --- | --- | --- | --- | --- | --- |
| formula | 41,757 | 0.29% | 0.21% | 0.18% | 0.18% | **0.32%** |
| amateur | 43,342 | 0.23% | 0.19% | 0.17% | 0.13% | **0.28%** |
| learned | 42,205 | 0.23% | 0.15% | 0.14% | 0.13% | **0.24%** |
| five copies of B | 47,806 | 0 | 0 | 0 | 0 | **0** |
| five calling stations | 10,455 | 33.1% | 34.1% | 33.6% | 32.4% | **35.1%** |

- **So "one in twenty" is no longer a guess, it just doesn't matter:** at the weak kinds, one in a hundred or one in five would silence the council in nearly the same
  decisions. A player either moved in a gap for most hands or for hardly any. And since point 1 holds below the line too, no share makes the gate unsafe.
- The other session counted the same through the server: 0.29, 0.25 and 0.17% of B's decisions.
- **What it leaves lying:** being quiet doesn't mend B's rule. At a table of calling stations a third of B's decisions come from it. That is a matter of the base, not of the council.

**For the second version of the council ("pays first"): one place says "this hand doesn't count", `Council::hand_counts`.** It is asked before any gate, so it doesn't matter
which gate there is. An account has to ask it once the hand is over, with that player's `Reading::gap`, and book nothing if it says no. One thing is left for them: a hand whose cards are shown can
have met a gap even if few others did. An account that books by the shown cards should also ask `File::unstored` for exactly that hand.

## 4. The trial

**Written before it ran.** The council as it is frozen in #351 (with memory, hedge 0.3) against plain B, at the three weak kinds, tuning tables 1,316,636, cards 1,317,191
(both unused so far), 167 sessions of 300 hands a kind.

```
lab --file 'plcp:WEIGHTS/B-local-2e10.plcp?tables=DATA/buckets-200' --arms 'salt=1&home=seat' --table KIND \
    --tables 1316636 --seed 1317191 --sessions 167 --hands 300 --price 60 --threads 4 --out trial-KIND.csv
```

`KIND` is `formula`, `amateur` and `learned`; `lab` is the council's example of that name. The same command gives the same rows on any machine and any number of threads.

- **Read is *priced*, the average of the three kinds, by session.** The council pays on B if that is above 0 by 2.5 standard errors. Expected error: about 1.0, as in #351.
  Nothing is adopted by it.
- **Time: about 45 minutes on 4 cores, $0.** Measured: 20 core seconds a session with the pricing.
- **Don't expect the +16.4 ± 0.5 of #351.** That was on a lab file, which is far weaker than B. In the 24 sessions that measured the time (tables 1,316,638, cards 1,317,130) the
  council was at +1.6 ± 3.8. That is far too few to read, but it isn't a hint of 16.

### The result: it pays

501 sessions of 300 hands, 47 minutes on 4 cores. bb/100, the council minus plain B, one standard error (`council_on_b/trial/`, `read.py`):

| | Priced | In chips | Moves changed |
| --- | --- | --- | --- |
| formula | +14.8 ± 1.4 | +13.5 ± 2.0 | 4.6% |
| amateur | +16.0 ± 1.7 | +15.9 ± 2.2 | 4.2% |
| learned | +12.0 ± 1.3 | +9.6 ± 2.1 | 4.1% |
| **The average, by session** | **+14.3 ± 0.9** (z 15.4) | +13.0 ± 1.3 | |

- **By the rule above it pays on B**, and the chips say the same as the pricing. No illegal move in 423,000 decisions.
- **It is nearly what the council wins on our lab file** (+16.4 ± 0.5), and at the top of what `AS_BASE.md` had assumed "on any file" (11 to 14). I had warned not to expect that. The
  warning was wrong.
- **With `claude/outside-weak-1`'s figure:** plain B is 0.68 ± 0.32 behind R4 at these kinds, so the council on B would be some 13 to 14 ahead of plain R4 there. That is a sum, not a match.
- **What it doesn't say.** These are three kinds the council was chosen with, on tuning tables. It says nothing about strong players or attackers: the faker of #351 (+18.4 ± 4.3 for
  somebody who has our file and knows the rule) hasn't been tried on B.
- **Where it ran.** The plan was for the reader's session to run it. This session still has B's file from its first job (checksum checked again), so it ran here. The first four sessions
  played again on 2 threads gave the same rows, so anybody who runs the command should get them too.

**A check, written before it runs.** The 24 sessions that measured the time had said +1.6 ± 3.8, about three errors below the trial. That may be luck, or something may differ between the two (the reader
listed its moves in another order then, and the tables were others). So the same seeds as then are played on with the trial's program: tables 1,316,638, cards 1,317,130, 88 sessions a kind. The first
8 are read beside the old ones. **The 80 new ones are the check:** if their priced average is within 2.5 errors of the difference from +14.3, the early figure was luck. If not, the trial isn't to be used before
the cause is found.

## 5. What is built, and what isn't

| | State |
| --- | --- |
| The council on our reader, by name: `council:plcp:FILE?tables=DIR&...`, for the exam, the arena and the attackers (`search lbr6`) | Built |
| The treatment, with tests on the toy with the hole and on a made-up file in B's format | Built |
| Nothing changes on our own files | Checked against #351 on a lab file: the same rows to the last digit in 16 sessions with memory, without, and without a salt (again after the last merge); the same 40 deals of fcpa6 (before it) |
| Tests of the arena, council, exam and outside crates, search's own and the new one on the name | 220 pass, 2 are the usual slow ones left for the night |
| Speed (the trial, 4 threads) | A decision takes 6 to 12 ms in the middle and 42 to 78 at 99%. 3 of 209,000 took more than 250 ms, the slowest 275. The notes are 32 to 54 ms more for each decision. The higher figures are from the first kind, when tests ran beside it |
| The trial | Played: +14.3 ± 0.9 |
| **Next, in this order** | |
| 1. fcpa6 against plain B, with R+'s play before the flop | Needs the cut from the next paid run (`AS_BASE.md`) |
| 2. The exam's settings file for the council on B | It pays, so this can be written. #359 has the kit for the council, #362 for B |

**Where the code is.** On the reader's branch, which isn't on main yet. Until this has a branch of its own it lies here as a patch, one commit (the raw output is in `council_on_b/results.txt`):

```
git checkout -b claude/council-on-b origin/claude/outside-reader-1       # 8f15c2d2
git show origin/claude/outside-base-1:docs/research/runs/outside_bot/council_on_b/council-on-b.patch | git am
```

- **The reader's branch has the name `council:plcp:` too, but without the treatment of the gaps.** This patch replaces it.
- **Found on the way:** the reader's plain `plcp:` name let a table with an ante through, though its comment says it doesn't. The patch refuses it.
- **The freeze:** `FROZEN.md` names the whole `engine/` folder. On our own files not one move changes, so the version is the same; but the folder isn't, and the freeze needs a line
  about that when this is merged.

**What left this pull request:** the council's way through the server (`council/src/outside.rs` and its test), the two programs that counted its questions, and the first trial of the
treatment. The adapter for the attackers and the exam's `outside:` arm stay, because the reader was checked with them.
