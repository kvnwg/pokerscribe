//! The council's models as weak players at the trainer's practice table: at random points of the
//! real tree the moves drawn in the trainer are the moves that the model makes by its own chances.

use std::sync::{Arc, OnceLock};

use abstract_game::{map_size, pot_fraction, preflop_class, Bucketer, HandDeal, Limp, Street, TableGame, TableNext};
use blueprint::{
    export_streamed, DenseSettings, FileGame, FreeOpponentsSettings, StrategyFile, TableSpec, Training, WeakPlayers,
    WeakSeats, WeakSeatsSettings,
};
use cfr::{HandGame, Mccfr, Rng, Solver, Visitors};
use council::cards::Starts;
use council::dice::Dice;
use council::invented::LEAST;
use council::models::{Boards, Kind, Memo, Model};
use council::population::{seats, Population};
use council::spot::Seen;
use nlhe::{Action, Card, Config, Deal, State, MAX_PLAYERS};

/// Card groups don't matter to a weak player: one after the flop.
struct One;

impl Bucketer for One {
    fn num_buckets(&self, street: Street) -> u64 {
        if street == Street::Preflop { 169 } else { 1 }
    }
    fn bucket(&self, hole: [Card; 2], board: &[Card]) -> u64 {
        if board.is_empty() { preflop_class(hole) as u64 } else { 0 }
    }
}

/// The bigger tree, where everybody may limp and limped lines meet at the flop: 19 million decision points.
fn game() -> &'static TableGame<One> {
    static GAME: OnceLock<TableGame<One>> = OnceLock::new();
    GAME.get_or_init(|| {
        let mut menus = blueprint::table_menus("six-mwi").unwrap();
        menus.limp = Limp::Merged;
        TableGame::new(6, 100, &menus, One, 1 << 25).unwrap()
    })
}

/// One and the same player for every seat and deal.
struct Only(Arc<Population>, u32);

impl WeakPlayers for Only {
    type Memory = Memo;
    fn draw(&self, _: u64) -> u32 {
        self.1
    }
    fn act(&self, who: u32, s: &State, memory: &mut Memo, luck: u64) -> Action {
        self.0.act(who, s, memory, luck)
    }
}

/// A random line of the tree that ends where somebody other than `me` is to act: the actions'
/// places, the decision point, and the same hand played by `nlhe` alone.
fn line(game: &TableGame<One>, deal: &HandDeal, me: usize, rng: &mut Rng) -> Option<(Vec<u8>, u32, State)> {
    let mut cards = Deal { hole: [[0; 2]; MAX_PLAYERS], board: deal.board };
    cards.hole.copy_from_slice(&deal.hole);
    cards.hole[me] = deal.hands[0];
    let mut hand = State::new(&Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap(), cards).unwrap();
    let (mut path, mut at) = (Vec::new(), 0);
    for _ in 0..rng.below(18) {
        // Mostly staying in, so that many lines get past the flop.
        let mut actions = game.tree().actions(at);
        let along = actions.position(|a| matches!(a, Action::Check | Action::Call));
        let a = match along {
            Some(a) if rng.below(10) < 7 => a,
            _ => rng.below(game.tree().node(at).num_actions()),
        };
        let TableNext::Node(next) = game.tree().next(at, a) else { break };
        hand.apply(game.tree().actions(at).nth(a).unwrap()).unwrap();
        path.push(a as u8);
        at = next;
    }
    (hand.current_player() != Some(me)).then_some((path, at, hand))
}

/// Where a move belongs on the menu, written again from the rules' words: itself; a call or a check; the
/// menu's all-in for one that leaves at most a quarter of the pot behind; else the sizes around it by the mapping.
fn shares_on_the_menu(game: &TableGame<One>, at: u32, s: &State, action: Action) -> Vec<(usize, f64)> {
    let menu: Vec<Action> = game.tree().actions(at).collect();
    if let Some(i) = menu.iter().position(|a| *a == action) {
        return vec![(i, 1.0)];
    }
    let Action::RaiseTo(to) = action else { panic!("{action:?} isn't on {menu:?}") };
    let me = s.current_player().unwrap();
    let most = s.stacks()[me] + s.bets()[me];
    let mut raises: Vec<(usize, u32)> = vec![];
    menu.iter().enumerate().for_each(|(i, a)| if let Action::RaiseTo(x) = a { raises.push((i, *x)) });
    let Some(&last) = raises.last() else {
        return vec![(menu.iter().position(|a| matches!(a, Action::Check | Action::Call)).unwrap(), 1.0)];
    };
    if last.1 == most && raises.len() > 1 {
        let pot = s.pot() + (to - s.bets()[me]) + (to - s.max_bet());
        let above = to > raises[raises.len() - 2].1;
        if to == most || above && (most - to) as f64 <= 0.25 * pot as f64 {
            return vec![(last.0, 1.0)];
        }
        raises.pop();
    }
    let sizes: Vec<f64> = raises.iter().map(|r| pot_fraction(s, r.1)).collect();
    let m = map_size(&sizes, pot_fraction(s, to));
    vec![(raises[m.lower].0, m.p_lower), (raises[m.upper].0, 1.0 - m.p_lower)]
}

