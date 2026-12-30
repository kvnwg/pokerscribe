mod bot;
mod cards;
mod game;
mod groups;
mod river;
mod server;
mod table;
mod train;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let a: Vec<&str> = a.iter().map(|x| x.as_str()).collect();
    match a[..] {
        ["groups", out] => groups::build(out),
        ["train", groups, out, minutes, seed] => train::train(groups, out, minutes.parse().unwrap(), seed.parse().unwrap()),
        ["export", groups, from, to, seen, few] => train::export(groups, from, to, seen.parse().unwrap(), few.parse().unwrap()),
        ["show", groups, file] => bot::Brain::load(groups, file).show_first_moves(),
        ["serve", groups, file, port] => server::serve(bot::Brain::load(groups, file), port.parse().unwrap()),
        // match GROUPS FILE[,FILE] A B DEALS SEED WORST
        ["match", groups, files, a, b, deals, seed, worst] => {
            let brains: Vec<bot::Brain> = files.split(',').map(|f| bot::Brain::load(groups, f)).collect();
            for b in b.split(',') {
                table::play(&brains, table::who(a), table::who(b), deals.parse().unwrap(), seed.parse().unwrap(), worst.parse().unwrap());
            }
        }
        ["check", groups, file, hands] => server::check(&bot::Brain::load(groups, file), hands.parse().unwrap()),
        _ => panic!("groups OUT | train GROUPS OUT MINUTES SEED"),
    }
}

#[cfg(test)]
mod tests {
    use crate::cards::*;
    use crate::game::*;
    #[test]
    fn five_card_counts_and_board_classes() {
        let e = Eval::new();
        let mut n = [0; 9];
        for a in 0..52u64 { for b in 0..a { for c in 0..b { for d in 0..c { for f in 0..d {
            n[(e.rank(1 << a | 1 << b | 1 << c | 1 << d | 1 << f) >> 26) as usize] += 1;
        }}}}}
        assert_eq!(n, [1302540, 1098240, 123552, 54912, 10200, 5108, 3744, 624, 40]);
        // seven cards are the best of their 21 fives
        let mut r = Rng::new(1);
        for _ in 0..20000 {
            let mut m = 0u64;
            while m.count_ones() < 7 { m |= 1 << r.below(52); }
            let c: Vec<u64> = (0..52).filter(|x| m >> x & 1 == 1).collect();
            let mut best = 0;
            for i in 0..7 { for j in 0..i { best = best.max(e.rank(m & !(1 << c[i]) & !(1 << c[j]))); } }
            assert_eq!(best, e.rank(m));
        }
        let b = Boards::new(&Combos::new());
        assert_eq!([b.list[0].len(), b.list[1].len(), b.list[2].len()], [1755, 16432, 134459]);
    }
    #[test]
    fn random_hands_keep_all_chips() {
        let mut r = Rng::new(2);
        for _ in 0..200000 {
            let start = [STACK; N];
            let mut h = Hand::new(start);
            let mut n = 0;
            while !h.over {
                let m = h.menu(0.8 + r.f() * 0.45);
                h.situation();
                let k = r.below(6);
                if let Some(a) = m[k] {
                    if let Act::To(x) = a { let (lo, hi) = h.raise_range().unwrap(); assert!(lo <= x && x <= hi); }
                    h.apply(a);
                }
                n += 1; assert!(n < 2000);
            }
            let s: [u32; N] = std::array::from_fn(|_| r.below(5) as u32);
            let sum: f32 = (0..N).map(|i| h.result(i, &s, &start)).sum();
            assert!(sum.abs() < 0.1, "{sum} {h:?}");
        }
    }

    /// Our table and the project's exact rules agree on every legal move, turn and payout.
    #[test]
    fn same_rules_as_the_exact_engine() {
        use nlhe::{Action, Config, EvalRanker, State};
        let eval = Eval::new();
        let mut r = Rng::new(3);
        let config = Config::new(&[10_000; 6], 50, 100, 0, 0).unwrap();
        for n in 0..100_000 {
            let mut s = State::from_seed(&config, n);
            let mut h = Hand::new([STACK; N]);
            while !h.over {
                let l = s.legal_actions();
                assert_eq!(s.current_player(), Some(h.actor as usize));
                assert_eq!((l.fold, l.check), (h.to_call() > 0, h.to_call() == 0));
                assert_eq!(l.call.unwrap_or(0) as i32, h.to_call());
                assert_eq!(l.raise.map(|r| (r.min_to as i32, r.max_to as i32)), h.raise_range());
                assert_eq!(s.pot() as i32, h.pot());
                let (a, b) = match (r.below(6), h.raise_range()) {
                    (0, _) if l.fold => (Act::Fold, Action::Fold),
                    (1 | 2, Some((lo, hi))) => {
                        let to = match r.below(6) { 0 => hi, 1 => lo, _ => lo + r.below(((hi - lo) / 6 + 1) as usize) as i32 };
                        (Act::To(to), Action::RaiseTo(to as u32))
                    }
                    _ => (Act::Call, if l.check { Action::Check } else { Action::Call }),
                };
                h.apply(a);
                s.apply(b).unwrap();
            }
            assert!(s.is_terminal());
            let d = s.deal();
            let board = d.board.iter().fold(0u64, |m, &c| m | 1 << c);
            let rank: [u32; N] = std::array::from_fn(|i| eval.rank(board | 1 << d.hole[i][0] | 1 << d.hole[i][1]));
            let won = s.payouts(&EvalRanker).unwrap();
            for i in 0..N {
                // the odd chips of a split pot all go to one seat there
                assert!((h.result(i, &rank, &[STACK; N]) - won[i] as f32).abs() < 5.0, "{h:?} {won:?}");
            }
        }
    }
}
