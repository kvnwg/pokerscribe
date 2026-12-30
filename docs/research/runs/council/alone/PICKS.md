# HE PICKS HIS CARDS: can the cheat really open the gate only when he likes?

30 December 2026, $0, lab files. The outside checker's plan (`safer/CHECK.md` on the branch of the yardstick): a hand is charged only if the council is open when it starts or at one of our
moves in it, and the moves of the hand being played count for the gate. So a cheat keeps our notes just under the line, opens the gate with one weak move when his cards are good, and plays
our file's moves when they aren't. On paper he then takes, in bb/100 over an evening of 300 hands:

| On paper | Today's, five of ours | B, five | Today's, two | B, two |
| --- | ---: | ---: | ---: | ---: |
| His best plan without picking | +13.5 | +0.9 | +7.7 | +3.2 |
| **He picks his cards** | **+22.8** | **+2.7** | **+9.0** | **+8.4** |
| Roof: the council open all evening | +36.4 | +62.6 | +12.8 | +17.5 |

The paper lets him steer for nothing and shut the gate at will. Nobody had played it.

## 1. The cheat, played

`planner`, `picks:trap-all:HOW` (`engine/crates/council/examples/planner.rs`). He knows our file, our dice, and after every hand each council's notes and accounts. Before a hand he
looks how far the notes are from the line, and at his cards.

- **Good cards, the account pays:** he plays `trap-all`, and a move that opens a shut gate is worth `lure` blinds more to him. He works out for every move he could make whether
  it opens the gate, with the council's own sum (`Council::stands_now`).
- **Other cards:** our file's moves. If the notes stand above the line he may wash them: he plays the setting, and pays up to `careful` blinds for a move that brings the notes down by one.
- **The notes have sunk too far for one move** (`floor`): he acts weak for a whole hand (`HOW`).
- **The account is short:** our file's moves.

**Two of ours** sit beside three weak players of the exam's kind `formula`, live. (On paper they sit beside three strong strangers whom they surely know as strangers. Strong strangers aren't known
as such for hours, so that table doesn't exist yet; but the part of the hands he pays for and picks can be laid on that paper too.)

**Two ways of picking**, chosen in practice (seed 1,320,731, 4 evenings a cell). *Eager*: the best 29% of his cards, `lure` 1.5, `tidy` 0.1. *Patient*: the best 15%, `lure` 3, and he gives half a blind for
a strike that lifts the notes by one less. Washing with raises (`wash`) lifted the notes instead, once such cards were shown, and is left out.

What practice showed: a hand of our file's brings the notes down by 0.2 to 0.3. The hand that opens the gate leaves them 1 to 2 above the line, and every further strike lifts them by about 1.

### How it is read (written before the count)

1. **How often does the gate open when he wants it?** Of the hands with good cards, a shut gate and an account that pays: the part in which a council then charged him.
2. **Which hands does he pay for?** The charged hands of an evening (each by the part of our councils that charged him), and how many of them had good cards (the best three tenths).
   Without any steering it is 30%, on paper 100%.
3. **What he takes.** A strike's gain by cards is known better than an evening's chips. By tenths of the starting hands, best first, a charged hand counts 3.85, 2.48, 2.02, then 0.55
   three times, then 0 (first rented job, 16,662 hands with open councils at five of ours). So the evening is the roof, times the sum of these over the charged hands / 300, less what
   the steering costs. The cost: his whole weak hands, at what such hands lose at plain files, and his single weak moves, by his own sums. Beside weak players: also what our file wins less than
   `trap-all` there on the same cards, because that is what he could have had without steering.
4. **The chips too**, as they fall: the same cards with our file in his chair and plain files around him. Its error is large (about 13 blinds a hand); it can only show a big surprise.

**He can do it** if the evening comes to three quarters or more of the paper's figure for picking. **He can't** if it isn't above his best plan without picking. Between
the two: partly, and the figure is said as it is.

Count: seed 1,320,715 (five of ours) and 1,320,716 (two), 16 evenings of 300 hands a cell, today's form and B on the same deals, eager and patient. The larger of the two is the cheat's figure.
