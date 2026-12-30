//! How do the exam's weak players answer a bet after the flop, and what do our kinds of model expect? On the same spots and the same hands: at every such decision the player's own
//! book says how likely each hand is after what it did, and how often it folds and raises with it. Each kind of ours is asked the same question about the same hands, as the mean of
//! the 12 models that a council asks first. For looking only (`docs/research/runs/council/rest/README.md`). `G real` and `R real` are the same models with the word `draws=real`
//! (`docs/research/runs/council/draws/README.md`).
//!
//! answers KIND TABLES FIRST COUNT HANDS: so many tables of formula, amateur or learned players, with a wild player in our chair, who bets and raises any size.
//! The folk (KIND folk, the open people only) have no such book: there it counts what they really did with the hand they really held, and asks our kinds about that hand.

use arena::{mix, Agent, Player, SessionConfig, View};
use blueprint::seat::visible_state;
use council::cards::{mask, Starts, HANDS};
use council::dice::Dice;
use council::fitted::places;
use council::models::{library, Boards, Kind, Model};
use council::spot::{check_or_call, check_or_fold, raise_to, Did, Facts, Seen};
use council::unlike;
use exam::open_book::Open;
use nlhe::{Action, Config, State};

struct Wild;

impl Player for Wild {
    fn act(&mut self, view: &View<'_>) -> Action {
        let s = visible_state(view);
        let (f, mut dice) = (Facts::of(&s), Dice::new(view.seed()));
        match dice.unit() {
            x if x < 0.4 => raise_to(&s, f.bet + dice.between(0.3, 1.8) * (f.pot + f.to_call)),
            x if x < 0.8 => check_or_call(&f),
            _ => check_or_fold(&f),
        }
    }
}

const PRICES: [f64; 3] = [0.222, 0.308, 0.375];
const SAYS: [&str; 7] = ["truth", "G", "T", "D", "R", "G real", "R real"];
const SOURCES: usize = SAYS.len();
/// By street, price, how good the hand is, and who says it: how much it counted, folded and raised.
type Sums = Vec<[f64; 3]>;

fn at(street: usize, price: usize, class: usize, source: usize) -> usize {
    ((street * 4 + price) * 3 + class) * SOURCES + source
}

