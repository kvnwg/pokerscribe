//! How soon the notes know whether people sit at the table (`council::push`, the word `push=`): `CARE.md` beside this folder. `who_sits FILE&WORDS TABLE PLAYERS SEED FIRST SESSIONS`: one line for every
//! player after 10, 25, 50, 100, 200 and 300 hands: table, session, hands, player, how far he looks like people and how far he stays in (both from 0 to 1), how much better than our file each kind (GTDR) foretold it (the logarithm), and how often it stood before a bet and gave up, before the flop and after it. The council sits without a plan, so an evening takes seconds. No figure in chips.
use std::collections::BTreeMap;
use std::sync::Arc;

use arena::{play_sessions, Agent, Player, SessionConfig, View};
use council::agent::{Adviser, Trial};
use council::models::Kind;
use council::push::Push;
use exam::open_book::Open;
use nlhe::{Action, State};

struct Looks {
    council: Adviser,
    table: String,
    session: u64,
    hand: u64,
    /// By player: how often it stood before a bet or a raise and how often it gave up there, before the flop and after it.
    gave_up: BTreeMap<u32, [[u32; 2]; 2]>,
}

impl Player for Looks {
    fn begin_session(&mut self, s: u64) {
        self.council.begin_session(s);
        (self.session, self.hand) = (s, 0);
        self.gave_up.clear();
    }
    fn begin_hand(&mut self, v: &View<'_>) {
        self.council.begin_hand(v);
    }
    fn act(&mut self, v: &View<'_>) -> Action {
        self.council.act(v)
    }
    fn end_hand(&mut self, v: &View<'_>) {
        self.council.end_hand(v);
        self.hand += 1;
        let s = blueprint::seat::visible_state(v);
        let config = nlhe::Config::new(s.starting_stacks(), s.small_blind(), s.big_blind(), s.ante(), s.button()).expect("a hand that is played");
        let mut at = State::new(&config, *s.deal()).expect("the same cards");
        for m in s.history() {
            if let Some(id) = v.player_id(m.seat as usize).filter(|_| m.seat as usize != v.seat() && !at.legal_actions().check) {
                let [met, gave_up] = &mut self.gave_up.entry(id).or_default()[!at.board().is_empty() as usize];
                *met += 1;
                *gave_up += (m.action == Action::Fold) as u32;
            }
            at.apply(m.action).expect("a legal move");
        }
        if [10, 25, 50, 100, 200, 300].contains(&self.hand) {
            let mut ids: Vec<_> = self.council.notes().keys().copied().collect();
            ids.sort_unstable();
            for id in ids {
                let notes = &self.council.notes()[&id];
                let odds: Vec<String> = (0..4).map(|kind| format!("{:.2}", notes.odds(kind).ln())).collect();
                let [before, after] = self.gave_up.get(&id).copied().unwrap_or_default();
                let [people, stays] = ["1:people", "1:stays"].map(|x| Push::of_word(x).expect("a word").how_far(&Kind::of_letters("GTDR").expect("kinds"), [notes].into_iter()));
                println!("{},{},{},{id},{people:.4},{stays:.4},{},{},{},{},{}", self.table, self.session, self.hand, odds.join(","), before[0], before[1], after[0], after[1]);
            }
        }
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let [name, table, players, seed, first, sessions] = &a[..] else { panic!("six words") };
    let (players, number) = (players.parse().unwrap(), |x: &String| x.parse().unwrap());
    let (trial, rest) = Trial::split(name.split_once('?').expect("words").1).expect("words of a council");
    let council = search::agents::council_named(&format!("council:{}?{rest}", name.split_once('?').unwrap().0), 0).expect("a council").unwrap_or_else(|e| panic!("{e}"));
    let council = Arc::new(Arc::into_inner(council).expect("nobody else holds it").on_trial(trial));
    let table_ = table.clone();
    let us = Agent::new("looks", move || Box::new(Looks { council: Adviser::new(Arc::clone(&council)), table: table_.clone(), session: 0, hand: 0, gave_up: BTreeMap::new() }) as Box<dyn Player>);
    let who = |session: u64| -> Vec<Agent> {
        match table.as_str() {
            "folk" => folk::persons(players, session, 5).expect("an open seed").into_iter().map(|x| Agent::of("folk", x)).collect(),
            kind => Open::table(exam::Kind::named(kind).expect("a kind"), players, session).expect("a tuning seed").into_iter().map(|x| x.agent("weak")).collect(),
        }
    };
    let config = SessionConfig { hands: 300, threads: 1, first: number(first), ..SessionConfig::new(number(seed), number(sessions)) };
    play_sessions(&config, &[us], &who, &|_| {}).expect("a table");
}
