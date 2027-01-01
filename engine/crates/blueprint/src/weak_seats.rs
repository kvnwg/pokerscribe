//! Weak players at the practice table: the bridge between the every-hand trainer
//! ([`cfr::Visitors`]) and players who look at a real hand.
//!
//! At the start of each deal every other seat is, with some chance and for the whole hand, a
//! weak player drawn from a population ([`WeakPlayers`]). Our own strategy learns to answer the
//! mixture of itself and of them, and nobody tells it who is weak. It is not the restricted Nash
//! response of Johanson, Zinkevich and Bowling (2007): there a free opponent does nothing but punish
//! our strategy, and here nobody has that job. So attackers win more from what comes out
//! (`docs/research/runs/trainer_hands/weak_seats_full/README.md`).
//!
//! **From the tree to a hand.** A decision point of the tree is a betting line whose bets are real
//! chips. So the line is played out as an `nlhe` hand with the deal's own cards, and the weak player
//! sees that. The line comes from the trainer's path and not from the decision point's number:
//! with [`abstract_game::Limp::Merged`] several lines lead to one decision point after the flop, and
//! who limped matters to them.
//!
//! **From a move to the tree.** The tree reads the move as play reads a real one
//! ([`crate::ReadRules`], the rules the gates use): a bet between two of its sizes is one of the two
//! by the pseudo-harmonic mapping, all in or nearly all in is its all-in, and a raise where it has
//! none is a call or a check.
//!
//! **Who they are** isn't this crate's to know. A program that has weak players ([`bring`], the `trainer` crate) hands
//! them over before anything else, and then a training may ask for them (`training.weak_seats`). In any other
//! program such a training is an error.

use std::sync::{Arc, OnceLock};

use abstract_game::{table_root_with_ante, Bucketer, HandDeal, TableGame, TableNext};
use cfr::{HandGame, Rng, Visiting, Visitors};
use nlhe::{Action, Deal, State, MAX_PLAYERS};

use crate::spec::WeakSeatsSettings;
use crate::table_play::{read_action, Read, ReadRules};
use crate::train::TableBlueprintGame;

/// The weak seats at a table run's practice table.
pub type AtTheTable = Arc<dyn Visitors<TableBlueprintGame>>;

static BROUGHT: OnceLock<fn(&WeakSeatsSettings) -> Result<AtTheTable, String>> = OnceLock::new();

/// This program's weak players: how to make those that a spec asks for. Called once, first of all.
pub fn bring(make: fn(&WeakSeatsSettings) -> Result<AtTheTable, String>) {
    BROUGHT.set(make).expect("weak players are brought once");
}

/// The weak seats that a spec asks for.
pub(crate) fn asked_for(settings: &WeakSeatsSettings) -> Result<AtTheTable, String> {
    settings.check()?;
    let make = BROUGHT.get().ok_or("`training.weak_seats`: this program has no weak players, the `trainer` crate's has")?;
    make(settings)
}

/// Players somebody can seat at the practice table.
pub trait WeakPlayers: Send + Sync + 'static {
    /// What a player remembers of its own hand during one deal, so that nothing is worked out
    /// twice.
    type Memory: Default + Send + Sync;

    /// One of them for a deal, by a random number.
    fn draw(&self, luck: u64) -> u32;

    /// The move of player `who`, who is to act at `s` with the cards that `s` gives it. Whatever
    /// is random comes from `luck`, which is new at every decision.
    fn act(&self, who: u32, s: &State, memory: &mut Self::Memory, luck: u64) -> Action;
}

/// Each of the others is one of `players` with chance `chance`, for the whole deal.
pub struct WeakSeats<P> {
    players: Arc<P>,
    chance: f64,
}

impl<P: WeakPlayers> WeakSeats<P> {
    pub fn new(players: Arc<P>, chance: f64) -> WeakSeats<P> {
        assert!((0.0..=1.0).contains(&chance), "a chance of {chance}");
        WeakSeats { players, chance }
    }

    /// One thread's seats at `game`'s table.
    fn seats(&self) -> Seats<P> {
        Seats {
            players: self.players.clone(),
            chance: self.chance,
            who: Default::default(),
            line: Vec::new(),
            path: Vec::new(),
        }
    }
}

impl<B: Bucketer + Sync + 'static, P: WeakPlayers> Visitors<TableGame<B>> for WeakSeats<P> {
    fn visiting(&self) -> Box<dyn Visiting<TableGame<B>>> {
        Box::new(self.seats())
    }
}

/// How the tree reads a weak player's bet.
const RULES: ReadRules = ReadRules {
    never_all_in: true,
    last_node: false,
    limp_hu: false,
    near_all_in: true,
    multiway_raise_all_in: false,
    nearest: false,
    tiny_check: false,
    small_folds: false,
    tiny_folds: false,
    tiny_first_folds: false,
    small_folds_many: false,
    big_between: false,
    small_fifth: false,
    coin: 0,
    book: None,
};

