//! Tables of our own practice players (`council::practice`), for the programs that measure. By the letter of the maker: G, T, D or R.

use std::sync::{Arc, OnceLock};

use arena::{mix, Agent, Player, View};
use council::dice::Dice;
use council::doubles::Doubles;
use council::learned::Types;
use council::models::{Kind, Model};
use council::practice::{Others, Practice};
use nlhe::Action;

/// Whether a seed of the players or of the cards is one of the better reading's, of the page about more kinds, of the one about each kind's say or of the learned
/// judge's, of the braver councils' and of the learner for the answers'.
pub fn seed(seed: u64) -> bool {
    (1_317_881..=1_317_940).contains(&seed) || (1_318_106..=1_318_165).contains(&seed) || (1_318_521..=1_318_560).contains(&seed) || (1_320_301..=1_320_340).contains(&seed) || (1_320_351..=1_320_360).contains(&seed) || (1_320_421..=1_320_480).contains(&seed) || (1_321_381..=1_321_420).contains(&seed)
}

/// People whom the council's library has never seen, from the audit's "odd" files.
fn others() -> &'static Others {
    static OTHERS: OnceLock<Others> = OnceLock::new();
    OTHERS.get_or_init(|| {
        let read = |name: &str| {
            let path = format!("{}/../../../docs/research/runs/audit_2026_12_23/programs/pops/{name}.bin", env!("CARGO_MANIFEST_DIR"));
            std::fs::read(&path).unwrap_or_else(|e| panic!("{path}: {e}"))
        };
        Others {
            types: ["small-odd", "big-odd"].map(|x| Arc::new(Types::from_bytes(&read(x)).expect("types"))).to_vec(),
            doubles: ["doubles-small-odd2", "doubles-big-odd2"].map(|x| Arc::new(Doubles::from_bytes(&read(x)).expect("doubles"))).to_vec(),
        }
    })
}

/// A maker by its letter: one of the four, the folk have a crate of their own.
pub fn maker(name: &str) -> Option<Kind> {
    let mut letters = name.chars();
    letters.next().and_then(Kind::of_letter).filter(|x| Kind::ALL.contains(x) && letters.next().is_none())
}

fn drawn(maker: Kind, seed: u64) -> Practice {
    Practice::drawn(maker, others(), &mut Dice::new(seed))
}

/// The five of a session.
fn five(maker: Kind, seed: u64, session: u64) -> impl Iterator<Item = Practice> {
    (0..5).map(move |seat| drawn(maker, mix(mix(mix(seed, 90 + maker.letter() as u64), session), seat)))
}

pub fn agents(maker: Kind, seed: u64, session: u64) -> Vec<Agent> {
    five(maker, seed, session).map(|x| Agent::of("practice", Seat(x))).collect()
}

/// Five of a wide crowd, another crowd every session ([`council::invented::Invented::of_crowd`]). In the learner's practice only.
#[allow(dead_code)]
pub fn wide(seed: u64, session: u64) -> Vec<Agent> {
    let crowd = mix(mix(seed, 78), session);
    let one = |seat: u64| Practice::Invented(council::invented::Invented::of_crowd(Dice::new(crowd), &mut Dice::new(mix(crowd, 1 + seat))));
    (0..5u64).map(|seat| Agent::of("practice", Seat(one(seat)))).collect()
}

/// The five as open books.
pub fn truth(maker: Kind, seed: u64, session: u64) -> Vec<Model> {
    five(maker, seed, session).map(|x| Model::Open(Arc::new(x))).collect()
}

/// In a seat. It remembers nothing: its dice come from the hand's seed and how far the hand has gone.
#[derive(Clone)]
struct Seat(Practice);

impl Player for Seat {
    fn act(&mut self, view: &View<'_>) -> Action {
        use council::models::OpenBook;
        let s = blueprint::seat::visible_state(view);
        self.0.act(&s, mix(view.seed(), s.history().len() as u64))
    }
}