/// How far drawn shares lie from the foretold ones: the squares' sum over what chance alone gives. About 1 is right.
#[derive(Default)]
struct Fit {
    squares: f64,
    chance: f64,
    cells: usize,
}

impl Fit {
    fn add(&mut self, seen: f64, n: f64, p: f64, noise: f64) {
        if p > 0.0 && p < 1.0 {
            self.squares += (seen - n * p).powi(2);
            self.chance += n * p * (1.0 - p) * noise;
            self.cells += 1;
        } else {
            assert_eq!(seen, n * p, "a sure thing");
        }
    }
    fn ratio(&self) -> f64 {
        self.squares / self.chance
    }
}

const POINTS: usize = 400;
const DRAWS: usize = 400;

#[test]
fn moves_in_the_trainer_are_the_models_own() {
    let game = game();
    println!("{} decision points", game.tree().len());
    let mut lines = 0;
    for kind in Kind::ALL {
        let people = Arc::new(Population::new(&[kind], 5));
        let mut rng = Rng::new(77 + kind as u64);
        let (mut deal, mut boards) = (HandDeal::default(), 0);
        // By the model's chances of each kind of move, and by its own moves elsewhere, the menu's sizes included.
        let (mut by_chance, mut by_moves) = (Fit::default(), Fit::default());
        let (mut told, mut drawn, mut raises) = ([0.0f64; 3], [0.0f64; 3], 0);
        let mut points = 0;
        while points < POINTS {
            let me = rng.below(6);
            game.deal_others(&mut deal, me, &mut rng);
            let Some((path, at, s)) = line(game, &deal, me, &mut rng) else { continue };
            points += 1;
            boards += (s.street() != Street::Preflop) as usize;
            let seat = s.current_player().unwrap();
            let who = people.draw(rng.next_u64());
            let mut visiting = WeakSeats::new(Arc::new(Only(people.clone(), who)), 1.0).visiting();
            let menu: Vec<Action> = game.tree().actions(at).collect();
            let (mut seen, mut own) = (vec![0.0; menu.len()], vec![0.0; menu.len()]);
            for _ in 0..DRAWS {
                assert_eq!(visiting.sit(game, &deal, me, &mut rng), 0b111111 & !(1 << me));
                seen[visiting.act(game, &deal, &path, at, &mut rng)] += 1.0;
                let action = people.model(who).act(&s, deal.hole[seat], &mut Memo::default(), &mut Dice::new(rng.next_u64()));
                raises += matches!(action, Action::RaiseTo(_)) as usize;
                shares_on_the_menu(game, at, &s, action).iter().for_each(|&(i, p)| own[i] += p);
            }
            let n = DRAWS as f64;
            for (x, y) in seen.iter().zip(&own) {
                // Two samples, each as noisy as the other.
                let p = (x + y) / (2.0 * n);
                if p > 0.0 && p < 1.0 {
                    by_moves.add(x - y + n * p, n, p, 2.0);
                }
            }
            // Fold, stay in, raise: with nothing on the menu to raise with, a raise is staying in.
            let part = |a: &Action| match a {
                Action::Fold => 0,
                Action::Check | Action::Call => 1,
                Action::RaiseTo(_) => 2,
            };
            let mut seen_by = [0.0; 3];
            menu.iter().zip(&seen).for_each(|(a, x)| seen_by[part(a)] += x);
            let mut on = Boards::default();
            on.see(s.board());
            let legal = s.legal_actions();
            let i = Starts::get().at(deal.hole[seat]);
            let chance = |a: Action| people.model(who).chance(&on, &Seen::new(&s, a), i);
            let mut of = [
                if legal.fold { chance(Action::Fold) } else { 0.0 },
                chance(if legal.check { Action::Check } else { Action::Call }),
                legal.raise.map_or(0.0, |r| chance(Action::RaiseTo(r.min_to))),
            ];
            if !menu.iter().any(|a| part(a) == 2) {
                of[1] = 1.0 - of[0];
                of[2] = 0.0;
            }
            for k in 0..3 {
                (told[k], drawn[k]) = (told[k] + of[k], drawn[k] + seen_by[k] / n);
                // The chances have a floor for what a model never does.
                if of[k] > LEAST && of[k] < 1.0 - 2.0 * LEAST {
                    by_chance.add(seen_by[k], n, of[k], 1.0);
                }
            }
            lines += 1;
        }
        let share = |x: [f64; 3]| x.map(|v| (1000.0 * v / POINTS as f64).round() / 10.0);
        println!(
            "{kind:?}: {boards} of {POINTS} points after the flop, {raises} raises. Fold, stay, raise: {:?}% drawn, {:?}% by its chances. \
             Off by {:.2} times luck by its chances ({} cells), {:.2} by its own moves ({})",
            share(drawn), share(told), by_chance.ratio(), by_chance.cells, by_moves.ratio(), by_moves.cells
        );
        assert!(boards > POINTS / 4 && raises > 1_000);
        assert!(by_moves.ratio() < 1.25, "its own moves: {}", by_moves.ratio());
        for k in 0..3 {
            assert!((told[k] - drawn[k]).abs() < 0.02 * POINTS as f64);
        }
        // Those who guess their hand's place from a few random hands stray from their exact chances.
        if matches!(kind, Kind::Learned | Kind::Amateurs) {
            assert!(by_chance.ratio() < 1.25, "its chances: {}", by_chance.ratio());
        }
    }
    assert_eq!(lines, 4 * POINTS);
}

