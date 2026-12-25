# Do real people call our huge bets as often as our models think?

Written on 25 December 2026, 14:04 UTC, before any figure. $0, one free container. **It adopts nothing.**

**Why.** On `../say/README.md` a whole loss sat in our bets of more than three pots. The plain average of our models believes that such a bet is called more often than it is: 21 times in 100 where the exam's formula players call 15 times. That is where the council earns a lot and where our models are tested least. If real people fold there more often than the models say, a part of the council's gain exists only at our own test tables.

| Step | What | UTC, about |
| --- | --- | --- |
| 1 | Count in recorded hands how often people stay in against big bets | 15:00 |
| 2 | The same places through our models' eyes | 16:00 |
| 3 | How much of the council's gain comes from big bets | 16:15 |
| 4 | Only if step 2 shows a clear gap: one correction, and one run in chips | a new section here first |

## The hands

`poker-hand-histories.zip` of Zenodo record 13997158 (CC BY 4.0, md5 `0918a30f97bda0129897b7e0f1ec895a`), the HandHQ part of July 2009 **without the IPN folders**, 100NLH to 1000NLH: the hands that our own models may use. Only hands with six players, ordinary blinds and no ante, as the council plays. The archive is only read, never unpacked or run. **Nothing about a single person or a single hand goes into the repo,** only counts over many.
What people did is an observation and no label of good play.

**How big a bet is:** what the player has to add, over the pot before it: owed / (pot - owed). For a plain bet of two pots that is 2. A raise counts as the plain bet with the same price. If the player has fewer chips than the bet, only what he can lose counts. Classes: up to 0.6, up to 1, **1 to 1.5, 1.5 to 3, 3 to 6, more than 6.**
Before the flop an ordinary raise to three big blinds is a "bet of two pots" to everybody without a blind. So the flop, the turn and the river decide, and before the flop stands beside them.

## Step 1: what people do

Every time somebody faces a bet: does he fold, call or raise? By size, and after the flop also

- by street,
- by the players still in, himself among them: two, or more,
- by how loose he is before the flop: the share of his other hands in which he put money in of his own will, under 20%, 20 to 30%, more. Only who has 60 hands or more.

**The error** is by table or by person, the larger one. A table is a site, a stake and the name the site gave it. **A cell with fewer than 200 cases or fewer than 30 people gets "too few" and no reading.**

## Step 2: what our models foretell there

- **Which cases:** after the flop, by street and size, up to 1,000 cases a cell, drawn by a hash and not by hand, at most two a person in a cell. **Only people from whom P hasn't learned** (it learned from two in five, by a hash of the name). T and D have learned from 400 files that nobody can name any more, not from IPN. They may know some of these people. That can only flatter them.
- **What a model knows:** the player's last 60 hands with six players at that table before this one, as the council's notes have it, and this hand up to the bet. Somebody who was away for more than half an hour starts again from nothing. No cards but those that were shown. It isn't told what he does.
- **What is asked:** the chance that he folds, calls or raises, over all hands that he may hold by that model's own reading. The twelve best models of a kind, weighed by their fit, as in the council. Then the plain average of G, T, D and R, and the average of five with P.
- **The table:** seen, foretold, seen less foretold, by size.

**The rule for "a clear gap", one figure, read once:** staying in (calls and raises), seen less foretold by the average of the four kinds, in bets of more than 1.5 pots after the flop. It is the plain mean of the three size classes. Within a class each street counts by its share of all such cases of the people asked about. A class with fewer than 200 cases is left out. **The gap is clear if it is at least 0.05 and at least 2.5 errors.** Below that a correction isn't tried.
Whatever comes out, the smaller sizes stand beside it: if the models are off everywhere by the same, it isn't about huge bets.

## Step 3: how much of the gain hangs on it

Today's council (V0) and V1b on the lab file, 80 sessions of 300 hands at each of formula, amateur, learned, `gut` and the folk's open people. The kind related to the players is left out, as in the next version's own tests. Every move that isn't the file's is priced. **The share of the gain from our bets and raises of more than 1.5 and more than 3 pots** (chips after the move over the pot before it, as in `../say/why.py`).

