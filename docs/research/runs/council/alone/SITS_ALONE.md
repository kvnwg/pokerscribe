# Told that it sits alone: what the council wins when it knows that nobody else at the table is one of ours

**Status, 30 December 2026, 03:39 UTC: planned, no hand of it played.** Lab files, $0. Seeds from `mixed-pots` in `../../../seeds.json`. Nothing here adopts anything.

**Like you're five.** Our helper saves its tricks up when it fears that some of the others at the table are its own brothers, because then a thief could rob all of them at once. At a real table there are no brothers, and we know that, because we sat the robot down. So we tell it: you are alone. Then it needn't save. We look at how much more it wins, and at what a thief gets if we told it wrong.

## The word

`shared=off` (`Options::shared` in `engine/crates/council/src/agent.rs`, an old word) makes a council count itself only. A hand then costs 0.19 from the first one on, where three strangers made it 16 times that, and the credit of 60 blinds is whole. The gate stays: everybody still in must be surely unlike our file, and the rise stays too. **Nobody at the table can fake the word, because it doesn't come from the notes: whoever seats the bot says it.** It is only as good as that.

| Name | Words (`forms.txt`) |
| --- | --- |
| Today's | `pays=0.06&credit=7.5` |
| A | `lent-rise-0.02` |
| B | `trim-rise-0.02` |
| **Today's, A and B, told** | the same and `&shared=off` |

## What is played (`strong.sh`, sets `told`, `toldb`, `first`, `again`; 300 hands a session, 60 play-outs a changed move)

| | Table | Cards | Sessions |
| --- | --- | --- | --- |
| 1 | Two weak of five beside the third stranger; then three weak of five | those of the roof (`../mixed/ROOF.md`), 1,320,565 to 569 | 40 a kind, 200 each |
| 2 | Five of the third stranger, whose notes look like the real strangers' | those of `STRONG_TABLES.md` (a3), 1,320,576 | 240 |
| 3 | Five weak ones of one kind, only the first 100 hands | 1,320,565 to 569 with nobody strong, never played before | 40 a kind |
| 2b | If 2 fails: the same strangers, told, with `rise=0.03` and `0.04` | 1,320,578, fresh | 240 |

What the forms do without the word lies there already for 1 and 2 (sets `rises` and `roof`), and what is missing is played beside it on the same cards.

## How it is read, fixed now

bb/100, priced, ± one standard error by session; the five kinds count the same; each table once, when all its sessions are there.

1. **Mixed tables.** A told form **holds** there if it is ahead of today's bot as it is by more than two errors, with two weak ones and with three, each by itself, and isn't behind today's told by two errors. Shown beside it: told less untold for each form, by kind, and where the difference lies (only weak ones still in, or a strong one too). The manager's guess: A gets most of the +10.4 that lies in hands with only weak ones left.
2. **Strong tables.** The price was a shield there as well. A told form **holds** if it isn't below the same form untold by more than two errors, and its lower 97.5% bound over the plain file stays above -0.75, the exam's line. If it fails the first of the two, 2b is played with the steeper rises, and read by the same two lines. If it fails only the second, the page says that 240 sessions don't show it.
3. **Weak tables.** Told less untold over hands 1 to 100, for each form. It decides nothing; a loss of more than two errors would be a surprise and stops the way to the real file.
4. **A cheat, on paper** (`safer/read.py`, `break_it/names.py`, the strikes that lie there): one of ours alone and told, somebody who comes back under a new name every 17 hands, and at the best number of hands for him; and two of ours who were both told that they are alone. These figures decide nothing here. They go to the owner.

**The real file comes next only if a form holds in 1 and in 2.**

**Order:** two weak, strong, three weak, first hands. The second half of the roof (three weak of five) waits until these are through.
