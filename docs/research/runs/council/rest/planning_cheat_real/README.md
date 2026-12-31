# Planning ahead and the cheat, on the real files ($0, the rule was written at 17:04 UTC on 30 December 2026, before its first hand)

**Like you're five.** Our robot has learned to ask itself "and what will I do after that?". Against real weak players that wins three times as much as anything else we tried this week. But somebody may only pretend to be weak, and then play as well as he can. How much more does he get from the robot that plans?

**Known.**
- Planning ahead (`ahead=12:2`) wins +33.1 ± 2.5 bb/100 more than our best bot's council from five weak ones ([`../PLANNING_BUILD.md`](../PLANNING_BUILD.md)). That page calls it a lab figure. It isn't: its shares played the real file, and 608 rows of our best bot in it are the same to the last digit as those of [`../fifth_real/`](../fifth_real/README.md).
- The fifth plan (`plans=file`) gave a cheat about 0.12 blinds a strike more, and the price that makes up for it eats half of what the plan wins ([`../fifth_cheat.md`](../fifth_cheat.md)). So a dearer hand is no good answer for a bolder council.
- A lock is a better one: `fits=10:RATE` asks whether any of our four kinds of weak players explains somebody. Real weak players are explained, a striker isn't, and at the exam's three kinds even its tightest line costs nothing that can be seen ([`../../alone/told_cheat/upper/`](../../alone/told_cheat/upper/README.md)).

**So planning goes behind that lock** (`trust=10:RATE`, new, `engine/crates/council/src/agent.rs`): our bot plans ahead only while a weak kind explains everybody still in. Against anybody else it is to the letter what it is without planning. No door is shut by it, so it never plays less than our best bot, and somebody who strikes soon meets our best bot as it is today.

**What is asked here:** what is **one strike** worth to him, in blinds a hand, at our best bot's council (`trim`) and at the same one that plans ahead (`ahead`)? How many strikes the lock lets him have is asked elsewhere (`../../alone/told_cheat/third/` and `fits/`, on claude/one-bot-1 and claude/bold-safety-1).

**What is played** ([`strike.sh`](strike.sh)): the strikes of [`../fifth_cheat_real/`](../fifth_cheat_real/README.md), with `ahead=12:2` in the place of `plans=file`. One of ours, the cheat, and four others: the same strong stranger four times (`small`, `second` or the outside bot), or four weak ones of one kind (`formula`, `amateur`, `learned`). He hides for 60 hands, then he strikes in 16 deals from each of his six seats (`trap-all`). Three cheats: the perfect one, who has our file; the wild one, who bluffs wildly before he strikes; the clever one, whose file is his own. Both councils on the same deals, with an account that always covers the hand and without any lock, so that every hand is a strike.
**One thing is new:** he asks our council what it plays with every hand that it may hold, and one that plans ahead takes minutes to answer that for a single deal. So he has 100 of our 1,326 hands in mind, drawn anew for every hand, and forgets those that have become unlikely, 2% of what we may hold at a time (`--sample 100`): at both councils and at our plain file alike. He strikes a little worse for it. And both councils have the same notes on everybody, those that our best bot's took while he hid (`--notes first`), so all that differs is how they move.

**The evening of 300 hands** ([`read.py`](read.py)): strikes that the lock lets him have x the worth of one. At the told door all of a strike counts, at our best bot's own door only what it is worth more than there. The strikes: what the two sessions that attack the lock find for each line; until then the simple count: he who strikes at everything costs the kind that explains him best 1.24 bits a hand, and the lock lets him spend 10 + RATE x 300.

**The rule, read once when all machines are whole.** It is the lock's own ("his side"): an evening gives him at most **5 bb/100 more than from our best bot** by the middle figure, and at most **7.5** with two errors on top. The three cheats together decide it, on the same deals, every table the same; and none of the three by himself may be over 7.5 by the middle figure.

1. For each of the lines 10 + 0.3, 0.2, 0.15 and 0.1: does it hold at the told door (all of a strike counts), and at our best bot's own door (what it is worth more than there)?
2. The exam of this evening waits for this reading. Each of its two forms gets the loosest of the four lines that holds at its own door. If none holds at a form's door, that form doesn't plan ahead in it.

**Changed at 17:47 UTC, before anybody had opened a row:** a block takes about 35 minutes on the machines, not the 12 that I had measured here, so 50 minutes give one block and errors about twice as large as planned. Every machine therefore plays **two** blocks: when its share ends, the same start line once more, which plays one block and stops. The reading moves to about 18:45 UTC. The rule stays as it was written.

It adopts nothing: how safe is safe enough is the owner's to say, with these figures. Cards: 1,321,841 (the hands in which he hides) and 1,321,842 (the strikes); practice 1,321,859 and 1,321,860. People beside him by 1,316,671 from session 193,000 on.

**The start line,** on any free machine with `five`, `small` and `second` in their small forms (the outside bot's group needs `five`, `second` and the outside bot):

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=K/N STRANGERS="formula amateur learned" BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/rest/planning_cheat_real/strike.sh
```

It begins no block that wouldn't end within 50 minutes, plays at least one each time it is started, and pushes its rows unread; `strike.sh look` says what it is doing. Its last headline: "PLANNING AHEAD AND THE CHEAT ON THE REAL FILE, MACHINE K OF N (...): ALL ITS ROWS ARE THERE".

**What this can't say:** somebody who keeps coming back under new names (for that a late name isn't planned against for 30 hands, `LATE`); our bot with its thinking; a cheat with all 1,326 hands in mind; the strong player in costume, who plays well and limps now and then ([`third/`](https://github.com/kvnwg/pokerscribe/blob/claude/one-bot-1/docs/research/runs/council/alone/told_cheat/third/README.md)): he doesn't strike, and he is asked there.
