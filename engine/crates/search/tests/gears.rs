//! Two gears for the thinking (`search::gears`), on a small strategy: which one plays, and that it is the whole bot of that gear.

use std::sync::Arc;

use abstract_game::TableMenus;
use arena::View;
use council::agent::{Council, Named};
use council::dice::Dice;
use council::File;
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Config, EvalRanker, State, Street};
use search::both::{split, Both, Searcher, Seated};
use search::council_river::Telling;
use search::depth::Depths;
use search::gears::{Gear, Gears, Sign};
use search::over::{Named as OverNamed, Over};

#[path = "../../council/tests/common/toy.rs"]
mod toy;

impl File for toy::Toy {}

const IDS: [u32; 6] = [0, 1, 2, 3, 4, 5];
/// Who stays in with most of what the small strategy folds.
const LOOSE: usize = 1;
const USUAL: &str = "over:streets=turn+river&iters=3/5&blind=0.2&known=0.01@toy";
/// The same with more bets than the file knows, for our own chair.
const SIZED: &str = "over:streets=turn+river&iters=3/5&blind=0.2&known=0.01&more-turn=b0.25&more-river=b0.25@toy";
/// The usual gear, the words of the high one, and the whole name that has them: on every street, and on the river alone, where the two gears share what they solve before it. With more bets
/// (`docs/research/runs/pieces/README.md`, the rule) the high gear has them too, but for a river that holds on to the file.
const GEARS: [(&str, &str, &str); 6] = [
    (USUAL, "blind=0.05&anchor=4&floor=0.0001", "over:streets=turn+river&iters=3/5&blind=0.05&known=0.01&anchor=4&floor=0.0001@toy"),
    (USUAL, "blind-river=0.05&anchor=4&floor=0.0001", "over:streets=turn+river&iters=3/5&blind=0.2&blind-river=0.05&known=0.01&anchor=4&floor=0.0001@toy"),
    (USUAL, "blind-river=0.05&step=4", "over:streets=turn+river&iters=3/5&blind=0.2&blind-river=0.05&known=0.01&step=4@toy"),
    (SIZED, "blind-river=0.05", "over:streets=turn+river&iters=3/5&blind=0.2&blind-river=0.05&known=0.01&more-turn=b0.25&more-river=b0.25@toy"),
    (SIZED, "blind-river=0.05&step=4", "over:streets=turn+river&iters=3/5&blind=0.2&blind-river=0.05&known=0.01&step=4&more-turn=b0.25@toy"),
    (SIZED, "blind=0.05&anchor=4&floor=0.0001", "over:streets=turn+river&iters=3/5&blind=0.05&known=0.01&anchor=4&floor=0.0001&more-turn=b0.25@toy"),
];

fn council(words: &str) -> Arc<Council> {
    let file: Arc<dyn File> = Arc::new(toy::Toy);
    Arc::new(Named::parse(&format!("file?salt=1&home=seat&{words}")).expect("words").open_on(file).expect("a council"))
}

/// A searcher by its whole name, made from nothing.
fn over(name: &str) -> Over<dyn Strategy + Send + Sync> {
    let named = OverNamed::parse(name.strip_prefix("over:").expect("over:")).expect("a name");
    let menus = Arc::new(TableMenus::by_name("six-lean").expect("a menu"));
    let over = Over::new(Arc::new(toy::Toy) as Arc<dyn Strategy + Send + Sync>, menus, named.settings, Default::default(), named.turn).expect("settings");
    over.guessing(named.guess).expect("a guess").staying(named.near).staying_on_the_river(named.near_river).offering(named.more)
}

/// A list of one book.
fn alone(over: Searcher) -> Arc<Depths<Searcher>> {
    Arc::new(Depths::new(vec![(1, Arc::new(over))]))
}

/// Who thinks how in the test: `gear` for two gears, of the usual searcher's name and the words of the high one, and the usual searcher alone without it.
fn bot(council: &Arc<Council>, usual: &Arc<Searcher>, gear: Option<(Sign, &str, &str)>, told: bool) -> Seated {
    let both = match told {
        true => Both::telling(Arc::clone(council), Arc::clone(usual), Telling::parse("posterior@river").expect("how")),
        false => Both::new(Arc::clone(council), Arc::clone(usual) as _),
    };
    let gears = gear.map(|(sign, name, words)| Gears { high: alone(usual.in_another_gear(name, words).expect("words")), sign });
    let mut bot = Seated::new(Arc::new(both.expect("a fixed council").with_gears(gears).expect("it counts hands")));
    bot.begin_session(0);
    bot
}

