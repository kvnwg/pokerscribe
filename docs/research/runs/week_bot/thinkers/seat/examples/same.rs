//! same GROUPS FILE HANDS: random hands with any bet sizes. The seat and the bot's own server code must give the same moves with the same chances at every
//! decision. Prints how many were asked, how many differ, and the clocks.
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{card_string, Action, Config, State, Street};
use serde_json::json;
use weekseat::{cards::Rng, server::answer, Week};

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let week = Week::load(&a[0], &a[1]);
    let mut r = Rng::new(77);
    let (mut asked, mut other, mut worst, mut river) = (0, 0, 0f64, 0);
    let mut clock = [0f64; 2];
    for n in 0..a[2].parse::<u64>().unwrap() {
        let button = n as usize % 6;
        let mut s = State::from_seed(&Config::new(&[10_000; 6], 50, 100, 0, button).unwrap(), 1_318_901_000 + n);
        let mut history = vec![json!({"seat": s.small_blind_seat(), "type": "post_sb"}), json!({"seat": s.big_blind_seat(), "type": "post_bb"})];
        while let Some(seat) = s.current_player() {
            let hole = s.hole_cards(seat);
            let q = json!({"small_blind": 50, "big_blind": 100, "button_seat": button, "hero_seat": seat, "hole_cards": hole.map(card_string),
                "board": s.board().iter().map(|&c| card_string(c)).collect::<Vec<_>>(), "players": (0..6).map(|s| json!({"seat": s, "stack_start": 10_000})).collect::<Vec<_>>(),
                "history": history, "options": {"seed": 1}});
            let t = std::time::Instant::now();
            let v = answer(&week.brain, q.to_string().as_bytes()).unwrap();
            clock[0] += t.elapsed().as_secs_f64();
            let mut p = ActionProbs::new();
            let t = std::time::Instant::now();
            week.action_probs(&PublicState::new(&s), hole, &mut p);
            clock[1] += t.elapsed().as_secs_f64();
            asked += 1;
            river += (v["source"] == "river") as u32;
            let theirs: Vec<(Action, f64)> = v["probs"].as_array().unwrap().iter().map(|m| (match m["type"].as_str().unwrap() {
                "fold" => Action::Fold, "check" => Action::Check, "call" => Action::Call, _ => Action::RaiseTo(m["to"].as_i64().unwrap() as _) }, m["p"].as_f64().unwrap())).filter(|x| x.1 > 0.0).collect();
            let apart = theirs.iter().map(|x| (x.1 - p.prob(x.0)).abs()).fold((theirs.len() != p.len()) as u8 as f64, f64::max);
            worst = worst.max(apart);
            other += (apart > 1e-6) as u32;
            assert!(p.as_slice().iter().all(|x| s.legal_actions().allows(x.0)), "{:?}", p);
            // Half the moves are the bot's own, the others anything.
            let legal = s.legal_actions();
            let mut m = p.sample(r.f() as f64).unwrap();
            match r.below(12) {
                0..=6 => {}
                7 | 8 => { let x = Action::RaiseTo((s.max_bet() + (s.pot() as f32 * (0.2 + 1.6 * r.f())) as nlhe::Chips) as _); if legal.allows(x) { m = x } }
                _ => m = if legal.allows(Action::Check) { Action::Check } else { Action::Call },
            }
            let street = match s.street() { Street::Preflop => "preflop", Street::Flop => "flop", Street::Turn => "turn", _ => "river" };
            history.push(match m {
                Action::Fold => json!({"seat": seat, "street": street, "type": "fold"}),
                Action::Check => json!({"seat": seat, "street": street, "type": "check"}),
                Action::Call => json!({"seat": seat, "street": street, "type": "call"}),
                Action::RaiseTo(x) => json!({"seat": seat, "street": street, "type": "raise", "to": x}),
            });
            s.apply(m).unwrap();
        }
    }
    println!("asked {asked}, solved rivers among them {river}, answered otherwise {other}, furthest apart {worst:.2e}; seconds: the bot {:.2}, the seat {:.2}; solved {}, found {}", clock[0], clock[1], week.solved.into_inner(), week.found.into_inner());
}
