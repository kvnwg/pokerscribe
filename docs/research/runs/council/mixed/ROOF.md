# Mixed tables, the roof: what could the council of the exam win beside strong players?

**Status, 30 December 2026, 02:45 UTC: planned, no hand of it played.** Lab files, $0. Seeds: the cards of step 1 (`README.md` here, 1,320,565 to 569). Nothing here adopts anything.

**Like you're five.** At a real table two or three players are weak and the others are strong. Our helper stays quiet as soon as a strong one is in the hand. If it were allowed to talk then too, for free, how many more chips would it bring? That is the roof: no safe helper can bring more than that. If the roof is low, we needn't build anything.

## What is played

Two forms, both in the exam since 02:30 UTC (`../alone/forms.txt`): **A** = `lent-rise-0.02`, **B** = `trim-rise-0.02`.

| Arm | What it is |
| --- | --- |
| A, B | The forms as they are. A's rows are those of `../alone/STRONG_TABLES.md` (m2 and m3), the same cards |
| **A, B, neither asked** (`&guests=0:0`) | The council may act whenever one weak one who has paid (a host) is still in. Of a strong player still in it asks nothing: not to be surely unlike us, and no account. It plays him as our own file. The host's own account and gate are asked as before |
| A, nobody asked for a price (`pays=0.000001&guests=0:0`) | The same, and the hosts pay nothing either. Only the gate for the hosts is left. It tells whether the purse is what holds the roof down, because the price at such a table counts the strong ones as possible copies of us: with three of them 16 times |

**None of the arms with a price of 0 may ever be fielded.**

**Tables:** two and three weak of five beside the third stranger (10 card groups, the one whose notes look like the real strangers'), the five weak kinds with the people and cards of step 1, 40 sessions of 300 hands a kind, so 200 for each number of weak ones. Each changed move is priced by 60 play-outs against the very players at the table. New in the rows: how much of a move's price comes from play-outs in which every strong player is gone when the flop comes (`bb_alone`).

**Mended first:** `guests=` refused every form with `pull=`, and both forms have it. The models are made anew there, and the guests have to be put in again. It is built with a test that fails without it (`engine/crates/council/tests/guests.rs`).

## How it is read, fixed now

Read once for two weak ones, when all 200 sessions are there, and once for three. The five kinds count the same. bb/100, priced, ± one standard error by session.

1. **The roof** of a form at a kind of table is "neither asked" less the same form as it is, on the same cards. **It is clearly above 5 if it is more than 5 with two errors taken off.** That is four figures (A and B, two and three weak ones). Each kind alone is shown, and with 20 of those a high one by luck is to be expected, so none of them decides.
2. **If none of the four is clearly above 5, I stop there** and say what the figures are. No sessions are added after a look.
3. **If one is, which hands bring it** (the moves of "neither asked" less those of the form, by what is known when we move):
   - only weak ones still in;
   - before the flop, the pot between us and weak ones, and every strong one still in has yet to act;
   - before the flop, a strong one has come in;
   - after the flop, a strong one is in.

   And beside it, for the moves before the flop, the part from play-outs in which all the strong ones are gone when the flop comes. **The small lock** (open when the strong ones are out or have yet to act) is worth building if the first two together bring more than 2 with two errors off. If they don't and the roof stands, the big lock would be needed, and the page says so.
4. **Only then** the safest such lock and what a cheat could make of it, on paper.

**Told beside it, and it decides nothing:** the same in chips; in how many hands each is open; the arm in which nobody pays.

**My guess, before the count:** the small part. In step 1, with today's council, moves with a strong one yet to act brought +0.7 ± 0.2 of the +3.2. Unless the bigger purse changes that a lot, the small lock will not be worth it.
