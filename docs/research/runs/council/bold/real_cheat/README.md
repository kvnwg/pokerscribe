# How much can a realistic cheat take? ($0)

**Status, 30 December 2026, 00:10 UTC: his file is trained, his notes are written, the strikes play.** Nothing here adopts anything or changes a gate. How safe is safe enough is for the owner to say.

**Like you're five.** All our figures so far are for a cheat who has stolen our robot's whole brain. Nobody has: it is locked away. So we now build a second cheat. He is just as clever and knows how our tricks work, but he has to guess our brain from his own robot, which he trained himself. We let both cheats play the same cards and see how much less the second one takes.

## The two cheats

| | The perfect cheat | The realistic cheat |
| --- | --- | --- |
| Our strategy file | has it, every number | doesn't. He has one of his own, of the same strength |
| How the council works: its words, prices, accounts, gate, models | knows it all | knows it all |
| What our councils have written down about him | knows it | works out what councils on *his* file would have written down after the same hands |
| When he strikes | plays his best against our councils | plays his best against councils on his file. Ours sit there |
| Before the flop (`trap6`) | plays our file | plays his own file |

**Where he is still better off than anybody real,** so his figures are on the high side too:

- He knows the salt (our council's private dice), our exact settings, and on paper when each council is open and what its account holds.
- His notes come from chairs at our table: a council on his file that sees our cards listens there.
- His file has the same bet sizes, the same trainer and the same number of card groups as ours.
- At weak tables he knows the four weak players exactly.

## The files

Lab files, as for the earlier prices: six players, 100 blinds, 60 card groups a street, 40 minutes of the fast trainer on 4 cores.

- **Ours:** the file of `../safety/` (19.0 million rounds).
- **His:** other card groups (their own seed), other cards in training (seed 1,320,370), as long: 23.5 million rounds, because nothing else ran beside it. If anything he is a little stronger than we are. So he sorts hands differently, as the strangers in the exam do.

**How alike are they?** The answer must hang on that: with the same file he is the perfect cheat. `examples/nearness.rs` says at how many decisions, by weight, two files would make another move (deals 1,320,371). The manager can run it on the real file and the real strangers' files, and see whether our two lab files are more or less alike than those.

**Measured at 23:56 UTC** (400 sessions of 50 hands, `near.txt`): on so much of their chances the two files make another move.

| Before the flop | Flop | Turn | River |
| ---: | ---: | ---: | ---: |
| 4.8% | 16.1% | 16.5% | 16.2% |

**The real file and the two real strangers** (the manager's measurement, told on 30 December at 00:13 UTC, the same command with 100 sessions; those files aren't on this machine):

| | Before the flop | Flop | Turn | River |
| --- | ---: | ---: | ---: | ---: |
| The lab's two files | 4.8% | 16.1% | 16.5% | 16.2% |
| The real one and `small` (coarser cards) | 13.7% | 27.0% | 28.4% | 30.1% |
| The real one and `second` (another training, its own card groups) | 10.8% | 28.2% | 27.3% | 29.7% |

**So real strangers are about twice as unlike our real file as the lab's two are unlike each other.** Whoever plays from such a file should read us worse than the lab's cheat does, and the ratio below should then be on the high side. That is reasoned, not measured: nobody has dealt the strikes with a file that is farther away.

```bash
cd engine && cargo build --release -p council --example nearness
target/release/examples/nearness --file 'OURS.bps?tables=OUR-GROUPS&read=never-all-in+near-all-in&map=1' --his 'STRANGER.bps?tables=ITS-GROUPS&read=never-all-in+near-all-in&map=1' --seed 1320371 --sessions 400
```

## 1. What a strike wins

As in `../safety/README.md`, step 1b, and **on the same cards**: deals 1,320,363, 300 a session from all six seats, notes after `small:1`, all accounts full (credit 900).

| | Five of ours | One of ours alone among weak players |
| --- | --- | --- |
| Ways | today's, `agreed`, `agreed` with `pull=1:1:0.03` ("fitted") | the same three |
| Strikes | `trap-all` (the worst on the real file) and `trap6` | the same two |
| Both cheats | on the same deals and the same notes | on the same deals and tables |
| Sessions | 16 (fitted 8) | 8 a kind, three kinds, table 1,320,368, deals 1,320,369 |

- The perfect cheat's `trap6` at today's and `agreed` was already dealt for `../safety/`, unread until now. The first 12 sessions at `agreed` were whole before this plan, the last 4 were running.
- **Fitted has notes of its own,** because its models are fitted while somebody acts weak.
- Last, if there is time: `trap-all` after `gives:6` at `agreed`, 8 sessions.

**What counts:**

- **More from the council:** what a cheat wins a hand at open councils less what *the same cheat* wins at five plain files, divided by the share of councils that are open.
- **Worth:** that, less how far this strike is behind the best thing the same cheat can do at plain files: his `trap6`, his `trap-all`, or just playing the file he has (which wins about nothing against ours). Never a bonus.
- **The ratio:** the realistic cheat's worth over the perfect one's, on the same sessions. Error: leave one session out at a time.
- **The main figure** is `trap-all` at `agreed` with five. The rest stands beside it. **If the perfect cheat's own worth isn't two errors above 0, no ratio is given,** only the two figures.

**Stops:** a first ratio is told after 8 sessions, and the last one after 16, whatever it says. A stop because of the clock is written down as one. Nothing is decided by either.

## 2. What acting weak costs him, and what is booked for it

300 hands a session at five plain files of ours, 600 sessions (seed 1,320,364), and at one of ours among weak players, 100 a kind (seed 1,320,365). Who sits there: the perfect `trap6` and bookkeepers (a booked blind worth 0.5 and 1), the realistic ones, and somebody who just plays his file.

- The realistic bookkeeper reckons what a move would book *if his file were ours*. **What is really booked is reckoned with our file.**
- So we see what a booked blind costs each of them.

**And with a gate that rises** (added at 00:13 UTC on the manager's question, before any result was read): a new word, `rise=0.02`, will ask for 0.02 more certainty (the logarithm of the odds that he isn't like us) for every hand that we have seen of him. How much more must he act weak to stay open? 100 sessions of 300 hands at seed 1,320,364 with one chair that keeps notes and never acts on them: how sure it is of each kind of cheat hand by hand, so how many hands are open with the usual line (2.94) and with the rising one, and what each way of playing costs him.

## 3. On paper: his best plan for a whole session

`../safety/paper.py`, 300 hands, the middle and the upper 95% bound, each cheat with his own strikes and his own way of paying, in bb/100 more than he would win from our plain file. Beside it what he wins in all.

| Council | Words |
| --- | --- |
| Today's | `pays=0.06&credit=7.5` |
| `agreed` at 0.19, the usual counting | `pays=0.19&credit=7.5&agree=off&bluffs=agree` |
| The candidate | today's with `bold=0.19:1:agreed` |
| The new rule | `agreed` at 0.19 with `copies=2&counts=now&credit=60` (`../../alone/README.md`; for five of ours the paper takes 0.95 a hand each) |

Then the same with the real file's strikes, times the lab's ratio. **That is a guess, not a measurement,** and it says so.

## Choices that may hide something

| Choice | What it may do | What tells |
| --- | --- | --- |
| Two lab files, trained for 40 minutes | Little practice leaves chance in a file, so the two could have been farther apart than real ones | `nearness`: they are nearer, about half as far |
| One file of his | Another one may be nearer or farther | A second one, if there is time |
| He believes his picture | Somebody clever would notice where we play differently and correct it over many hands | Nobody here. It makes the realistic figure too low |
| `small:1` was acted on our file | The hands were already dealt, and both cheats strike after the very same ones | Part 2, where he acts weak on his own |
| Notes that stand still | As in all strikes before | |

## The programs

New words, for measuring only, nothing in the engine itself: `strike --his FILE --his-notes NOTES`, `warm --his FILE --his-out NOTES`, `lone --his FILE`, `planner --his FILE` (what a cheat takes our file for), `nearness`. **Checks before the first counted hand** (practice seeds): a cheat whose own file *is* ours must win the same rows to the last digit as the perfect one, and the listening council must not change a hand at the table. Both hold for the strikes at both ways, for the bookkeepers and for one of ours alone (23:00 UTC). The listener's notes are ours but for what an account was charged: at most 0.48 of about 900 blinds, because it never makes a decision itself.
