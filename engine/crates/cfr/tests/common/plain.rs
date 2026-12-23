//! A game without its speed-ups: what `Game::look` and `Game::visit` must not change.

use cfr::{Action, Game, InfoKey, Node, Rng};

/// `G` with the default `look` (nothing) and `visit` (plays on a copy).
pub struct Plain<G>(pub G);

impl<G: Game> Game for Plain<G> {
    type State = G::State;

    fn num_players(&self) -> usize {
        self.0.num_players()
    }
    fn root(&self) -> G::State {
        self.0.root()
    }
    fn node(&self, state: &G::State) -> Node {
        self.0.node(state)
    }
    fn chance_outcomes(&self, state: &G::State, out: &mut Vec<(Action, f64)>) {
        self.0.chance_outcomes(state, out)
    }
    fn legal_actions(&self, state: &G::State, out: &mut Vec<Action>) {
        self.0.legal_actions(state, out)
    }
    fn apply(&self, state: &mut G::State, action: Action) {
        self.0.apply(state, action)
    }
    fn info_key(&self, state: &G::State) -> InfoKey {
        self.0.info_key(state)
    }
    fn utility(&self, state: &G::State, player: usize) -> f64 {
        self.0.utility(state, player)
    }
    fn sample_chance(
        &self,
        state: &G::State,
        rng: &mut Rng,
        scratch: &mut Vec<(Action, f64)>,
    ) -> Action {
        self.0.sample_chance(state, rng, scratch)
    }
    fn prune_exempt(&self, state: &G::State) -> bool {
        self.0.prune_exempt(state)
    }
}
