//! A file that is asked only up to a street ([`council::split`]), and our own file after it.

use std::sync::{Arc, Mutex};

use arena::{play_sessions, SessionConfig, SessionSeen};
use council::agent::{agent, Council, Named};
use council::flat;
use council::split::{told, Split};
use council::File;

#[path = "common/toy.rs"]
mod toy;
#[path = "common/loose.rs"]
mod loose;

impl File for toy::Toy {}
impl File for loose::Loose {}

/// A file that holds only its first pages: whoever asks about a later street has made a mistake.
struct FirstPages(usize);

impl lbr::Strategy for FirstPages {
    fn action_probs(&self, public: &lbr::PublicState<'_>, hole: [nlhe::Card; 2], out: &mut lbr::ActionProbs) {
        assert!(public.street().index() < self.0, "asked about a page that isn't here");
        loose::Loose.action_probs(public, hole, out)
    }
}

impl File for FirstPages {
    fn until(&self) -> usize {
        self.0
    }
}

fn alone(file: Arc<dyn File>) -> arena::Agent {
    agent("alone", Arc::new(Council::new(file, Named::parse("x?kinds=none&notes=off&gate=off").expect("options").options)))
}

/// What the measure says of a file cut after a street is what the cut file itself says of the hand, and whole it is the file's own answer.
#[test]
fn a_cut_file_is_measured_as_it_answers() {
    let ours: Arc<dyn File> = Arc::new(toy::Toy);
    let other: Arc<dyn File> = Arc::new(loose::Loose);
    let cut: Vec<Split> = (1..4).map(|until| Split::new(Arc::clone(&other), Arc::clone(&ours), until)).collect();
    let same = Split::new(Arc::clone(&ours), Arc::clone(&ours), 2);
    let pages: Vec<FirstPages> = (1..4).map(FirstPages).collect();
    // Players asked, hands in which a player acted on each street, and how often the four numbers differ.
    let seen_so_far: Mutex<(usize, [usize; 4], [usize; 3])> = Mutex::default();
    let seen = |x: SessionSeen<'_>| {
        let s = &x.hand.state;
        let up: Vec<bool> = (0..6).map(|p| !s.is_folded(p) && s.active_mask().count_ones() > 1).collect();
        let all = told(s, 0, &up, &toy::Toy, &[&loose::Loose, &same]);
        let whole = flat::told(s, 0, &up, &loose::Loose, &[]);
        let by_us = flat::told(s, 0, &up, &toy::Toy, &[]);
        let by_cut: Vec<_> = cut.iter().map(|file| flat::told(s, 0, &up, file, &[])).collect();
        // With only its first pages a file says the same up to its cut, and is never asked for more.
        let of_pages = told(s, 0, &up, &toy::Toy, &pages.iter().map(|x| x as &dyn File).collect::<Vec<_>>());
        for (few, all) in of_pages.iter().zip(&all).filter_map(|x| x.0.as_ref().zip(x.1.as_ref())) {
            for (k, few) in few.iter().enumerate() {
                (1..=k + 1).for_each(|cut| assert_eq!(few[cut], all[0][cut]));
                (k + 1..5).for_each(|cut| assert_eq!(few[cut % 4], all[0][k + 1]));
            }
        }
        let mut so_far = seen_so_far.lock().expect("no thread has died");
        for p in 0..6 {
            let Some(all) = &all[p] else {
                assert!(whole[p].is_none());
                continue;
            };
            let near = |a: f64, b: f64| assert!((a - b).abs() <= 1e-9 * b.abs().max(1e-12), "{a} {b}");
            near(all[0][0], whole[p].as_ref().expect("he acted")[0]);
            for k in 0..3 {
                near(all[0][k + 1], by_cut[k][p].as_ref().expect("he acted")[0]);
            }
            all[1].iter().for_each(|&x| near(x, by_us[p].as_ref().expect("he acted")[0]));
            so_far.0 += 1;
            let last = s.history().iter().filter(|m| m.seat as usize == p).map(|m| m.street.index()).max().expect("he acted");
            (0..=last).for_each(|street| so_far.1[street] += 1);
            (0..3).for_each(|k| so_far.2[k] += (all[0][k] != all[0][k + 1]) as usize);
            // Who never saw a street isn't judged by what the file says of it.
            (last + 1..4).for_each(|until| near(all[0][until], all[0][0]));
        }
    };
    let config = SessionConfig { hands: 40, threads: 4, ..SessionConfig::new(1_317_111, 4) };
    let table = vec![alone(other.clone()), alone(ours.clone()), alone(other.clone()), alone(ours.clone()), alone(other.clone())];
    play_sessions(&config, &[alone(ours.clone())], &|_| table.clone(), &seen).expect("a table");
    let (asked, streets, differ) = seen_so_far.into_inner().expect("no thread has died");
    println!("{asked} players asked, by last street {streets:?}, cuts that differ {differ:?}");
    assert!(asked > 300 && streets.iter().all(|&x| x > 10) && differ[0] > 10, "{asked} {streets:?} {differ:?}");
}

#[test]
#[should_panic(expected = "a file is cut")]
fn a_file_is_cut_between_streets() {
    Split::new(Arc::new(toy::Toy), Arc::new(toy::Toy), 0);
}
