//! What the bot does where its file has no answer: a rule on hand strength.
//!
//! It draws the rest of the board and a hand for every opponent still in, 400 times, and counts how often its
//! hand wins (a tie counts as its share). With no bet to call it bets three quarters of the pot above
//! 0.70, and checks otherwise. Facing a bet it raises by the pot above 0.85, calls if it wins 0.12
//! more often than the price asks, and folds otherwise.
//!
//! The 400 draws come from a random number that hangs on the cards alone, so the same cards always get the
//! same answer. We draw the same ones ([`Draws`]), so that the answer is the bot's own, not one near it. Two
//! hands that differ only in the names of suits can therefore get different answers, as they do from the bot.

use std::sync::{Arc, Mutex};

use eval::Hand;
use lbr::{combo_cards, NUM_COMBOS};
use nlhe::{Action, Card, State};

const DRAWS: u32 = 400;
const GOLDEN: u64 = 0x9E37_79B9_7F4A_7C15;

/// The bot's random numbers: xoshiro256++ (Blackman and Vigna), started by splitmix64.
pub struct Draws([u64; 4]);

impl Draws {
    pub fn new(seed: u64) -> Draws {
        let mut x = seed;
        Draws([(); 4].map(|()| {
            x = x.wrapping_add(GOLDEN);
            scrambled(x)
        }))
    }

    #[inline]
    pub fn next_u64(&mut self) -> u64 {
        let s = &mut self.0;
        let out = s[0].wrapping_add(s[3]).rotate_left(23).wrapping_add(s[0]);
        let t = s[1] << 17;
        s[2] ^= s[0];
        s[3] ^= s[1];
        s[1] ^= s[2];
        s[0] ^= s[3];
        s[2] ^= t;
        s[3] = s[3].rotate_left(45);
        out
    }

    /// One of `0..n`.
    #[inline]
    fn below(&mut self, n: usize) -> usize {
        (((self.next_u64() >> 32) * n as u64) >> 32) as usize
    }

    /// From 0 to 1.
    pub fn unit(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 / (1u64 << 53) as f64
    }
}