struct Seats<P: WeakPlayers> {
    players: Arc<P>,
    chance: f64,
    /// The player in each seat and what it remembers, `None` for our own strategy.
    who: [Option<(u32, P::Memory)>; MAX_PLAYERS],
    /// The hand at each decision point of the last line asked about, from the first on: the
    /// decisions of one deal share most of their lines.
    line: Vec<(u32, State)>,
    /// That line.
    path: Vec<u8>,
}

impl<P: WeakPlayers> Seats<P> {
    /// Plays the line out as far as it isn't yet, and gives the hand at its end.
    fn play<B: Bucketer>(&mut self, game: &TableGame<B>, path: &[u8]) -> &(u32, State) {
        let same = self.path.iter().zip(path).take_while(|(a, b)| a == b).count();
        self.path.truncate(same);
        self.line.truncate(same + 1);
        for &a in &path[same..] {
            let (at, hand) = self.line.last().expect("the first decision is there");
            let action = game.tree().actions(*at).nth(a as usize).expect("an action of the tree");
            let mut next = hand.clone();
            next.apply(action).expect("the tree holds legal actions");
            let TableNext::Node(to) = game.tree().next(*at, a as usize) else {
                unreachable!("somebody is still to act");
            };
            self.line.push((to, next));
            self.path.push(a);
        }
        self.line.last().expect("the first decision is there")
    }
}

impl<B: Bucketer + Sync, P: WeakPlayers> Visiting<TableGame<B>> for Seats<P> {
    fn sit(&mut self, game: &TableGame<B>, deal: &HandDeal, player: usize, rng: &mut Rng) -> u16 {
        let mut seats = 0;
        for seat in (0..game.players()).filter(|&s| s != player) {
            self.who[seat] = (rng.next_f64() < self.chance).then(|| {
                seats |= 1 << seat;
                (self.players.draw(rng.next_u64()), P::Memory::default())
            });
        }
        if seats == 0 {
            return 0;
        }
        let mut cards = Deal {
            hole: [[0; 2]; MAX_PLAYERS],
            board: deal.board,
        };
        cards.hole[..deal.hole.len()].copy_from_slice(&deal.hole);
        // The traversing seat holds many hands at once. Nobody looks at this one.
        cards.hole[player] = deal.hands[0];
        let root = match self.line.first() {
            Some((_, root)) => root.with_deal(cards),
            None => table_root_with_ante(game.players(), game.stack_bb(), game.rules().ante)
                .expect("the game's own table")
                .with_deal(cards),
        };
        self.path.clear();
        self.line.clear();
        self.line.push((game.first(), root.expect("the trainer deals different cards")));
        seats
    }

    fn act(&mut self, game: &TableGame<B>, _: &HandDeal, path: &[u8], id: u32, rng: &mut Rng) -> usize {
        self.play(game, path);
        let (at, hand) = self.line.last().expect("just played");
        assert_eq!(*at, id, "the line played out leads to another decision point");
        let seat = hand.current_player().expect("somebody is to act");
        let (who, memory) = self.who[seat].as_mut().expect("a weak player's seat");
        let action = self.players.act(*who, hand, memory, rng.next_u64());
        on_the_tree(game, id, hand, action, rng)
    }
}

/// Which of decision point `at`'s actions a move at `hand` is, by its place there.
fn on_the_tree<B: Bucketer>(game: &TableGame<B>, at: u32, hand: &State, action: Action, rng: &mut Rng) -> usize {
    // Most moves are on the menu as they are.
    if let Some(i) = game.tree().actions(at).position(|a| a == action) {
        return i;
    }
    match read_action(game.tree(), &RULES, at, hand, hand, action, false) {
        Some(Read::Edge(i)) => i,
        Some(Read::Between(m)) => m.pick(rng.next_f64()),
        // A raise where the tree has none.
        None => {
            let along = |a: Action| matches!(a, Action::Check | Action::Call);
            game.tree().actions(at).position(along).expect("staying in is on every menu")
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// This crate's own programs have nobody to seat, and a training that asks for weak seats is an error in them.
    #[test]
    fn a_program_without_weak_players_says_so() {
        let ask = |chance, kinds: &str| {
            let settings = WeakSeatsSettings { chance, kinds: kinds.into(), people: 1 };
            asked_for(&settings).err().expect("nobody was brought")
        };
        assert!(ask(0.1, "GTDR").contains("has no weak players"));
        for (chance, kinds) in [(0.0, "G"), (0.6, "G"), (f64::NAN, "G"), (0.1, ""), (0.1, "g")] {
            assert!(ask(chance, kinds).contains("`training.weak_seats`: a c"), "{chance} {kinds}");
        }
    }
}
