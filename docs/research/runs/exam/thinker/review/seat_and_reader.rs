//! The bot in its chair, with notes it took itself, against how somebody reads it who has those notes in his hands (`open:`): the same at every
//! decision? `seat_and_reader BOTH_NAME SEED SESSIONS HANDS OLD`. OLD=1: the old reader too, which is slow because it always works out every hand.
//!
//! Three bots and three clumsy players sit at one table for a session. The clumsy ones call too much and bet sizes that nobody's file knows. Before
//! each hand every bot's notes are written out as a line and read back, as `warm` and `open:` do. Then, at each of its decisions, the bot's chances
//! in its chair are held against the reader's: asked about the hand it holds alone, and asked about all its hands at once. 
use std::sync::Arc;

use arena::View;
use council::strategy::{Frozen, Readable};
use lbr::{ActionProbs, PublicState, Strategy};
use nlhe::{Action, Card, Chips, Config, EvalRanker, State, Street};
use search::both::{in_rows, same, From, Read, Seated};

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let both = search::agents::both_named(&a[1], 0).expect("both:").expect("opens");
    let (seed, sessions, long): (u64, u64, u32) = (a[2].parse().unwrap(), a[3].parse().unwrap(), a[4].parse().unwrap());
    let old_too = a.get(5).is_some_and(|x| x == "1");
    let ids: Vec<u32> = (0..6).collect();
    let (mut spots, mut odd_spots, mut council_spoke, mut other_than_file) = (0u64, 0u64, 0u64, 0u64);
    // One hand alone and all at once, by the new reader and by the old one; after a bet of a size of the clumsy ones, and all.
    let mut wrong = [[0u64; 2]; 4];
    for session in 0..sessions {
        let mut bots: Vec<Option<Seated>> = (0..6).map(|s| (s % 2 == 1).then(|| Seated::new(Arc::clone(&both)))).collect();
        bots.iter_mut().flatten().for_each(|b| b.begin_session(session));
        for hand in 0..long {
            let number = seed * 1_000_000 + session * 1_000 + hand as u64;
            let config = Config::new(&[10_000; 6], 50, 100, 0, hand as usize % 6).unwrap();
            let mut s = State::from_seed(&config, number);
            let mut readers: Vec<Option<[Read; 4]>> = vec![];
            for (seat, bot) in bots.iter_mut().enumerate() {
                let Some(bot) = bot else { readers.push(None); continue };
                bot.begin_hand(&View::new(&s, seat, arena::mix(number, seat as u64)).with_ids(&ids));
                // Chairs counted from the attacker's, who sits in the first one: a player's number is his chair.
                let text: String = bot.adviser().notes().iter().map(|(about, n)| Frozen::line(session, hand, seat as u32, *about, n)).collect();
                let notes = || (!text.is_empty()).then(|| Frozen::of_lines(&text, session, hand, seat, both.council()).expect("its own notes"));
                let old = || Read::by(Arc::clone(&both), Arc::new(Readable::new(Arc::clone(both.council()), notes())));
                readers.push(Some([Read::knowing(Arc::clone(&both), notes()), Read::knowing(Arc::clone(&both), notes()), old(), old()]));
            }
            let mut odd = false;
            for turn in 0.. {
                let Some(seat) = s.current_player() else { break };
                let u = |k: u64| (arena::mix(number ^ 0xA5, turn * 8 + k) >> 11) as f64 / (1u64 << 53) as f64;
                let legal = s.legal_actions();
                let passive = if legal.check { Action::Check } else { Action::Call };
                let m = match &mut bots[seat] {
                    None => match legal.raise {
                        Some(r) if u(0) < 0.12 => {
                            odd = true;
                            Action::RaiseTo(((s.max_bet() as f64 + (0.15 + 1.3 * u(1)) * s.pot() as f64) as Chips).clamp(r.min_to, r.max_to))
                        }
                        _ if legal.check || u(0) < 0.72 => passive,
                        _ => Action::Fold,
                    },
                    Some(bot) => {
                        let hole = s.hole_cards(seat);
                        let (said, from) = bot.chances(&View::new(&s, seat, arena::mix(number, seat as u64)).with_ids(&ids));
                        let public = PublicState::new(&s);
                        let mut hands: Vec<[Card; 2]> = council::cards::Starts::get().hands.iter().copied().filter(|h| h.iter().all(|c| !s.board().contains(c))).step_by(70).collect();
                        hands.push(hole);
                        let [one, all, old_one, old_all] = readers[seat].as_ref().expect("a bot's");
                        for (k, (reader, together)) in [(one, false), (all, true), (old_one, false), (old_all, true)].into_iter().enumerate().take(if old_too { 4 } else { 2 }) {
                            let mut probs = ActionProbs::new();
                            let row = if together {
                                in_rows(reader, &public, &hands).pop().expect("its own")
                            } else {
                                reader.action_probs(&public, hole, &mut probs);
                                probs.as_slice().to_vec()
                            };
                            let differs = !same(&row, &said) as u64;
                            wrong[k][0] += differs;
                            wrong[k][1] += differs * odd as u64;
                        }
                        spots += 1;
                        odd_spots += odd as u64;
                        council_spoke += (from == From::Council) as u64;
                        other_than_file += !same(&said, &both.file(&public, hole)) as u64;
                        let _ = s.street() == Street::Preflop;
                        // More calls than it would make, so that it comes along to where the council speaks; all the readers see is what was done.
                        let mut x = u(2) * said.iter().map(|x| x.1).sum::<f64>();
                        let mine = said.iter().find(|y| { x -= y.1; x <= 0.0 }).unwrap_or(&said[0]).0;
                        if mine == Action::Fold && u(3) < 0.2 { passive } else { mine }
                    }
                };
                s.apply(m).expect("legal");
            }
            let net = s.payouts(&EvalRanker).expect("over");
            for (seat, bot) in bots.iter_mut().enumerate() {
                if let Some(bot) = bot {
                    bot.end_hand(&View::finished(&s, seat, arena::mix(number, seat as u64), net[seat]).with_ids(&ids));
                }
            }
        }
        println!("{} sessions of {long} hands: {spots} decisions ({odd_spots} after an odd size), the council spoke at {council_spoke}, not as the file {other_than_file}", session + 1);
        for (name, w) in ["new reader, one hand", "new reader, all hands", "old reader, one hand", "old reader, all hands"].iter().zip(&wrong).take(if old_too { 4 } else { 2 }) {
            println!("  {name}: other than the bot in its chair {} times, {} of them after an odd size", w[0], w[1]);
        }
    }
}
