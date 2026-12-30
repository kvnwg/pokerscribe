//! LAB: how far the judge of rivers with three players or more (`search::quality::vector`) is from a true equilibrium when everybody holds
//! many hands (`docs/research/runs/big_pots/README.md`, point 2). It lets two of the others hold the same card. The exact measure doesn't.
//!
//! river_floor HANDS[,HANDS...] PASSES SPOTS: three players, HANDS hands a seat at drawn weights; what their best replies win together, in shares of the pot.
use nlhe::{Action, Config, Deal, State, Street};
use lbr::NUM_COMBOS;
use search::multi::{choose, exact_on, DepthRule, ExactHands, MultiSettings, MultiSolve, MultiSpot};
use search::quality::vector::River;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let (passes, spots): (u32, u64) = (args[1].parse().unwrap(), args[2].parse().unwrap());
    for hands in args[0].split(',').map(|h| h.parse::<usize>().unwrap()) {
        for seed in 1..=spots {
            let mut state = State::new(&Config::new(&[10_000; 3], 50, 100, 0, 0).unwrap(), Deal::from_seed(seed, 3, 2)).unwrap();
            while state.street() != Street::River {
                let a = if state.legal_actions().check { Action::Check } else { Action::Call };
                state.apply(a).unwrap();
            }
            let mut rng = cfr::Rng::new(seed);
            let weights: Vec<Vec<f64>> = (0..3).map(|_| (0..NUM_COMBOS).map(|_| if rng.next_f64() < hands as f64 / NUM_COMBOS as f64 { 0.2 + 0.8 * rng.next_f64() } else { 0.0 }).collect()).collect();
            let choice = choose(&state, &[], DepthRule::END);
            let spot = MultiSpot { start: &state, board: state.board(), ranges: weights.iter().map(|w| Some(&w[..])).collect(), extras: &[], depth: DepthRule::END, rollout: None, frozen: &[] };
            let empty = MultiSolve::new(&spot, &choice.rung.menus, ExactHands, &MultiSettings::default()).unwrap();
            let mut river = River::new(empty.tree(), state.board(), empty.game().ranges());
            river.run(passes);
            let policy = |n: u32, c: usize, o: &mut [f64]| river.average(n, c, o);
            println!("{hands} hands a seat, spot {seed}, {} decisions: {:.4} of the pot", empty.tree().decisions(), exact_on(empty.game(), &policy, 1).nash_conv_share());
        }
    }
}
