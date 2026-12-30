//! The attackers that the measuring programs send: LBR6's settings by their names, and a few more that nobody else uses, for the search for a better
//! strike (`docs/research/runs/council/bold/safety/README.md`).

use lbr6::config::{Bet, Lbr6Config, StreetPolicy};

/// `trap-turn` waits on the flop only, `trap-river` weighs more sizes when it bets the river, `trap-all` also plays its best before the flop, `half6` bets half a pot
/// or all in on every street, `trap-half` waits like `trap6` and then bets half a pot, a pot or all in. `trap-menu` is `trap-all` with five sizes for each of its bets. `trap-quiet` is `trap-all` who may also bet on the flop and the turn if that makes
/// him look more like us (`fill.rs`). Every other name is LBR6's own.
pub fn attacker(name: &str) -> Option<Lbr6Config> {
    use Bet::{AllIn, MinRaise, Pot};
    let fcpa = || vec![Pot(1.0), AllIn];
    let config = match name {
        "trap-turn" => Lbr6Config::post_grid([vec![], fcpa(), fcpa()]),
        "trap-river" => Lbr6Config::post_grid([vec![], vec![], vec![MinRaise, Pot(0.2), Pot(0.5), Pot(1.0), Pot(2.0), AllIn]]),
        "trap-half" => Lbr6Config::post_grid([vec![], vec![], vec![Pot(0.5), Pot(1.0), AllIn]]),
        "half6" => Lbr6Config::post_grid([vec![Pot(0.5), AllIn], vec![Pot(0.5), AllIn], vec![Pot(0.5), AllIn]]),
        "trap-all" => {
            let mut config = Lbr6Config::trap6();
            config.streets[0] = StreetPolicy::Local { bets: fcpa() };
            config
        }
        "trap-quiet" => {
            let mut config = Lbr6Config::post_grid([vec![Pot(0.5), Pot(1.0)], vec![Pot(0.5), Pot(1.0)], vec![Pot(0.5), Pot(1.0), AllIn]]);
            config.streets[0] = StreetPolicy::Local { bets: fcpa() };
            config
        }
        "trap-menu" => {
            let mut config = Lbr6Config::post_grid([vec![], vec![], vec![MinRaise, Pot(0.5), Pot(1.0), Pot(2.0), AllIn]]);
            config.streets[0] = StreetPolicy::Local { bets: vec![MinRaise, Pot(0.5), Pot(1.0), Pot(2.0), AllIn] };
            config
        }
        _ => return Lbr6Config::named(name),
    };
    Some(config.renamed(name))
}