- V0: `salt=1&home=seat&pays=0.06&credit=7.5`. V1b: `salt=1&home=seat&agree=off&bluffs=agree&pays=0.15&credit=7.5`.
- Cards 1,318,531 to 1,318,535, never played before, with the players 1,316,670 and 1,317,855 that no run of the say has read.
- **A share says where chips are booked, not what is lost if those bets go.** `../next_version/AGREED_BLUFFS.md` (another branch) has an example where that went wrong.

## Step 4: only behind a clear gap

One correction for all players: a factor on the chance of staying in, by size of bet. It is learned from half of the people and checked on the other half. Then V1b with it plays V1b once, at the folk's open people and at two of the exam's kinds. Its own rules and sizes will be written here before its first figure. It is for the version after next.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| People of 2009, on five sites | They may call less or more than others do | Nothing here. The folk is a sixth site |
| People who bet huge aren't our council | Whoever faces them may know them | Nothing. It is a reason to read the gap with care |
| Sixty hands of notes, not 300 | The models know the player a little less | Beside it: the same without any notes |
| A lab file in step 3 | Shares may differ on the real one | The next version's own tests |

## Seeds

1,318,531 to 1,318,535 for step 3, 1,318,536 for the sample of step 2, 1,318,537 for its control, and 1,318,538 to 1,318,545 for step 4 if it comes to that. They were held for steps 3b and 4 of `../say/PLAN.md`, which weren't played. **IPN, the folk's sealed people, the exam's judging seeds and the held-out tables stay shut.**

## Corrected at 14:07 UTC, before any figure

The first version said that one file is one table. The first look at a file showed that this is wrong: a file has about 1,000 hands from many tables, and a table runs on in other files. So the hands are now sorted by table and time, and each hand counts once even if two files have it. The words on the last 60 hands, on who was away and on how streets count in a class are new too, because the old ones left them open. The rule's two bars are the same.

## Added before step 2's figures

**A control for the way itself.** If the models look wrong about people, the program may be the one that is wrong. So hands that our own practice players play (makers G and R, 80 sessions each, players and cards of seed 1,318,537) go down the same path: written as the same lines, with nothing but what the table saw, counted, drawn and asked. **There the kind that made the players should be right about them at every size.** It decides nothing about people. If it fails, step 2 is not read as it stands.
Such players never bet more than three pots, so the control can't speak for the largest bets.

## The control failed first, and what was mended (15:07 UTC, step 2 not read yet)

The first asking had two faults, and the control showed both. Its answers for real people were set aside unread.

1. **Where all twelve models of a kind say "impossible", the program gave no number.** Now it does what the council does: any hand, then.
2. **Nobody else's cards were counted.** Whoever bets big holds good cards more often, and the other player can't hold them too. The council knows its own cards, but in a recorded hand nobody's are known. Now everybody still in is read by our own four kinds, and their likely cards are taken out. It is worth about 0.6 in 100.

**Then the way itself passed.** The practice players' true strategies went down the same path: 8,054, 6,647, 4,965 and 9,139 cases at G, T, D and R. What the players did less what the true strategies say there: +0.002, +0.003, +0.002 and +0.001, with errors of 0.004 to 0.007.

**But G isn't quite right about its own players, and that is no fault of the program.** With 60 hands of notes it expects them to stay in 3 in 100 too often against bets of more than 0.6 pots (-0.026 ± 0.006, -0.031 ± 0.007, -0.032 ± 0.011 up to three pots), and 6 to 10 in 100 too often without notes. The council asks twelve of a few hundred models, and none of them is exactly the player. (My other guess, that the cap of two cases a person bends the figure, was wrong: without the cap it is the same.)

**So the rule stands as written, and a second, stricter reading stands beside it:** the gap must be at least 0.05 **more than the control's** too. The control's figure is the mean of G's and R's own forecasts about their own players in bets of 1.5 to 3 pots, the largest that they face. Only if both readings are clear is it called a gap between people and models, and step 4 begins.

