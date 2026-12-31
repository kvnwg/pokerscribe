# A second look at the coin's ruler: it is straight ($0, 14:00 to 15:10 UTC, 30 December 2026)

The manager's order of 13:59 UTC: read the code of the loaded coin (`README.md` here, commit `c865442613cc689dc6f015c2736e8eb9a56ede9a`) as somebody who wants to find the mistake, and try it on lab files. The counted rows weren't looked at. Cards 1,321,701 to 1,321,720.

**Like you're five.** A friend has a new scale, and it says that a small trick weighs a lot. Before we believe it, we put things on it whose weight we know. An empty hand has to weigh nothing, a big stone much. It did.

## The answer

**The ruler is straight.** bb/100 over the plain file, priced on 200 deals, 32 evenings of 300 hands beside each stranger. Our file is the lab file; the first stranger is five copies of it, the second another file with other card groups (30 instead of 60), trained for seven minutes.

| Who picks the side | Five copies | The other file | Together |
| --- | ---: | ---: | ---: |
| **Our models: the coin itself** (deals of my own) | +4.8 ± 1.0 | +4.4 ± 1.0 | **+4.6 ± 0.7** |
| The same by the page's own columns | +4.8 ± 1.0 | +5.1 ± 1.1 | +4.9 ± 0.8 |
| **A die among the same moves**, a bot of its own through the unchanged ruler | | +0.6 ± 1.2 | **nothing, as it must be** |
| **The pricing itself, on other deals than those that count** | +17.1 ± 1.4 | +15.7 ± 1.3 | **+16.4 ± 1.0** |
| The file's own favourite, every time | +0.5 ± 0.9 | +1.5 ± 1.0 | +1.0 ± 0.7 |

So the coin finds between a quarter and a third of what lies there. It is a real lead over the plain file at such a table.

## The five questions

1. **Is it an advantage in the strict sense? Yes.** Both moves are priced on the same deals with the same dice, afterwards our plain file plays for us and the strangers play their own file. It is counted at the spots that the coin's own bot reaches. That sum is exactly what the bot wins over the file, and nothing counts twice: the flop's price is made with the plain file on the turn, so what the coin wins on the turn isn't in it.
2. **Are the redealt cards right? Yes.** Every seat's hands are weighed by its own file at every move that it made, folded seats too. Our cards and the board are out, and a deal in which two seats need the same card is thrown away whole, which is the exact way. The chances come from the same place as the strangers' moves, and their dice are new at every decision, so multiplying is right. In 14,800 spots **no real hand ever had the chance nothing**, and no seat was without a hand. Real hands rank as high as the drawn ones: -0.2 errors over three blocks for those still in (+0.4, +1.7, -2.4), +0.5 for those who folded.
3. **Do the dice meet? No.** The coin's come from its salt, the spot and the move, the price's from the seat's number for the hand. My own third set of deals gives the same figure.
4. **The test that decides: passed,** see the table. In plain chips the coin's bot wins **+6.4 ± 1.1** (1,188 evenings of 300 hands, the last ones on 31 December, 08:09 UTC: five copies +8.8 ± 1.3, the other file +2.6 ± 1.8). The ruler says +4.6 ± 0.7, and the two are 1.4 errors apart, so they agree. The first reading (+10.0 ± 2.0 after 388 evenings, 2.5 errors away) was mostly luck: the 800 evenings played since say +4.7 ± 1.3. What stays a little odd is the split: chips are above the ruler at the five copies (2.4 errors) and below it at the other file (0.9). [chips.py](second_look/chips.py), [chips.tar.xz](second_look/chips.tar.xz).
5. **Where it comes from** (both strangers, 5.6 moves of 100 turned):

| | Moves turned, of 100 | bb/100 |
| --- | ---: | ---: |
| Before the flop | 1.5 | **+0.1 ± 0.1** |
| Flop | 1.9 | +0.8 ± 0.2 |
| Turn | 1.3 | +1.5 ± 0.3 |
| River | 0.9 | +2.2 ± 0.5 |
| Of these: facing a bet, nobody has bet | | +2.8 ± 0.6, +1.8 ± 0.4 |
| Of these: against one player, against more | | +3.8 ± 0.6, +0.8 ± 0.3 |

It is spread over all kinds of turns after the flop, none has more than +0.6 by itself (folding instead of raising, checking instead of betting, another size, calling instead of folding). My reading, not measured: it isn't that somebody is read. A file has one answer for a whole group of hands, and the models look at the very hand on the very board. So strong strangers lose to it too.

## What the ruler can't say, and that matters more

**These bots don't think, our best bot does.** After the flop it works the hand out before it moves, and that finds the same thing: which of the file's moves is better with this very hand. Where the coin turns the file's move, our best bot would no longer listen to its thinking. So I asked the thinking too, at the coin's own spots after the flop (24 evenings beside the other file, where at least a tenth of the mix is turned, 1,083 spots, the same deals, one move at a time):

| At those spots, over the file's own mix | bb/100 |
| --- | ---: |
| The coin | +4.8 ± 1.2 |
| Our thinking | +3.5 ± 1.2 |
| **What our thinking bot would win by listening to the coin instead, where the coin turns** | **+0.7 ± 0.6** |

**So on the lab file most of the +5 is no news for a bot that thinks.** It has got it already, and before the flop, where it doesn't think, the coin wins +0.1 ± 0.1. (Another +1.2 ± 0.5 of the coin lies where less than a tenth of the mix is turned. There I didn't ask the thinking.) At weak tables it may be another matter, because there the models know something that the thinking doesn't. That is what the mixed tables of the counted run are about. Before anybody counts on the +5, the whole bot has to be asked with and without the coin, as the page's third trade-off says.

## Small things for the page

- By the page the 72 practice evenings had the same cards for both strangers (1,321,339), so they aren't 72 separate evenings and ± 0.9 was a little too small. The counted sets have cards of their own.
- The page's rows can't say how much is luck of the 200 deals. It is little: my deals say +4.6 where the page's own columns say +4.9.

## How

`second_look/program.patch` goes on the commit above. It adds to `room` the words `--look FILE` (every move of the file at every spot where a coin could fall, on two sets of deals of its own and on the cards that lay there), `--think NAME` (what the thinking would do there, on the same deals), and to the council the trial `COIN_SIDE=dice:0.35` (the side is drawn as often as the file makes it, whatever the models say; 2.9 moves of 100 turned instead of 5.4). It is for this page only and stands in no program of ours. `look.py ROWS.csv LOOK` reads one block, `both.py` several together, [reading.txt](second_look/reading.txt) has what they said. The files: `../../rest/README.md`'s lab file (`six-mwi`, 60 card groups), and one of the same tree with seed 2, 30 card groups and 420 seconds.
