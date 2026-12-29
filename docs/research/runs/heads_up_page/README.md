# A page to play heads-up against a bot of ours

29 December 2026, $0, offline. The owner asked: "let me play headsup against it". It is a private page of the owner's; play chips only.

**Which bot.** Our best bot's file knows tables of six only: with two players other hands are good, and the button pays the small blind. So this is a heads-up file
made here with the same trainer and the same 200 card groups (`spec.json`): 100 big blinds, the `standard` tree of `abstract_game`, seed 1,320,391. It plays by its
book. No council, no thinking, none of the best bot's file in it. **It is no version of our best bot, and nothing is decided on it.**

**How it runs in a browser.** The card tables have 139 MB, too much for a page. So 10,000 hands are dealt beforehand (seed 1,320,392, none picked) and carry each
player's card group on every street. The page looks up the bot's chances for its own group and draws. The person has the same bet sizes as the tree, so no bet has to be
read as another one. The chances are rounded to 1 in 90. The next hand is always the same step further in the list, from a random start.

**Why it would move so** (the owner's wish, 29 December 2026: a feature "that also explains its choice"). The hint button gives the bot's chances with the person's cards
and a reason in words (`page/why.js`). The book has chances, no reasons, and the page says so. What it says is worked out from the book: every hand the other
player can hold, each as likely as the book makes it after the moves so far; how often the person's hand wins against those; the price of a call; how often they fold
to a bet, and how often the person wins against those that stay. It knows neither the bot's cards nor the cards to come. Before the river, the winning chance is
a sample of 400 boards, good to about 3 points. For this the page also gets the card groups of all hands on every dealt board (25 MB, loaded in pieces).

## Steps

```bash
(cd engine && cargo build --release -p abstraction -p blueprint -p play)
B=engine/target/release
$B/abstraction-build build --out K200 --buckets 200                               # about 9 minutes on 4 cores
$B/blueprint train --spec docs/research/runs/heads_up_page/spec.json --dir RUN --until 64000000 --every-minutes 10     # "abstraction" in the spec: K200
$B/heads-up-page --strategy RUN/strategy-64000000.bps --tables K200 --out PAGE --seed 1320392
cp tools/heads_up/page/* PAGE/
python tools/heads_up/check.py PAGE                                               # the whole tree, all chances and all hands, without our engine
node tools/heads_up/check.js PAGE random 20000 | python tools/heads_up/check.py PAGE -     # the page's own code, to the chip
node tools/heads_up/check.js PAGE why 200 | python tools/heads_up/check.py PAGE why       # the figures behind the reasons, counted once more
node tools/heads_up/check.js PAGE call                                            # must agree with the engine's figure for `call`
$B/heads-up-page --strategy RUN/strategy-64000000.bps --tables K200 --against call,jam,tag,tag-loose,mixed --seed 1320393
```

The figures come once the training is through.
