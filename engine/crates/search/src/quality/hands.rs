//! The hands the checks look at: played at the simulator's seven tuning tables and among copies
//! of the file, never at a held-out table.

use std::sync::Arc;

use abstract_game::Bucketer;
use arena::simbots;
use arena::{Agent, Player, View};
use blueprint::TableBlueprint;
use cfr::Rng;
use lbr::{ActionProbs, PublicState};
use nlhe::{Action, Card, Config, State, Street};

use crate::cards::mix;

/// The seat of the player the checks are about.
pub const HERO: usize = 0;

/// The name of the table of copies.
pub const COPIES: &str = "copies";

/// Who sits with the hero.
pub struct Table {
    pub name: &'static str,
    /// The five others; empty: the file itself in every seat.
    others: Vec<Agent>,
}

/// Five copies of the file, then the seven tuning tables. A held-out table can't be named here.
pub fn tables() -> Vec<Table> {
    let copies = Table {
        name: COPIES,
        others: Vec::new(),
    };
    let tuning = simbots::TABLES[..simbots::TUNING_TABLES].iter().map(|(name, _)| {
        let (others, held_out) = simbots::table(name).expect("a table of the list");
        assert!(!held_out, "{name} is held out");
        Table { name, others }
    });
    std::iter::once(copies).chain(tuning).collect()
}

/// The table `name` of [`tables`].
pub fn table(name: &str) -> Table {
    tables().into_iter().find(|t| t.name == name).expect("a table of the checks")
}

/// A hand played: every state somebody acted at, with the action.
pub struct Played {
    pub deal: u64,
    pub moves: Vec<(State, Action)>,
}

impl Played {
    /// The state at the start of `street`, before its first action, if the hero was in it and
    /// somebody could act.
    pub fn start_of(&self, street: Street) -> Option<&State> {
        let (state, _) = self.moves.iter().find(|(s, _)| s.street() == street)?;
        (!state.is_folded(HERO)).then_some(state)
    }
}

/// The plain player under a searcher: what the checks' hands are played with.
pub trait Plain: Sync + Send {
    /// Its probabilities with `hole` for the seat to act at `state`.
    fn probs(&self, state: &State, hole: [Card; 2]) -> ActionProbs;
    /// Its table: the seats, and the stacks in big blinds.
    fn table(&self) -> (usize, u32);
}

impl<B: Bucketer + Sync + Send> Plain for TableBlueprint<B> {
    fn probs(&self, state: &State, hole: [Card; 2]) -> ActionProbs {
        let mut out = ActionProbs::new();
        self.action_probs_uncounted(&PublicState::new(state), hole, &mut out);
        out
    }

    fn table(&self) -> (usize, u32) {
        (self.game().players(), self.game().stack_bb())
    }
}

impl<P: Plain + ?Sized> Plain for Arc<P> {
    fn probs(&self, state: &State, hole: [Card; 2]) -> ActionProbs {
        (**self).probs(state, hole)
    }

    fn table(&self) -> (usize, u32) {
        (**self).table()
    }
}

/// Deal `deal` of the stream `seed` at `table`, the button moving a seat a deal. `hero` plays the
/// hero's seat: the state, and a uniform draw for its choice.
pub fn play<P: Plain + ?Sized>(
    file: &P,
    table: &Table,
    seed: u64,
    deal: u64,
    hero: &mut dyn FnMut(&State, f64) -> Action,
) -> Played {
    let (players, stack) = file.table();
    let config = Config::new(&vec![stack * 100; players], 50, 100, 0, deal as usize % players);
    let deal_seed = mix(mix(seed) ^ deal);
    let mut state = State::from_seed(&config.expect("a table"), deal_seed);
    let mut draws = Rng::new(mix(deal_seed ^ 0x6472_6177));
    let mut bots: Vec<Box<dyn Player>> = table.others.iter().map(|a| a.player()).collect();
    let mut moves = Vec::new();
    while let Some(seat) = state.current_player() {
        let draw = draws.next_f64();
        let action = if seat == HERO {
            hero(&state, draw)
        } else if let Some(bot) = bots.get_mut(seat - 1) {
            let view = View::new(&state, seat, mix(deal_seed ^ seat as u64));
            let action = bot.act(&view);
            if state.clone().apply(action).is_ok() { action } else { view.check_or_fold() }
        } else {
            file_action(file, &state, draw)
        };
        moves.push((state.clone(), action));
        state.apply(action).expect("a legal action");
    }
    Played { deal, moves }
}

/// What the file plays at `state`, chosen by the uniform `draw`.
pub fn file_action<P: Plain + ?Sized>(file: &P, state: &State, draw: f64) -> Action {
    let seat = state.current_player().expect("somebody to act");
    file.probs(state, state.hole_cards(seat)).sample(draw).expect("a play")
}

/// `state`, at the start of a round after the flop, moved to the hero's first decision by checks
/// of the seats before it.
pub fn hero_to_act(state: &State) -> State {
    let mut s = state.clone();
    while s.current_player().is_some_and(|p| p != HERO) {
        s.apply(Action::Check).expect("a check opens a round");
    }
    s
}
