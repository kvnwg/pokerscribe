//! Empty chairs: a hand of three, four or five players as the same hand at a bigger table (`docs/research/runs/empty_chair/README.md`).
//!
//! A hand of five is a hand of six in which the first to act has folded; of four, the first two; of three, the first three. The blinds, the button and the
//! money are the same. So a strategy that only knows tables of six can play it: [`Chairs`] says who sits where at the bigger table and lays the hand out there.
//! This is the one place that knows how. Whoever shows a hand to such a strategy uses it (`arena::View::filled`, `search::chairs`).
//!
//! **What isn't the same:** the cards of those who folded. At a real table of six, a player who folds first has mostly bad cards, so a few more aces are left for
//! the others. An empty chair has no cards at all. A strategy file can't know that; a search that counts only the hands still in isn't touched by it.
//!
//! Two players are another game: the button posts the small blind and acts first before the flop, last after it. At a bigger table nobody sits like that, so
//! two players are never laid out. Neither is a table with an ante, because an empty chair can't post one and the pot would be another.

use crate::cards::{Card, Deal};
use crate::state::{Action, Config, State};

/// Who sits where when `players` sit down at a table with more chairs. The button takes chair 0, the blinds 1 and 2, the next ones stay empty, and everybody
/// else sits as far before the button as before.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Chairs {
    players: usize,
    chairs: usize,
    button: usize,
}

impl Chairs {
    /// `None` where there is nothing to fill or it can't be done: at a table that is full, with two players, and with an ante.
    pub fn new(table: &Config, chairs: usize) -> Option<Chairs> {
        let (players, button) = (table.num_players(), table.button());
        assert!(chairs <= crate::MAX_PLAYERS, "{chairs} chairs; the engine takes up to {}", crate::MAX_PLAYERS);
        (players >= 3 && players < chairs && table.ante() == 0).then_some(Chairs { players, chairs, button })
    }

    /// How many chairs the bigger table has.
    pub fn chairs(&self) -> usize {
        self.chairs
    }

    /// The chair of the player in `seat`.
    pub fn at(&self, seat: usize) -> usize {
        assert!(seat < self.players);
        let from_button = (seat + self.players - self.button) % self.players;
        if from_button < 3 { from_button } else { from_button + self.chairs - self.players }
    }

    /// The seat of whoever sits in `chair`; `None` for an empty one.
    pub fn seat(&self, chair: usize) -> Option<usize> {
        (0..self.players).find(|&seat| self.at(seat) == chair)
    }

    /// The empty chairs, a bit for each.
    pub fn empty(&self) -> u8 {
        (0..self.chairs).filter(|&c| self.seat(c).is_none()).fold(0, |all, c| all | 1 << c)
    }

    /// The bigger table. An empty chair has as many chips as the richest player, so that a table where everybody has the same stays one.
    fn table(&self, config: &Config) -> Config {
        let rich = *config.stacks().iter().max().expect("players");
        let stacks: Vec<_> = (0..self.chairs).map(|c| self.seat(c).map_or(rich, |seat| config.stacks()[seat])).collect();
        Config::new(&stacks, config.small_blind(), config.big_blind(), config.ante(), 0).expect("a table with more chairs")
    }

    /// The hand at the bigger table after `moves`, everybody's cards and the board as in `deal`. The empty chairs have folded before anybody moved; they hold cards
    /// that nobody else has and that mean nothing.
    pub fn lay(&self, config: &Config, deal: &Deal, moves: impl IntoIterator<Item = Action>) -> State {
        let hole = |seat: usize| deal.hole[seat];
        let used = (0..self.players).flat_map(hole).chain(deal.board).fold(0u64, |all, c| all | 1 << c);
        let mut spare = (0..52 as Card).filter(|c| used >> c & 1 == 0);
        let mut card = || spare.next().expect("a card is left");
        let hands: Vec<[Card; 2]> = (0..self.chairs).map(|c| self.seat(c).map_or_else(|| [card(), card()], hole)).collect();
        let deal = Deal::new(&hands, deal.board).expect("different cards");
        let mut s = State::new(&self.table(config), deal).expect("a deal for this table");
        for _ in self.players..self.chairs {
            debug_assert!(s.current_player().is_some_and(|c| self.seat(c).is_none()), "the empty chairs come first");
            s.apply(Action::Fold).expect("whoever comes first owes the blind");
        }
        for action in moves {
            s.apply(action).expect("a legal move is legal with more chairs");
        }
        s
    }

    /// [`Chairs::lay`] for a hand as it stands.
    pub fn laid(&self, s: &State) -> State {
        let config = Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("the hand started from a valid table");
        let laid = self.lay(&config, s.deal(), s.history().iter().map(|m| m.action));
        debug_assert_eq!(laid.pot(), s.pot());
        debug_assert_eq!(laid.current_player(), s.current_player().map(|seat| self.at(seat)));
        laid
    }
}
