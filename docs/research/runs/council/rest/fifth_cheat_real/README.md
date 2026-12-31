# The fifth plan and the cheat, on the real files ($0, the rule was written at 16:34 UTC on 30 December 2026, before its first hand)

**Status, 17:32 UTC: STOPPED before its end and never read.** Planning ahead (`ahead=12:2`) won three times as much as the fifth plan the same hour, so the fifth plan doesn't sit in this evening's exam, and the machines went on with the same question for planning ahead ([`../planning_cheat_real/`](../planning_cheat_real/README.md)). Nobody has seen a figure of these rows. They lie on the machines' branches, in case the fifth plan is wanted again.

**Like you're five.** Our robot has learned to picture how a hand goes on when it plays by its own good book. Against real weak players that wins more. But somebody may only pretend to be weak. Does the better picture give the pretender more, too? With small practice books he got a little more. Now the same is asked with the real book.

**Known.**
- With the fifth plan (`plans=file`) our best bot's council wins +11.0 ± 2.1 bb/100 more from five weak ones ([`../fifth_real/`](../fifth_real/README.md)) and +6.05 ± 1.05 more at mixed tables on top of the told form ([`../fifth_mixed/`](../fifth_mixed/README.md)).
- With the lab's files a cheat got more from it in five of six boxes among strong players, about 1.3 bb/100 an evening, and the wild one's +2.5 ± 1.3 was over the limit of 2 ([`../fifth_cheat.md`](../fifth_cheat.md), read at 16:25 UTC). A dearer hand holds there by count: `pays=0.28` or 0.30 in place of 0.19.
- **What that page couldn't say:** beside weak players, where our council is open to him nearly all evening. A little more in each hand is a lot there.

**What is played** ([`strike.sh`](strike.sh)): the strikes of [`../../alone/told_cheat/`](../../alone/told_cheat/README.md), on the real files. One of ours, the cheat, and four others: the same strong stranger four times (`small`, `second` or the outside bot), or four weak ones of one kind (`formula`, `amateur`, `learned`; people that no strike has met). The cheat hides for 60 hands, then he strikes in 300 deals from each of his six seats: `trap-all`, the best attacker so far. Three cheats: the perfect one, who has our file; the wild one, who bluffs wildly before he strikes; the clever one, whose file is his own (`second`). Two councils on the same deals: our best bot's (`trim`), and the same with the fifth plan (`file`), both with an account that always covers the hand. So what is measured is what a hand with an open council is worth to him; how many he gets comes in afterwards, by the price.

**The evening of 300 hands** ([`read.py`](read.py)):
- **Among strong strangers** our untold council may be open to him in 10.5% of the hands at the price of 0.19, in 8.2% at 0.25, in 7.4% at 0.28 and in 6.9% at 0.30 ([`price.txt`](../fifth_cheat/price.txt)).
- **Beside weak players** only the credit counts: 60 blinds cover 97% of the evening at 0.19, 80% at 0.25, 71% at 0.28 and 67% at 0.30. His mask costs him nothing here, and what he gives away in it isn't added: he shows no hands.
- Our best bot today is `trim` at 0.19.

**The rule, read once when all machines are whole, for each of the three cheats, at the price that [`../fifth_cheat.md`](../fifth_cheat.md) names** (0.30, unless its count of the cost at the weak tables, due at 16:45 UTC, says 0.28; the other prices stand beside and decide nothing):

1. **Among strong strangers,** every table the same: at most **5 bb/100** an evening, upper end included (1.96 errors), and at most **2 more than from our best bot** by the middle figure. That is the lab page's own rule.
2. **Beside weak players,** every kind the same: at most **2 more than from our best bot** by the middle figure, and the upper end of that difference at most **5**. (An evening's own upper end can't be the measure there: for our best bot itself it was 6.5, with more sessions than an hour gives.)
3. If a cheat gets more than that, the fifth plan sits in no exam at that price. If only an upper end misses, the answer is "the rows can't tell", and it doesn't sit tonight either.

**For the told form there is no verdict here.** Its door is open to him in 97% of the hands unless a lock shuts it ([`../../alone/told_cheat/upper/`](../../alone/told_cheat/upper/README.md)). The two worths of a strike, without the fifth plan and with it, go to the two sessions that try to break that lock.

It adopts nothing. Cards: 1,321,821 (the hands in which he hides) and 1,321,822 (the strikes); practice 1,321,839 and 1,321,840. People beside him by 1,316,671 from session 190,000 on.

**The start line,** on any free machine with `five`, `small` and `second` in their small forms (the outside bot's group needs `five`, `second` and the outside bot):

```
git fetch -q origin COMMIT && git checkout -q --detach COMMIT && COMMIT=COMMIT MACHINE=K/N STRANGERS="formula amateur learned" BRANCH=YOUR-OWN-BRANCH bash docs/research/runs/council/rest/fifth_cheat_real/strike.sh
```

It plays for at most 75 minutes (`MINUTES=60` in front for less) and pushes its rows unread; `strike.sh look` says what it is doing. Its last headline: "THE FIFTH PLAN AND THE CHEAT ON THE REAL FILE, MACHINE K OF N (...): ALL ITS ROWS ARE THERE".

**What this can't say:** our file has no mend for very big raises here and doesn't think its hands through, as in every strike so far; five of ours at a table were asked in the lab only, where the plan holds.