/// Each of the others is weak with the chance asked for, the traversing player never, and every kind comes as often as any other.
#[test]
fn who_sits_down() {
    let game = game();
    let people = Arc::new(Population::parse("GTDR", 5).unwrap());
    let mut visiting = WeakSeats::new(people.clone(), 0.1).visiting();
    let (mut rng, mut deal, mut weak) = (Rng::new(3), HandDeal::default(), [0u32; 6]);
    let rounds = 60_000;
    for i in 0..rounds {
        let me = i % 6;
        game.deal_others(&mut deal, me, &mut rng);
        let seats = visiting.sit(game, &deal, me, &mut rng);
        assert_eq!(seats >> me & 1, 0);
        (0..6).for_each(|s| weak[s] += (seats >> s & 1) as u32);
    }
    for n in weak {
        assert!((n as f64 - 0.1 * rounds as f64 * 5.0 / 6.0).abs() < 300.0, "{weak:?}");
    }
    let mut kinds = [0u32; 4];
    for _ in 0..40_000 {
        let model = people.model(people.draw(rng.next_u64()));
        kinds[match model {
            Model::Invented(_) => 0,
            Model::Learned(..) => 1,
            Model::Double(_) => 2,
            Model::Amateur(_) => 3,
            _ => panic!("no such player"),
        }] += 1;
    }
    assert!(kinds.iter().all(|&n| (n as f64 - 10_000.0).abs() < 400.0), "{kinds:?}");
}

#[test]
fn kinds_by_their_letters() {
    assert_eq!(Population::parse("GR", 1).unwrap().kinds(), [Kind::Invented, Kind::Amateurs]);
    for bad in ["", "X", "GG", "G T"] {
        assert!(Population::parse(bad, 1).is_err(), "{bad}");
    }
}

/// A small real table: three players, 10 big blinds.
fn small() -> TableGame<One> {
    TableGame::new(3, 10, &blueprint::table_menus("minimal").unwrap(), One, 1 << 20).unwrap()
}

fn small_spec(weak: Option<WeakSeatsSettings>, free: Option<FreeOpponentsSettings>) -> TableSpec {
    TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: "".into(),
        training: Training {
            seed: 5,
            threads: 1,
            linear: Some([100, 800]),
            dense: Some(DenseSettings::default()),
            every_hand: true,
            hands_per_deal: Some(128),
            weak_seats: weak,
            free_opponents: free,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    }
}

type Small = Mccfr<TableGame<One>>;

fn held(s: &Small) -> (Vec<u64>, Vec<u64>) {
    let bits = |x: Vec<f64>| x.into_iter().map(f64::to_bits).collect();
    (bits(s.regrets()), bits(s.strategy_sums()))
}

