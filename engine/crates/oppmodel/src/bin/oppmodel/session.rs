//! A heads-up session: our side (the blueprint, standing in for the agent) against one
//! simulator bot, 20 big blinds a seat every hand, the button alternating; after each hand
//! the observer's view of the bot as a [`HandObs`].

use std::sync::Arc;

use arena::simbots::SimBot;
use arena::{mix, play_hand, Player};
use blueprint::{Blueprint, Buckets};
use nlhe::{Config, Deal};
use oppmodel::observe::ObserveInfo;
use oppmodel::{HandObs, Observer};


pub type Bp = Blueprint<Arc<Buckets>>;

pub const US: usize = 0;
pub const THEM: usize = 1;

/// What a session hands to its caller after each hand.
pub struct Played<'s> {
    pub index: usize,
    pub obs: &'s HandObs,
    pub info: ObserveInfo,
    /// The switcher's phase this hand (0 station, 1 maniac); 0 for the others.
    pub phase: u64,
}

pub fn play_session(bp: &Arc<Bp>, bot: &str, number: u64, hands: usize, seed: u64, mut each: impl FnMut(Played<'_>)) {
    let stack = bp.game().config().stack;
    let (sb, bb) = (bp.game().config().small_blind, bp.game().config().big_blind);
    let ours = blueprint::seat::answering_agent("B", Arc::clone(bp));
    let switches = bot == "switcher";
    // The wildcards are the five bots of a table; the other styles take any number.
    let number = if bot == "wildcard" { number % 5 } else { number };
    let bot = SimBot::named(&format!("{bot}#{number}")).expect("a known bot");
    let mut players: Vec<Box<dyn Player>> = vec![ours.player(), Box::new(bot)];
    let mut observer = Observer::new(bp.as_ref());
    let mut obs = HandObs::default();
    for i in 0..hands {
        let button = i % 2;
        let config = Config::new(&[stack, stack], sb, bb, 0, button).expect("a valid table");
        let deal = Deal::from_seed(mix(seed, 2 * i as u64), 2, button);
        let seeds = [mix(seed, 2 * i as u64 + 1), mix(seed ^ 0x5EED, 2 * i as u64 + 1)];
        let phase = ((i as u64 + 7 * number) / 30) % 2;
        let played = play_hand(&config, deal, &mut players, &seeds).expect("a valid deal");
        let info = observer.observe(&played.state, US, THEM, &mut obs);
        each(Played {
            index: i,
            obs: &obs,
            info,
            phase: if switches { phase } else { 0 },
        });
    }
}