fn scrambled(mut z: u64) -> u64 {
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// The number, from 0 to 1, that the bot's server draws its move with for a question with this `seed`.
pub fn move_draw(seed: u64) -> f64 {
    let mixed = seed
        ^ 3u64
            .wrapping_mul(GOLDEN)
            .wrapping_add(0xD1B5_4A32_D192_ED03);
    Draws::new(scrambled(mixed)).unit()
}

/// A card's place in the bot's deck: suit by suit.
fn place(c: Card) -> u32 {
    (c as u32 & 3) * 16 + (c as u32 >> 2)
}

/// How often `hole` wins against `opponents` random hands, by the bot's own 400 draws.
pub fn wins(hole: [Card; 2], board: &[Card], opponents: usize) -> f64 {
    let seen = |c: Card| hole.contains(&c) || board.contains(&c);
    let mut deck = [0 as Card; 52];
    let mut left = 0;
    for c in (0..4u8).flat_map(|suit| (0..13u8).map(move |rank| rank * 4 + suit)) {
        if !seen(c) {
            deck[left] = c;
            left += 1;
        }
    }
    let cards = hole.iter().chain(board);
    let mut draws = Draws::new(cards.fold(0u64, |m, &c| m | 1 << place(c)) ^ GOLDEN);
    let to_come = 5 - board.len();
    let shown = Hand::from_cards(&board.iter().map(|&c| eval_card(c)).collect::<Vec<_>>());
    let with = |h: Hand, c: &[Card]| c.iter().fold(h, |h, &c| h.add(eval_card(c)));
    let mut won = 0.0;
    for _ in 0..DRAWS {
        for k in 0..to_come + 2 * opponents {
            let j = k + draws.below(left - k);
            deck.swap(k, j);
        }
        let all = with(shown, &deck[..to_come]);
        let mine = with(all, &hole).eval7();
        let mut ties = 1;
        let beaten = deck[to_come..to_come + 2 * opponents].chunks(2).any(|h| {
            let theirs = with(all, h).eval7();
            ties += u32::from(theirs == mine);
            theirs > mine
        });
        if !beaten {
            won += 1.0 / ties as f64;
        }
    }
    won / DRAWS as f64
}

#[inline(always)]
fn eval_card(c: Card) -> eval::Card {
    eval::Card::from_index(c).expect("a card")
}

/// How often `hole` wins against players who hold one of `range` each, a hand and its strength, by 400 draws of our
/// own: always the same ones for the same cards. The range is the same for all of them.
pub fn wins_against(hole: [Card; 2], board: &[Card], opponents: usize, range: &[usize]) -> f64 {
    let bit = |c: Card| 1u64 << c;
    let dead = hole.iter().chain(board).fold(0u64, |m, &c| m | bit(c));
    let range: Vec<[Card; 2]> = range.iter().map(|&h| combo_cards(h)).filter(|h| dead & (bit(h[0]) | bit(h[1])) == 0).collect();
    if range.is_empty() {
        return wins(hole, board, opponents);
    }
    let mut draws = Draws::new(dead ^ range.len() as u64);
    let eval_all = |c: &[Card]| Hand::from_cards(&c.iter().map(|&c| eval_card(c)).collect::<Vec<_>>());
    let mut won = 0.0;
    let mut all = board.to_vec();
    for _ in 0..DRAWS {
        let mut used = dead;
        let mut theirs = [[0; 2]; 6];
        for slot in &mut theirs[..opponents] {
            // Two opponents can't hold the same card. After ten tries they may.
            for _ in 0..10 {
                *slot = range[draws.below(range.len())];
                if used & (bit(slot[0]) | bit(slot[1])) == 0 {
                    break;
                }
            }
            used |= bit(slot[0]) | bit(slot[1]);
        }
        all.truncate(board.len());
        while all.len() < 5 {
            let c = draws.below(52) as Card;
            if used & bit(c) == 0 {
                used |= bit(c);
                all.push(c);
            }
        }
        let board = eval_all(&all);
        let of = |h: [Card; 2]| h.iter().fold(board, |b, &c| b.add(eval_card(c))).eval7();
        let mine = of(hole);
        let best = theirs[..opponents].iter().map(|&h| of(h)).max().expect("an opponent");
        let ties = 1 + theirs[..opponents].iter().filter(|&&h| of(h) == mine).count();
        if best <= mine {
            won += 1.0 / ties as f64;
        }
    }
    won / DRAWS as f64
}

/// The bot's move by its rule, for the player to act in `real` whose hand wins this often.
pub fn answer(real: &State, wins: f64) -> Action {
    answer_with(real, wins, 0.12)
}

/// [`answer`], and a call must win `margin` more often than the price asks.
pub fn answer_with(real: &State, wins: f64, margin: f64) -> Action {
    let legal = real.legal_actions();
    let call = legal.call.unwrap_or(0) as f64;
    let pot = real.pot() as f64;
    let raise = |share: f64| {
        legal.raise.map(|r| {
            let to = real.max_bet() + ((pot + call) * share).round() as u32;
            Action::RaiseTo(to.clamp(r.min_to, r.max_to))
        })
    };
    if legal.check {
        return raise(0.75).filter(|_| wins > 0.70).unwrap_or(Action::Check);
    }
    match raise(1.0) {
        Some(all) if wins > 0.85 => all,
        _ if wins > call / (pot + call) + margin => Action::Call,
        _ => Action::Fold,
    }
}

/// How many players the one to act is up against.
pub fn opponents(real: &State) -> usize {
    real.active_mask().count_ones() as usize - 1
}

/// How often every hand wins on one board against one number of opponents, worked out once.
pub struct Table {
    board: Vec<Card>,
    opponents: usize,
    /// Below 0: not worked out yet.
    wins: Mutex<Box<[f64; NUM_COMBOS]>>,
}

impl Table {
    pub fn wins(&self, hands: impl Iterator<Item = usize>, mut use_it: impl FnMut(usize, f64)) {
        let mut wins_of = self.wins.lock().expect("not poisoned");
        for h in hands {
            if wins_of[h] < 0.0 {
                wins_of[h] = wins(combo_cards(h), &self.board, self.opponents);
            }
            use_it(h, wins_of[h]);
        }
    }
}

/// The tables used last, the newest at the end.
#[derive(Default)]
pub struct Tables(Mutex<Vec<Arc<Table>>>);

/// Tables kept, of 10 kB each.
const KEEP: usize = 512;

impl Tables {
    pub fn at(&self, board: &[Card], opponents: usize) -> Arc<Table> {
        let mut kept = self.0.lock().expect("not poisoned");
        let same = |t: &Arc<Table>| t.opponents == opponents && t.board == board;
        if let Some(t) = kept.iter().rev().find(|t| same(t)) {
            return Arc::clone(t);
        }
        if kept.len() == KEEP {
            kept.drain(..KEEP / 2);
        }
        let new = Arc::new(Table {
            board: board.to_vec(),
            opponents,
            wins: Mutex::new(Box::new([-1.0; NUM_COMBOS])),
        });
        kept.push(Arc::clone(&new));
        new
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use nlhe::{parse_card, Config};

    fn cards<const N: usize>(text: &str) -> [Card; N] {
        let all: Vec<Card> = text
            .split_whitespace()
            .map(|c| parse_card(c).unwrap())
            .collect();
        all.try_into().unwrap()
    }

    #[test]
    fn the_draws_are_near_the_true_chance_to_win() {
        // Known chances against one hand: aces 0.852, seven-deuce offsuit 0.346.
        assert!((wins(cards("As Ah"), &[], 1) - 0.852).abs() < 0.06);
        assert!((wins(cards("7s 2h"), &[], 1) - 0.346).abs() < 0.08);
        // Nobody beats a royal flush, and a board that is one is always shared.
        assert_eq!(wins(cards("As Ks"), &cards::<5>("Qs Js Ts 2d 3c"), 5), 1.0);
        assert_eq!(wins(cards("2d 3c"), &cards::<5>("As Ks Qs Js Ts"), 3), 0.25);
    }

    #[test]
    fn it_bets_calls_and_folds_by_the_price() {
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        let mut s = State::from_seed(&config, 1);
        // 100 to call for 250: the price is 0.4.
        assert_eq!(answer(&s, 0.51), Action::Fold);
        assert_eq!(answer(&s, 0.53), Action::Call);
        assert_eq!(answer(&s, 0.86), Action::RaiseTo(350));
        for a in [
            Action::Call,
            Action::Fold,
            Action::Fold,
            Action::Fold,
            Action::Call,
        ] {
            s.apply(a).unwrap();
        }
        assert_eq!(opponents(&s), 2);
        assert_eq!(answer(&s, 0.70), Action::Check);
        assert_eq!(answer(&s, 0.71), Action::RaiseTo(325));
    }

    #[test]
    fn a_table_gives_what_was_worked_out_for_the_hand() {
        let tables = Tables::default();
        let board = cards::<3>("Qs 7d 2c");
        let hand = cards("Ah Kh");
        let h = lbr::combo_index(hand[0], hand[1]);
        for _ in 0..2 {
            tables.at(&board, 2).wins([h].into_iter(), |i, w| {
                assert_eq!((i, w), (h, wins(combo_cards(h), &board, 2)));
            });
        }
        assert_eq!(wins(hand, &board, 2), wins([hand[1], hand[0]], &board, 2));
    }
}