#[test]
fn each_gear_is_the_whole_bot_of_that_gear() {
    let council = council("pays=0.06&credit=60&copies=2&counts=now&asked=2&kinds=GT");
    for (told, (name, words, high_name)) in [(false, 0), (false, 1), (true, 1), (false, 2), (true, 2), (false, 3), (true, 4), (false, 5)].map(|(told, i)| (told, GEARS[i])) {
        let usual = Arc::new(over(name));
        let sign = Sign { most: 0.5, hands: 40 };
        let mut low = bot(&council, &usual, None, told);
        let mut high = bot(&council, &Arc::new(over(high_name)), None, told);
        // By the notes; never, for want of hands; never, because nobody is so much like us; and always, once there is a hand on the notes.
        let signs = [sign, Sign { most: 1e9, hands: 100_000 }, Sign { most: -1e9, hands: 1 }, Sign { most: 1e9, hands: 1 }];
        let mut geared = signs.map(|sign| bot(&council, &usual, Some((sign, name, words)), told));
        let (mut ups, mut downs, mut apart) = (0, 0, 0);
        // Bets of the size that the file doesn't know, on the turn and on the river, in the usual gear and in the high one.
        let mut new = [[0; 2]; 2];
        for n in 0..240u64 {
            let table = Config::new(&[10_000; 6], 50, 100, 0, n as usize % 6).expect("a table");
            let mut s = State::from_seed(&table, 91_000 + n);
            let mut dice = Dice::new(n);
            let begin = View::new(&s, 0, n).with_ids(&IDS);
            geared.iter_mut().chain([&mut low, &mut high]).for_each(|x| x.begin_hand(&begin));
            let open = geared[0].laid_open(&begin);
            while let Some(p) = s.current_player() {
                if p == 0 {
                    let view = View::new(&s, 0, n).with_ids(&IDS);
                    let others: Vec<usize> = (1..6).filter(|&q| !s.is_folded(q)).collect();
                    let two = others.len() == 1;
                    let notes = geared[0].adviser().notes().get(&(others[0] as u32));
                    let up = two && notes.is_some_and(|x| x.hands() >= sign.hands && x.leaning() <= sign.most);
                    if n >= 60 {
                        let (l, h) = (low.chances(&view).0, high.chances(&view).0);
                        let [by_notes, few, none, all] = geared.each_mut().map(|x| x.chances(&view).0);
                        assert_eq!(few, l, "too few hands on the notes");
                        assert_eq!(none, l, "nobody is so much like us");
                        assert_eq!(all, if two { h.clone() } else { l.clone() }, "always, where two are in");
                        assert_eq!(by_notes, if up { h.clone() } else { l.clone() });
                        let mut read = ActionProbs::new();
                        open.action_probs(&PublicState::new(&s), s.hole_cards(0), &mut read);
                        assert!(search::both::same(&by_notes, read.as_slice()), "read as it plays");
                        if two && matches!(s.street(), Street::Turn | Street::River) {
                            (ups, downs) = (ups + usize::from(up), downs + usize::from(!up));
                            apart += usize::from(!search::both::same(&l, &h));
                            let quarter = |a: Action| matches!(a, Action::RaiseTo(x) if s.max_bet() == 0 && (x as f64 / s.pot() as f64 - 0.25).abs() < 0.02);
                            let strange = |p: &[(Action, f64)]| p.iter().any(|x| x.1 > 0.0 && quarter(x.0));
                            let river = usize::from(s.street() == Street::River);
                            new[0][river] += usize::from(strange(&l));
                            new[1][river] += usize::from(strange(&h));
                        }
                    } else {
                        geared.iter_mut().chain([&mut low, &mut high]).for_each(|x| { x.without_thinking(&view); });
                    }
                }
                let mut probs = ActionProbs::new();
                toy::Toy.chances(&PublicState::new(&s), s.hole_cards(p), &mut probs);
                let action = probs.sample(dice.unit()).expect("a move");
                let stays = p == LOOSE && action == Action::Fold && dice.unit() < 0.7;
                s.apply(if stays { Action::Call } else { action }).expect("a legal move");
            }
            let net = s.payouts(&EvalRanker).expect("it is over")[0];
            let end = View::finished(&s, 0, n, net).with_ids(&IDS);
            geared.iter_mut().chain([&mut low, &mut high]).for_each(|x| x.end_hand(&end));
        }
        println!("{words}, told {told}: high {ups}, usual {downs}, the two apart {apart}, new bets {new:?}");
        let sized = name == SIZED;
        assert_eq!(new.map(|x| x.map(|n| n > 0)), [[sized; 2], [sized, sized && high_name.contains("more-river=")]], "who bets what the file doesn't know");
        assert!(ups > 3 && downs > 3 && apart > 3, "{ups} {downs} {apart}");
    }
}

#[test]
fn the_word_and_what_it_refuses() {
    let names = "council:a.bps?map=1&salt=1&home=seat&pays=0.06&counts=now|over:streets=river&blind=0.2@blueprint:a.bps?map=1";
    let word = |x: &str| split(Box::leak(format!("{x}{names}").into_boxed_str())).map(|x| x.0);
    let gear = Some(Gear { sign: Sign { most: 1.0, hands: 100 }, words: "blind=0.05&known=0.02" });
    assert_eq!(word("gear=unsure/1/100/blind=0.05&known=0.02:").unwrap().gear, gear);
    let two = word("gear=unsure/1/100/blind=0.05&known=0.02:hands=posterior@river:").unwrap();
    assert_eq!((two.gear, two.hands), (gear, Some(Telling::parse("posterior@river").unwrap())));
    assert_eq!(word("").unwrap().gear, None);
    for bad in ["gear=:", "gear=unsure/1/100:", "gear=unsure/1/100/:", "gear=unsure/x/100/blind=0.05:", "gear=unsure/inf/100/blind=0.05:", "gear=unsure/1/0/blind=0.05:", "gear=sure/1/100/blind=0.05:",
                "gear=unsure/1/100/blind=0.05:rest=open:", "hands=posterior:gear=unsure/1/100/blind=0.05:", "gear=unsure/1/100/blind=0.05:gear=unsure/1/100/blind=0.05:"] {
        assert!(word(bad).is_err(), "{bad}");
    }
    let usual = Arc::new(over(USUAL));
    for bad in ["streets=river", "iters=1/1", "blind", "blind=2", "many=10/10", "anchor=4&step=1", "floor=0.01", ""] {
        assert!(usual.in_another_gear(USUAL, bad).is_err(), "{bad}");
    }
    let plain = Both::new(council("pays=0.06"), Arc::new(over(USUAL)) as _).unwrap();
    let gears = || Some(Gears { high: alone(over(USUAL)), sign: Sign { most: 1.0, hands: 1 } });
    assert!(plain.with_gears(gears()).is_err(), "its notes count no hands");
}
