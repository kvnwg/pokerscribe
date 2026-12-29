# Can the new rule be broken? ($0, on the lab file)

**Status, 29 December 2026, 22:58 UTC: the plans are named and most are worked out on paper. Two things are being counted for the paper: whether two or three of ours go on counting each other, and what two friends book who pay each other.**

The rule (`README.md` here): a hand costs the price times the square of the number of councils that may share what a player gives (`copies=2&counts=now`), with a credit of 60 blinds. The form that is attacked: `pays=0.19&credit=60&agree=off&bluffs=agree&copies=2&counts=now`, called "new" below. "Today" is `pays=0.06&credit=7.5`.

## What is counted before the paper is read (written before any counted hand)

1. **Do two or three of ours go on counting each other?** `warm --councils 2` and `--councils 3` with the new form, the other seats (the cheat's too) weak players of the exam's three kinds, tables 1,316,671, seed 1,320,705, 40 sessions of 300 hands a kind and a number of councils, no stop. Read: the share of (council, mate) pairs in which the mate is ruled out (odds of 19 and more), after 50, 100, 200 and 300 hands and in the mean of all hands; and how many councils each of ours counts.
2. **What do two friends book who pay each other?** `pair`, beside four plain files, seed 1,320,706, 20 sessions of 100 hands, both ways of paying.

3. **What does it bring to know the book's own dice?** Added at 22:58 UTC, after a fault turned up: `planner`'s bookkeeper, who "knows the salt", threw his dice with another function than the account (`arena::mix` in place of `council::dice::mix`), so in every run until today he never knew the errors of the book. That is mended (a program that works the book out again now meets it to the last digit, `pair --beside`). Five plain files, seed 1,320,707, 40 sessions of 300 hands: `trap-all` and `books:trap-all:0.5`, `:1`, `:2`, with the right salt and with a wrong one (`--guess 7`). Read: what one booked blind costs him, both ways.
4. **What would the mend against two friends cost?** `pair --beside`, the three kinds, tables 1,316,671, seed 1,320,706, 40 sessions of 100 hands: what is booked for a weak player, and what would be left if a council booked only gifts from the time when it was still in the hand itself.

Practice that doesn't count: seeds 1,320,733 to 735.