# Step 4: one correction, and one run in chips (15:27 UTC, before any figure of it)

Step 2's gap is clear by both readings, so this may begin. It is an input for the version after next. **It adopts nothing, and it is off by default** (`shy=`, only for trials).

**The correction.** After the flop, against a bet, a model stays in less often than it says. A hand that a share u of all hands beat on this board is called or raised with exp(-c u) of the model's chance. So the best hand is never let go and the worst ones go first. c is a number for each of the six sizes of bet. It is the same for every player and at every table, and never below 0: nobody is made to call more. Two forms:

- **one:** the same six numbers for all kinds of model;
- **each:** six numbers of its own for each kind.

**Learning, on half of the people** of step 2's cases (by a hash of their number): c is where the foretold equals the seen, in the average of the four kinds for "one" and in the kind alone for "each". **Of the two forms the one whose average of the four kinds loses fewer bits on that same half goes on.** The other is reported and not played.

**The check, on the other half,** with corrected models in everything (the notes, the reading of the hand, the answer). Both must hold, or no chips are played:

- the rule's figure (seen less foretold over 1.5 pots) is within 0.03 of zero;
- the average of the four kinds loses fewer bits a decision than without the correction, all sizes together, by 2.5 errors, paired.

**The chips, once.** V1b with the correction against V1b, on the same cards, paired by session, priced, on the lab file. 120 sessions of 300 hands at each of three tables, without the kinds related to the players:

| Table | Kinds | Players | Cards |
| --- | --- | --- | --- |
| Formula | TDR | 1,316,676 | 1,318,538 |
| Amateur | GTD | 1,316,676 | 1,318,539 |
| Folk, open people | GTDR | 1,317,848 | 1,318,540 |

These two of the exam's kinds are fixed now because step 3 has them at the two ends: at formula huge bets win most of the exam's own kinds, at amateur they lose.

- **It goes on the list for the version after next** if the three tables together (their plain mean) are ahead by 2.5 errors, and none is behind by 2.5 errors.
- **If one is behind by 2.5 errors, it stops.** Anything else: nothing is shown, and the page says so.
- Reported beside it and deciding nothing: the difference in bets of more than three pots, and thinking time.

| Trade-off | What it may cost | What catches it |
| --- | --- | --- |
| People who call too much are bet into less | Chips at tables of real calling stations | Formula, where huge bets win |
| One number for flop, turn and river | The gap is three times as big on the river | The check says how much is left by street |
| Learned from the people of five sites | At other tables it may be too much or too little | The folk are a sixth site, and the exam's kinds are none |
| No guard at our own G players | It would be behind there: G's players call big bets more than people do | Known beforehand. A better belief about people is a worse one about them |

**Somebody who fakes weakness on purpose** gets fewer and smaller huge bets from us, so this can only take away from what such a person wins with traps. It isn't measured here.

## After the reading of step 4: what is still played, and why it decides nothing (16:35 UTC)

The run in chips was read at 16:28 UTC by the rule above: **stop, behind by 2.7 errors at formula.** Only then did I see two messages of the manager (15:28 and 15:31 UTC). They asked for more before the first figure: `learned` as a fourth table, every table also with all four kinds of model sitting, as in the exam, and the safe price. That came too late to be part of the rule. **It wouldn't have changed the answer:** the rule asked for there says "behind nowhere by 2.5 errors" too, with the same main figure.

Played now, once, **beside it and without any power to lift the stop**: the same two councils, 120 sessions of 300 hands each.

| Table | Kinds sitting | Players | Cards |
| --- | --- | --- | --- |
| Learned | GR | 1,316,676 | 1,318,541 |
| Learned | GTDR | 1,316,676 | 1,318,541 |
| Formula | GTDR | 1,316,676 | 1,318,538, as before |
| Amateur | GTDR | 1,316,676 | 1,318,539, as before |

The folk's table had all four kinds from the start. The page gives each difference with its error, and the plain mean of the four tables in the exam's seating. **If that mean looks good, it is a hint for a new question with fresh cards, and no more.** The safe price isn't measured, because there is no version to give a price to.