/// With the council's players at the table and free opponents, on real cards: a run that was
/// stopped, saved and resumed is the unbroken one, bit for bit, and so is its file. The file's
/// header holds both settings, and it has the size of one without free opponents.
#[test]
fn a_stopped_run_goes_on_as_if_it_had_not() {
    let path = std::env::temp_dir().join(format!("practice-table-{}.ckpt", std::process::id()));
    let weak = WeakSeatsSettings { kinds: "GTDR".into(), chance: 0.2, seed: 5 };
    let file = |s: &Small, spec: &TableSpec| {
        let file = StrategyFile::from_table_solver(s, Some(spec.clone()), None, 0.0).file;
        let bytes = file.to_bytes();
        (file, bytes)
    };
    let mut sizes = Vec::new();
    let free = |alone| Some(FreeOpponentsSettings { turns: [1, 1], alone });
    for free in [None, free(true), free(false)] {
        let spec = small_spec(Some(weak.clone()), free);
        spec.training.check(true).unwrap();
        let start = || {
            let game = small();
            let layout = game.dense_layout().unwrap();
            Mccfr::every_hand(game, spec.training.mccfr_config(), layout)
        };
        // Nobody sits there yet, and it says so.
        let mut whole = start();
        assert!(whole.visitors_are_missing());
        whole.set_visitors(Some(Arc::new(seats(&weak).unwrap())));
        whole.run(1_500);
        let mut first = start();
        first.set_visitors(Some(Arc::new(seats(&weak).unwrap())));
        first.run(701);
        first.save(&path).unwrap();
        let game = small();
        let layout = game.dense_layout().unwrap();
        let mut rest = Mccfr::resume_every_hand(game, layout, &path).unwrap();
        assert_eq!(rest.config(), first.config());
        assert!(rest.visitors_are_missing());
        rest.set_visitors(Some(Arc::new(seats(&weak).unwrap())));
        rest.run(799);
        assert_eq!(held(&rest), held(&whole));
        let ((read, one), (_, two)) = (file(&rest, &spec), file(&whole, &spec));
        assert_eq!(one, two);
        let training = read.header.table.unwrap().training;
        assert_eq!((training.weak_seats, training.free_opponents), (Some(weak.clone()), free));
        sizes.push(read.header.info_sets);

        // Nothing of the free opponents reaches a file: with ours' numbers alone, moved into a
        // solver that has none, it is the same byte for byte, written from memory or in blocks.
        let game = small();
        let layout = game.dense_layout().unwrap();
        let mut alone = Mccfr::every_hand(game, small_spec(None, None).training.mccfr_config(), layout);
        let groups = alone.dense_layout().unwrap().groups();
        let mut numbers = std::collections::HashMap::new();
        rest.for_each_dense_set(0..groups, |key, r, x| {
            numbers.insert(key, (r.to_vec(), x.to_vec()));
        });
        alone.edit_dense_sets(0..groups, |key, r, x| {
            r.copy_from_slice(&numbers[&key].0);
            x.copy_from_slice(&numbers[&key].1);
        });
        let without = file(&alone, &spec).0;
        let strip = |mut f: StrategyFile| {
            f.header.iterations = 0;
            f.to_bytes()
        };
        assert_eq!(strip(without), strip(file(&rest, &spec).0));
        export_streamed(&rest, None, Some(spec.clone()), None, 0.0, &path, None).unwrap();
        assert_eq!(std::fs::read(&path).unwrap(), two);
    }
    std::fs::remove_file(&path).unwrap();
    assert!(sizes[1..].iter().all(|&n| n == sizes[0]));
}

/// The number a checkpoint knows weak seats by is another for every other setting.
#[test]
fn every_setting_has_its_own_mark() {
    let of = |kinds: &str, chance, seed| WeakSeatsSettings { kinds: kinds.into(), chance, seed }.mark();
    let all = [of("GTDR", 0.1, 1), of("GTD", 0.1, 1), of("GTDR", 0.05, 1), of("GTDR", 0.1, 2)];
    for (i, a) in all.iter().enumerate() {
        assert!(all[..i].iter().all(|b| a != b));
    }
    let weak = WeakSeatsSettings { kinds: "GTDR".into(), chance: 0.1, seed: 1 };
    let sitting = seats(&weak).unwrap();
    assert_eq!(Visitors::<TableGame<One>>::mark(&sitting), all[0]);
}