fn count(sums: &mut Sums, game: &Config, s: &State, ids: &[u32], five: Option<&[Open]>, kinds: &[Vec<Model>]) {
    let mut now = State::new(game, *s.deal()).expect("the same cards");
    let mut held: Vec<Vec<f64>> = vec![vec![]; ids.len()];
    let mut boards = Boards::default();
    for m in s.history() {
        let seat = m.seat as usize;
        if ids[seat] > 0 {
            let book = five.map(|x| &x[ids[seat] as usize - 1]);
            let view = View::new(&now, seat, 0);
            let range = &mut held[seat];
            if range.is_empty() {
                *range = vec![1.0; HANDS];
                if book.is_none() {
                    let held = mask(&s.deal().hole[seat]);
                    range.iter_mut().zip(&Starts::get().hands).for_each(|(w, x)| *w = (mask(x) == held) as u64 as f64);
                }
            }
            let dead = mask(now.board());
            range.iter_mut().zip(&Starts::get().hands).filter(|x| dead & mask(x.1) != 0).for_each(|(w, _)| *w = 0.0);
            let f = Facts::of(&now);
            let sum: f64 = range.iter().sum();
            if !f.preflop && !f.free() && sum > 0.0 {
                boards.see(now.board());
                let street = now.street().index() - 1;
                let price = PRICES.iter().filter(|x| f.price() > **x).count();
                let places = places(&boards, street + 1);
                let mut add = |source: usize, part: usize, weights: &[f64], share: f64| {
                    for (w, z) in weights.iter().zip(&places).filter(|x| *x.0 > 0.0) {
                        let class = if *z > 0.6 { 0 } else { (*z < 0.0) as usize + 1 };
                        sums[at(street, price, class, source)][part] += w / sum * share;
                    }
                };
                (0..SOURCES).for_each(|source| add(source, 0, range, 1.0));
                for (part, did, action) in [(1, Did::Fold, Action::Fold), (2, Did::Raise, Action::RaiseTo(2 * now.max_bet()))] {
                    let mut weights = range.clone();
                    match book {
                        Some(book) => book.weigh(&view, did as usize, &mut weights),
                        None if Did::of(m.action) as usize == did as usize => {}
                        None => weights.fill(0.0),
                    }
                    add(0, part, &weights, 1.0);
                    let seen = Seen::new(&now, action);
                    if did == Did::Raise && !f.can_raise {
                        continue;
                    }
                    for (k, models) in kinds.iter().enumerate() {
                        for model in models {
                            let mut weights = range.clone();
                            model.weigh(&boards, &seen, &mut weights);
                            add(k + 1, part, &weights, 1.0 / models.len() as f64);
                        }
                    }
                }
            }
            if let Some(book) = book {
                book.weigh(&view, Did::of(m.action) as usize, range);
            }
        }
        now.apply(m.action).expect("a legal move");
    }
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [kind, tables, first, count_tables, hands] = &args[..] else { panic!("answers KIND TABLES FIRST COUNT HANDS") };
    let number = |x: &String| x.parse::<u64>().expect("a number");
    let (kind, tables, first, count_tables, hands) = ((kind != "folk").then(|| exam::Kind::named(kind).expect("formula, amateur, learned or folk")), number(tables), number(first), number(count_tables), number(hands));
    let mut kinds: Vec<Vec<Model>> =
        library(&Kind::ALL, 1, None).into_iter().map(|models| unlike::order(&models).into_iter().take(12).map(|i| models[i].clone()).collect()).collect();
    // The same twelve: a council with the word asks its models in the old order.
    for kind in [Kind::Invented, Kind::Amateurs] {
        let models = &kinds[Kind::ALL.iter().position(|k| *k == kind).expect("one of the four")];
        kinds.push(models.iter().map(|m| m.clone().with_real_draws()).collect());
    }
    let usual = SessionConfig::new(tables, 1);
    let game = Config::new(&[usual.stack; 6], usual.small_blind, usual.big_blind, 0, 0).expect("a table");
    let part = |thread: u64| {
        let mut sums: Sums = vec![[0.0; 3]; 3 * 4 * 3 * SOURCES];
        for table in (first..first + count_tables).filter(|t| t % 4 == thread) {
            let five = kind.map(|kind| Open::table(kind, tables, table).expect("a tuning seed"));
            let others = five.as_ref().map_or_else(|| folk::tables::table(tables, table).expect("open people"), |x| x.iter().map(|x| x.agent("open")).collect());
            let mut players: Vec<Box<dyn Player>> = std::iter::once(Agent::new("wild", || Box::new(Wild))).chain(others).map(|x| x.player()).collect();
            players.iter_mut().for_each(|p| p.begin_session(0));
            let (mut ids, mut decisions) = ((0..6).collect::<Vec<u32>>(), arena::Decisions::new());
            for h in 0..hands {
                let deal = mix(mix(tables, table), 0xA25 + h);
                let seeds: Vec<u64> = ids.iter().map(|&id| mix(mix(deal, 1), id as u64)).collect();
                let hand = arena::play_hand_known(&game, &nlhe::Rake::NONE, nlhe::Deal::from_seed(deal, 6, 0), &mut players, &seeds, &ids, &mut decisions).expect("a seeded deal is valid");
                count(&mut sums, &game, &hand.state, &ids, five.as_deref(), &kinds);
                players.rotate_right(1);
                ids.rotate_right(1);
            }
        }
        sums
    };
    let sums = std::thread::scope(|scope| {
        let parts: Vec<_> = (0..4).map(|k| scope.spawn(move || part(k))).collect();
        let add = |mut a: Sums, b: Sums| {
            a.iter_mut().flatten().zip(b.iter().flatten()).for_each(|(a, b)| *a += b);
            a
        };
        parts.into_iter().map(|x| x.join().expect("a part")).reduce(add).expect("four parts")
    });
    println!("street,price,hand,share,who,folds,raises");
    let mut all = 0.0;
    (0..3).for_each(|s| (0..4).for_each(|p| (0..3).for_each(|c| all += sums[at(s, p, c, 0)][0])));
    for (s, street) in ["flop", "turn", "river"].iter().enumerate() {
        for (p, price) in ["to 0.4 pot", "to 0.8", "to 1.5", "more"].iter().enumerate() {
            for (c, class) in ["good", "middle", "weak"].iter().enumerate() {
                for (k, who) in SAYS.iter().enumerate() {
                    let [n, fold, raise] = sums[at(s, p, c, k)];
                    println!("{street},{price},{class},{:.4},{who},{:.4},{:.4}", n / all, fold / n, raise / n);
                }
            }
        }
    }
}
