//! Phase 8b, S5: Mark 4's agent by name, `search6:FILE[?OPTIONS]` (`search::seat6`). The
//! options in any order, each changing what it says and nothing else (the multiway search's,
//! S4b, only with it on; the leaf tables' choice and values off unless named), the refusals,
//! the name for reports, and the hooks' answers for other names. Ignored (built tables, as
//! `tests/cloud_job.rs`): on a small table file with its leaf tables built by `search leaf`,
//! `search table-match` seats it beside the file (every action legal, the same match on 1 and
//! 3 threads, its counts in the line; again with the opponent alone choosing on the tables
//! held in f16), `search lbr6` plays LBR6 against it (its counts added
//! to the report) and `search table-latency` records a set with it (and one by calling bots,
//! never empty) and times it. `search lbr6` also plays the table preflop search by name,
//! `pfsearch:FILE` (refused without its preflop leaf tables; the same deals on 1 and 3
//! threads; its counts added to the report). And with `preflop=two` (S1b's S_pf): refused
//! without its preflop leaf tables; seated in `search table-match` beside the file it plays
//! legally and repeats on any number of threads, and never searches before the flop there
//! (the file's actions are all on the menu); `search lbr6` with LBR6-wide-T's bets off the
//! menu makes it search, the same deals on 1 and 3 threads, its preflop counts and its preflop
//! solves' times in the report. L3's X (`adapt=on`): in `search table-match` and `search lbr6`
//! (frozen and empty, S's rows; learning, one stream), and in `search table-latency` (FC-S:
//! frozen and empty, S's action on every decision; with a learnt book read by `--x-ids`, the
//! set played through). The audit's thinking step (`think:FILE`, `search::think`): seated beside its
//! file, every action legal and the same on 1 and 3 threads. And `lbr6` reads a file by the
//! arena's own name, with its card tables in it, as it does with `--tables`.
//!
//! ```text
//! BLUEPRINT_TABLES=~/abstraction/k10 cargo test --release -p search --test seat6 -- --ignored
//! ```

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::Arc;

use blueprint::latency::Latency;
use blueprint::table_match::TableMatch;
use blueprint::{Buckets, Load, ReadRules, TableRun, TableSpec, Training};
use search::leaf::LeafValues;
use search::seat6::{latency_seat, lbr6_opponent, table_seat, Named, PREFIX};
use search::six::{Flops, MultiPlay, MultiSix, Multiway, SixSettings};
use search::solve::LeafChoice;
use search::table_preflop::TablePreflopSettings;

fn parse(rest: &str) -> Named {
    Named::parse(rest).unwrap_or_else(|e| panic!("{rest}: {e}"))
}

fn refused(rest: &str) -> String {
    match Named::parse(rest) {
        Ok(n) => panic!("{rest} is read as {n:?}"),
        Err(e) => e,
    }
}

#[test]
fn a_bare_file_is_the_gate_agent() {
    let n = parse("/models/mark3.bps");
    let gate = SixSettings::gate();
    assert_eq!(n.strategy, PathBuf::from("/models/mark3.bps"));
    assert_eq!((&n.tables, &n.leaf, n.load), (&None, &None, None));
    assert_eq!(n.read, ReadRules::default());
    assert_eq!(n.settings.multiway, gate.multiway);
    assert_eq!(n.settings.limit, gate.limit);
    let (a, b) = (&n.settings.two, &gate.two);
    assert_eq!(
        (a.flop_iterations, a.turn_iterations, a.river_iterations),
        (400, 300, 1000)
    );
    assert_eq!(
        (a.flop_target, a.turn_target, a.river_target, a.prune),
        (b.flop_target, b.turn_target, b.river_target, b.prune)
    );
    assert_eq!(a.leaf_choice, b.leaf_choice);
    assert_eq!(n.label(), "search6:mark3.bps");
}

#[test]
fn every_option_sets_what_it_names_in_any_order() {
    let n = parse(
        "/m/r0.bps?min=16&iters=40/30/100&leaf=/l/r0.leaf&read=never-all-in&map=1\
         &work=2_000_000/none/9&tables=/t/k10",
    );
    assert_eq!(n.strategy, PathBuf::from("/m/r0.bps"));
    assert_eq!(n.tables, Some(PathBuf::from("/t/k10")));
    assert_eq!(n.leaf, Some(PathBuf::from("/l/r0.leaf")));
    assert_eq!(n.load, Some(Load::Map));
    assert!(n.read.never_all_in && !n.read.last_node);
    let two = &n.settings.two;
    assert_eq!(
        (
            two.flop_iterations,
            two.turn_iterations,
            two.river_iterations
        ),
        (40, 30, 100)
    );
    assert_eq!(n.settings.limit.work, [Some(2_000_000), None, Some(9)]);
    assert_eq!(n.settings.limit.min_iterations, 16);
    assert!(n.settings.limit.clock.is_none(), "a match must repeat");
    // The targets and the rest of the gate's settings stay.
    let gate = SixSettings::gate();
    assert_eq!(two.flop_target, gate.two.flop_target);
    assert_eq!(two.leaf_choice, gate.two.leaf_choice);
    // The name for reports: no directories, the options that change the play in a fixed
    // order, read back as the same settings.
    let label = n.label();
    assert_eq!(
        label,
        "search6:r0.bps?read=never-all-in&iters=40/30/100&work=2000000/none/9&min=16"
    );
    let again = parse(label.strip_prefix(PREFIX).unwrap());
    assert_eq!(again.read, n.read);
    assert_eq!(again.settings.limit, n.settings.limit);
    assert_eq!(
        again.settings.two.flop_iterations,
        n.settings.two.flop_iterations
    );
    // R0 alone (Kevin, 3 Dec).
    assert_eq!(
        parse("r0.bps?read=never-all-in").label(),
        "search6:r0.bps?read=never-all-in"
    );
    assert_eq!(parse("f.bps?map=off").load, Some(Load::Read));
}

#[test]
fn the_leaf_options_are_off_unless_named_and_change_only_what_they_name() {
    let choice_and_values = |n: &Named| (n.settings.two.leaf_choice, n.settings.two.leaf_values);
    // Off by default: the gate's, both players choosing, the values as the file holds them.
    let gate = SixSettings::gate();
    assert_eq!(
        (gate.two.leaf_choice, gate.two.leaf_values),
        (LeafChoice::Both, LeafValues::F32)
    );
    assert_eq!(
        choice_and_values(&parse("f.bps")),
        (LeafChoice::Both, LeafValues::F32)
    );
    // Named at the defaults, they change nothing and the name for reports leaves them out.
    let same = parse("f.bps?leaf-values=f32&leaf-choice=both");
    assert_eq!(
        choice_and_values(&same),
        (LeafChoice::Both, LeafValues::F32)
    );
    assert_eq!(same.label(), "search6:f.bps");
    // f16 values (option C) and the opponent alone choosing (option B), each alone.
    let c = parse("r0.bps?leaf-values=f16&read=never-all-in");
    assert_eq!(choice_and_values(&c), (LeafChoice::Both, LeafValues::F16));
    assert_eq!(
        c.label(),
        "search6:r0.bps?read=never-all-in&leaf-values=f16"
    );
    let b = parse("r0.bps?read=never-all-in&leaf-choice=opponent");
    assert_eq!(
        choice_and_values(&b),
        (LeafChoice::Opponent, LeafValues::F32)
    );
    assert_eq!(
        b.label(),
        "search6:r0.bps?read=never-all-in&leaf-choice=opponent"
    );
    // Both, among the other options: the rest of the settings stay as named, and the name for
    // reports puts them after `min` and reads back as the same settings.
    let n = parse(
        "/m/r0.bps?leaf-values=f16&multi=average&min=16&leaf-choice=opponent\
         &iters=40/30/100&leaf=/l/r0.leaf",
    );
    assert_eq!(
        choice_and_values(&n),
        (LeafChoice::Opponent, LeafValues::F16)
    );
    assert_eq!(n.leaf, Some(PathBuf::from("/l/r0.leaf")));
    assert_eq!(n.settings.limit.min_iterations, 16);
    assert_eq!(n.settings.multiway, Multiway::Search(MultiSix::plan()));
    let two = &n.settings.two;
    assert_eq!(
        (
            two.flop_iterations,
            two.turn_iterations,
            two.river_iterations
        ),
        (40, 30, 100)
    );
    assert_eq!(
        (
            two.flop_target,
            two.turn_target,
            two.river_target,
            two.prune
        ),
        (
            gate.two.flop_target,
            gate.two.turn_target,
            gate.two.river_target,
            gate.two.prune
        )
    );
    let label = n.label();
    assert_eq!(
        label,
        "search6:r0.bps?iters=40/30/100&min=16&leaf-choice=opponent&leaf-values=f16\
         &multi=average"
    );
    let again = parse(label.strip_prefix(PREFIX).unwrap());
    assert_eq!(choice_and_values(&again), choice_and_values(&n));
    assert_eq!(again.settings.limit, n.settings.limit);
    assert_eq!(again.settings.multiway, n.settings.multiway);

    // Refused: an unknown choice or precision, an option given twice.
    assert!(refused("f.bps?leaf-choice=me").contains("both or opponent"));
    assert!(refused("f.bps?leaf-choice=").contains("both or opponent"));
    assert!(refused("f.bps?leaf-values=f8").contains("f32 or f16"));
    assert!(refused("f.bps?leaf-values=f16&leaf-values=f32").contains("twice"));
    assert!(refused("f.bps?leaf-choice=both&leaf-choice=opponent").contains("twice"));
    assert!(refused("f.bps?leafvalues=f16").contains("leaf-choice, leaf-values"));
}

#[test]
fn the_leaf_tables_are_the_file_s_own_unless_another_is_named() {
    assert!(parse("f.bps?leaf=g.bps.leaf").leaf_of.is_none());
    let n = parse("f.bps?min=32&leaf-of=old/g.bps&tables=t");
    assert_eq!(n.leaf_of.as_deref(), Some(std::path::Path::new("old/g.bps")));
    assert_eq!(n.label(), "search6:f.bps?leaf-of=g.bps");
}

#[test]
fn the_blind_share_is_none_unless_named() {
    assert_eq!(SixSettings::gate().two.blind, 0.0);
    let same = parse("f.bps?blind=0");
    assert_eq!((same.settings.two.blind, same.label()), (0.0, "search6:f.bps".into()));
    let n = parse("f.bps?leaf-values=f16&blind=0.1");
    assert_eq!(n.settings.two.blind, 0.1);
    assert_eq!(n.label(), "search6:f.bps?blind=0.1&leaf-values=f16");
    for wrong in ["1", "-0.1", "2", "NaN", "a"] {
        assert!(Named::parse(&format!("f.bps?blind={wrong}")).is_err(), "{wrong}");
    }
}

#[test]
fn the_multiway_search_is_off_unless_named_and_its_options_need_it() {
    assert_eq!(parse("f.bps").settings.multiway, Multiway::Blueprint);
    assert_eq!(
        parse("f.bps?multi=off").settings.multiway,
        Multiway::Blueprint
    );
    assert_eq!(
        parse("f.bps?multi=average").settings.multiway,
        Multiway::Search(MultiSix::plan())
    );
    assert_eq!(
        parse("f.bps?multi=average").label(),
        "search6:f.bps?multi=average"
    );
    let n = parse(
        "/m/r0.bps?mthreads=4&mturn=river&mmin=8&mwork=5_000/none/7&miters=1000/2000/3000\
         &read=never-all-in&multi=final",
    );
    let Multiway::Search(m) = n.settings.multiway else {
        panic!("{n:?}");
    };
    assert_eq!(
        m,
        MultiSix {
            iterations: [1_000, 2_000, 3_000],
            play: MultiPlay::Final,
            turn_leaf: true,
            work: [Some(5_000), None, Some(7)],
            min_iterations: 8,
            threads: 4,
            ..MultiSix::plan()
        }
    );
    // The name for reports: the play's options after the two-player ones, the threads left
    // out (the same answer on any number); read back as the same search.
    let label = n.label();
    assert_eq!(
        label,
        "search6:r0.bps?read=never-all-in&multi=final&miters=1000/2000/3000\
         &mwork=5000/none/7&mmin=8&mturn=river"
    );
    let again = parse(label.strip_prefix(PREFIX).unwrap());
    assert_eq!(
        again.settings.multiway,
        Multiway::Search(MultiSix { threads: 1, ..m })
    );
    assert!(parse("f.bps?multi=average&mturn=end")
        .label()
        .ends_with("multi=average"));

    // The search's options need it on.
    for bad in ["miters=1/2/3", "multi=off&mturn=river", "mthreads=2"] {
        assert!(
            refused(&format!("f.bps?{bad}")).contains("needs multi=average or multi=final"),
            "{bad}"
        );
    }
    assert!(refused("f.bps?multi=on").contains("off, average or final"));
    let on = |o: &str| refused(&format!("f.bps?multi=average&{o}"));
    assert!(on("mturn=flop").contains("end or river"));
    assert!(on("mthreads=0").contains("a positive number"));
    assert!(on("mmin=x").contains("a number"));
    for bad in ["1/2", "1/0/3", "1/x/3"] {
        assert!(on(&format!("miters={bad}")).contains("flop/turn/river"));
    }
    assert!(on("mwork=0/none/none").contains("flop/turn/river"));
    assert!(on("miters=1/2/3&miters=1/2/3").contains("twice"));
}

#[test]
fn every_flop_is_searched_unless_a_name_says_which() {
    assert_eq!(parse("f.bps").flops, Flops::All);
    assert_eq!(parse("f.bps?flops=all").label(), "search6:f.bps");
    let n = parse("f.bps?flops=big&blind=0.2");
    assert_eq!((n.flops, n.label()), (Flops::Big, "search6:f.bps?flops=big&blind=0.2".into()));
    assert!(refused("f.bps?flops=three").contains("all, two or big"));
    assert!(refused("f.bps?adapt=on&env=arena&flops=two").contains("flops"));
}

#[test]
fn every_street_is_searched_unless_a_name_says_which() {
    assert_eq!(parse("f.bps").streets, [true; 3]);
    assert_eq!(parse("f.bps?streets=flop+turn+river").label(), "search6:f.bps");
    let n = parse("f.bps?streets=river&blind=0.2");
    assert_eq!((n.streets, n.label()), ([false, false, true], "search6:f.bps?streets=river&blind=0.2".into()));
    assert_eq!(parse("f.bps?streets=river+flop&flops=two").label(), "search6:f.bps?flops=two&streets=flop+river");
    for bad in ["", "preflop", "flop+flop", "flop,river"] {
        assert!(refused(&format!("f.bps?streets={bad}")).contains("streets"));
    }
    assert!(refused("f.bps?streets=turn+river&leaf-of=g.bps").contains("no leaf tables"));
    assert_eq!(parse("f.bps?streets=flop&leaf-of=g.bps").streets, [true, false, false]);
    assert!(refused("f.bps?adapt=on&env=arena&streets=turn").contains("streets="));
}

#[test]
fn the_cache_of_pots_of_two_is_bounded_only_when_named_and_is_not_in_the_label() {
    assert_eq!(parse("f.bps").two_cache, None);
    let n = parse("f.bps?cache=64");
    assert_eq!((n.two_cache, n.label()), (Some(64), "search6:f.bps".into()));
    assert!(refused("f.bps?cache=7").contains("8 or more"));
}

#[test]
fn the_multiway_cache_is_bounded_only_when_named_and_is_not_in_the_label() {
    // `mcache=N` keeps N multiway rounds (at least 8); it changes no play, so the label is the
    // same as without it, as with `map` and `mthreads`.
    assert_eq!(parse("f.bps?multi=average").multi_cache, None);
    let n = parse("f.bps?multi=average&mcache=32");
    assert_eq!(n.multi_cache, Some(32));
    assert_eq!(n.label(), parse("f.bps?multi=average").label());
    assert_eq!(parse("f.bps?mcache=8&multi=final").multi_cache, Some(8));
    assert!(refused("f.bps?mcache=32").contains("needs multi=average or multi=final"));
    assert!(refused("f.bps?multi=average&mcache=7").contains("8 or more"));
    assert!(refused("f.bps?multi=average&mcache=x").contains("8 or more"));
    assert!(refused("f.bps?multi=average&mcache=8&mcache=9").contains("twice"));
}

#[test]
fn the_preflop_search_is_off_unless_named() {
    assert_eq!(parse("f.bps").preflop, None);
    assert_eq!(parse("f.bps?preflop=off").preflop, None);
    assert_eq!(parse("f.bps?preflop=off").label(), "search6:f.bps");
    let n = parse("f.bps?preflop=two");
    assert_eq!(n.preflop, Some(TablePreflopSettings::default()));
    assert_eq!(n.label(), "search6:f.bps?preflop=two");
    // It changes nothing else, and comes last in the label.
    let with = parse("/m/r0.bps?preflop=two&multi=average&read=never-all-in&iters=40/30/100");
    let without = parse("/m/r0.bps?multi=average&read=never-all-in&iters=40/30/100");
    assert_eq!(with.settings.multiway, without.settings.multiway);
    assert_eq!(with.read, without.read);
    assert_eq!(
        format!("{:?}", with.settings.two),
        format!("{:?}", without.settings.two)
    );
    assert_eq!(
        with.label(),
        "search6:r0.bps?read=never-all-in&iters=40/30/100&multi=average&preflop=two"
    );
    // The preflop search's own options, with preflop=two only; the label writes those that
    // differ from the default after it.
    let n = parse("f.bps?pf-floor=0.02&preflop=two&pf-iters=1600&pf-leaf=/x/f.bps.pfleaf80");
    let p = n.preflop.clone().unwrap();
    assert_eq!((p.iterations, p.range_floor), (1600, Some(0.02)));
    assert_eq!(p.leaf, Some(PathBuf::from("/x/f.bps.pfleaf80")));
    assert_eq!(
        n.label(),
        "search6:f.bps?preflop=two&pf-iters=1600&pf-floor=0.02&pf-leaf=f.bps.pfleaf80"
    );
    assert_eq!(
        parse("f.bps?preflop=two&pf-iters=400&pf-trigger=1").preflop,
        Some(TablePreflopSettings::default())
    );
    assert!(refused("f.bps?pf-iters=1600").contains("needs preflop=two"));
    assert!(refused("f.bps?preflop=off&pf-iters=1600").contains("needs preflop=two"));
    assert!(refused("f.bps?preflop=two&pf-iters=0").contains("positive"));
    assert!(refused("f.bps?preflop=two&pf-play=x").contains("average or final"));
    assert!(refused("f.bps?preflop=two&pf-iters=1&pf-iters=2").contains("twice"));
    assert!(refused("f.bps?preflop=three").contains("preflop=three: off or two"));
    assert!(refused("f.bps?preflop=two&preflop=off").contains("twice"));
    assert!(refused("f.bps?bogus=1").contains("multi, preflop, miters"));
    // Opened, the turn's leaf tables are looked for first.
    let missing = lbr6_opponent("search6:/nonexistent/m.bps?preflop=two", None, Load::Read);
    assert!(missing.unwrap().err().unwrap().contains("no leaf tables"));
}

#[test]
fn bad_names_are_refused() {
    assert!(refused("").contains("strategy file"));
    assert!(refused("?read=never-all-in").contains("strategy file"));
    assert!(refused("f.bps?read=never-all-in&read=none").contains("twice"));
    assert!(refused("f.bps?bogus=1").contains("the options are"));
    assert!(refused("f.bps?read").contains("KEY=VALUE"));
    assert!(refused("f.bps?read=sometimes").contains("never-all-in"));
    assert!(refused("f.bps?map=yes").contains("map=1 or map=0"));
    for bad in ["40/30", "40/30/100/5", "40/0/100", "40/x/100", "-1/30/100"] {
        assert!(refused(&format!("f.bps?iters={bad}")).contains("flop/turn/river"));
    }
    for bad in ["1/2", "0/none/none", "none/none/-3"] {
        assert!(refused(&format!("f.bps?work={bad}")).contains("flop/turn/river"));
    }
    assert!(refused("f.bps?min=x").contains("a number"));
    // The clock guard isn't offered: a match must repeat.
    assert!(refused("f.bps?clock=8").contains("the options are"));
}

#[test]
fn the_hooks_answer_only_search6_names() {
    let m = TableMatch::new(vec![]);
    assert!(table_seat("/m/mark3.bps", &m).is_none());
    assert!(table_seat("/m/mark3.bps?read=never-all-in", &m).is_none());
    assert!(lbr6_opponent("blueprint:/m/mark3.bps", None, Load::Read).is_none());
    assert!(lbr6_opponent("call", None, Load::Read).is_none());
    // A search6 name is theirs, refused when it can't be read or loaded.
    let bad = table_seat("search6:/m/mark3.bps?bogus=1", &m).unwrap();
    assert!(bad.err().unwrap().contains("the options are"));
    let missing = table_seat("search6:/nonexistent/mark3.bps", &m).unwrap();
    assert!(missing.is_err());
    let missing = lbr6_opponent("search6:/nonexistent/mark3.bps", None, Load::Read).unwrap();
    assert!(missing.err().unwrap().contains("no leaf tables"));
    // The latency harness's: its own options refused before any file is read.
    let opts = |pairs: &[(&str, &str)]| -> HashMap<String, String> {
        pairs
            .iter()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect()
    };
    let refused = |name: &str, command: &str, o: &HashMap<String, String>| -> String {
        let l = Latency {
            command,
            tables: None,
            load: Load::Read,
            opts: o,
        };
        match latency_seat(name, &l) {
            Some(Err(e)) => e,
            Some(Ok(s)) => panic!("{name} is seated as {}", s.label),
            None => panic!("{name} isn't the hook's"),
        }
    };
    let none = opts(&[]);
    let l = Latency {
        command: "run",
        tables: None,
        load: Load::Read,
        opts: &none,
    };
    assert!(latency_seat("blueprint:/m/mark3.bps", &l).is_none());
    assert!(latency_seat("call", &l).is_none());
    let clock = opts(&[("clock-ms", "5000")]);
    assert!(refused("search6:/m/f.bps", "record", &clock).contains("--clock-ms is for run"));
    assert!(
        refused("search6:/m/f.bps", "run", &opts(&[("clock-ms", "0")]))
            .contains("--clock-ms: a positive number")
    );
    assert!(
        refused("search6:/m/f.bps", "run", &opts(&[("threads", "0")]))
            .contains("--threads: a positive number")
    );
    assert!(
        refused("search6:/m/f.bps?multi=average&mthreads=2", "run", &none)
            .contains("mthreads= is the command's --threads")
    );
    assert!(refused("search6:/nonexistent/f.bps", "run", &clock).contains("/nonexistent/f.bps"));
}

/// L3's X by name (`adapt=on`, DESIGN 7.1(1) and 9): off by default and strictly parsed. Its
/// options need it, malformed values and other environments are refused, never a silent S;
/// `Named::open` refuses an X name, so a host that doesn't seat X can't play S in its place.
#[test]
fn l3_s_options_need_adapt_on_and_are_strictly_parsed() {
    let s = parse("/m/lab_n.bps?preflop=two");
    assert!(s.adapt.is_none());
    assert!(parse("/m/lab_n.bps?adapt=off").adapt.is_none());
    let x = parse(
        "/m/lab_n.bps?preflop=two&adapt=on&book=/b/stations.psbook&env=arena&l3=/r/l3.json\
         &frozen=1&alias=arena:lbr6-wide-t=sim:station0",
    );
    let a = x.adapt.clone().unwrap();
    assert_eq!(a.book, Some(PathBuf::from("/b/stations.psbook")));
    assert_eq!(a.env.as_deref(), Some("arena"));
    assert_eq!(a.l3, Some(PathBuf::from("/r/l3.json")));
    assert!(a.frozen);
    assert_eq!(
        a.alias,
        Some(("arena:lbr6-wide-t".to_string(), "sim:station0".to_string()))
    );
    // Everything else is S's, as without adapt=on.
    assert_eq!(x.preflop.is_some(), s.preflop.is_some());
    assert_eq!(
        x.label(),
        "search6:lab_n.bps?preflop=two&adapt=on&book=stations.psbook&env=arena&l3=l3.json\
         &frozen=1&alias=arena:lbr6-wide-t=sim:station0"
    );
    assert_eq!(
        parse("/m/lab_n.bps?adapt=on").label(),
        "search6:lab_n.bps?adapt=on"
    );
    assert!(!parse("/m/lab_n.bps?adapt=on&frozen=0").adapt.unwrap().frozen);
    // Refused.
    assert!(refused("f.bps?adapt=onn").contains("adapt=onn: on or off"));
    assert!(refused("f.bps?adapt=1").contains("on or off"));
    for k in ["book=b", "env=arena", "l3=l.json", "frozen=1"] {
        assert!(
            refused(&format!("f.bps?{k}")).contains("needs adapt=on"),
            "{k}"
        );
        assert!(
            refused(&format!("f.bps?adapt=off&{k}")).contains("needs adapt=on"),
            "{k}"
        );
    }
    assert!(refused("f.bps?adapt=on&alias=a=b").contains("alias= needs frozen=1"));
    assert!(refused("f.bps?adapt=on&frozen=1&alias=ab").contains("alias=FROM=TO"));
    assert!(refused("f.bps?adapt=on&frozen=1&alias==b").contains("alias=FROM=TO"));
    assert!(refused("f.bps?adapt=on&frozen=yes").contains("frozen=yes: 1 or 0"));
    assert!(refused("f.bps?adapt=on&book=").contains("a value"));
    for env in ["live", "live:ggpoker", "GGPoker", "Simulator", "sim"] {
        assert!(
            refused(&format!("f.bps?adapt=on&env={env}")).contains("rule 4"),
            "{env}"
        );
    }
    assert!(refused("f.bps?adapt=on&adapt=on").contains("twice"));
    assert!(refused("f.bps?adapt=on&bookk=b").contains("the options are"));
    // A host that doesn't seat X refuses the name before any file is read.
    let e = x.open(None, Load::Read).err().unwrap();
    assert!(e.contains("L3's X"), "{e}");
    let none: HashMap<String, String> = HashMap::new();
    let l = Latency {
        command: "run",
        tables: None,
        load: Load::Read,
        opts: &none,
    };
    // The latency harness seats X frozen only, reading the ids --x-ids gives (FC-S).
    match latency_seat("search6:/nonexistent/f.bps?adapt=on", &l) {
        Some(Err(e)) => assert!(e.contains("X in table-latency reads a frozen book"), "{e}"),
        _ => panic!("the latency harness seated a learning X"),
    }
    match latency_seat("search6:/nonexistent/f.bps?adapt=on&frozen=1", &l) {
        Some(Err(e)) => assert!(e.contains("needs --x-ids"), "{e}"),
        _ => panic!("the latency harness seated X without its ids"),
    }
    match lbr6_opponent("search6:/nonexistent/f.bps?adapt=on", None, Load::Read) {
        Some(Err(e)) => assert!(e.contains("L3's X"), "{e}"),
        _ => panic!("lbr6's plain hook seated X"),
    }
    // table-match seats X, but a learning X only in one stream, and at one place.
    let m = TableMatch::new(vec![
        "/m/f.bps".to_string(),
        "search6:/nonexistent/f.bps?adapt=on".to_string(),
    ]);
    match table_seat("search6:/nonexistent/f.bps?adapt=on", &m) {
        Some(Err(e)) => assert!(e.contains("/nonexistent/f.bps"), "{e}"),
        _ => panic!("table-match didn't answer"),
    }
}

/// FC-S's ids (`--x-ids`): one a seat, `-` for none, ours only (rule 4), as many as every
/// decision's table has; all refused before any file is read.
#[test]
fn the_latency_harness_reads_x_s_ids_by_seat() {
    use search::adapt_host::latency_ids;
    assert_eq!(
        latency_ids("-,arena:call#1,sim:station").unwrap(),
        [None, Some("arena:call#1".to_string()), Some("sim:station".to_string())]
    );
    for (text, says) in [
        ("arena:call#1", "2 to 6"),
        ("-,-,-,-,-,-,-", "2 to 6"),
        ("-,,arena:a", "an empty id"),
        ("-,live:someone", "rule 4"),
        ("-,someone", "rule 4"),
        ("-,arena:", "rule 4"),
    ] {
        let e = latency_ids(text).unwrap_err();
        assert!(e.contains(says), "{text}: {e}");
    }
    // A set of heads-up decisions: three ids are refused for it, in run; in record, the
    // agents are counted.
    let dir = std::env::temp_dir().join(format!("search-seat6-xids-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let config = nlhe::Config::new(&[1_000, 1_000], 50, 100, 0, 0).unwrap();
    let mut players = vec![
        arena::bots::builtin("call").unwrap().player(),
        arena::bots::builtin("call").unwrap().player(),
    ];
    let points = arena::latency::record(&mut players, &config, 2, 1, "s", |_, _| true);
    let set = dir.join("set.json");
    arena::latency::DecisionSet {
        description: "test".into(),
        points,
    }
    .save(&set)
    .unwrap();
    let x = "search6:/nonexistent/f.bps?adapt=on&frozen=1";
    let seat = |command: &str, opts: &[(&str, &str)]| -> String {
        let opts: HashMap<String, String> = opts
            .iter()
            .map(|(k, v)| (k.to_string(), v.to_string()))
            .collect();
        let l = Latency {
            command,
            tables: None,
            load: Load::Read,
            opts: &opts,
        };
        match latency_seat(x, &l) {
            Some(Err(e)) => e,
            _ => panic!("seated"),
        }
    };
    let sets = set.display().to_string();
    let e = seat("run", &[("sets", &sets), ("x-ids", "-,arena:a#1,arena:a#2")]);
    assert!(e.contains("names 3 seats") && e.contains("a table of 2"), "{e}");
    let e = seat("record", &[("agents", "call,call"), ("x-ids", "-,arena:a#1,arena:a#2")]);
    assert!(e.contains("--agents 2"), "{e}");
    let e = seat("run", &[("sets", &sets), ("x-ids", "-,live:x")]);
    assert!(e.contains("rule 4"), "{e}");
    // The right count passes the checks and reaches the file, which isn't there.
    let e = seat("run", &[("sets", &sets), ("x-ids", "-,arena:a#1")]);
    assert!(e.contains("/nonexistent/f.bps"), "{e}");
    std::fs::remove_dir_all(&dir).ok();
}

/// A small table blueprint (three at 10 big blinds, the minimal menu) trained with `tables`,
/// saved in `dir`; the folder its header names is gone afterwards (`tests/cloud_job.rs`), so
/// every load needs `--tables` or `tables=`.
fn small_table_blueprint(tables: &Path, dir: &Path) -> PathBuf {
    let named = dir.join("table-tables-on-another-machine");
    std::os::unix::fs::symlink(tables, &named).unwrap();
    let buckets = Arc::new(Buckets::load(&named).unwrap());
    let spec = TableSpec {
        players: 3,
        stack_bb: 10,
        menu: "minimal".into(),
        abstraction: named.clone(),
        training: Training {
            threads: 2,
            ..Training::default()
        },
        ante: 0,
        rake: Default::default(),
        limp: None,
        share: None,
    };
    let mut run = TableRun::open_with(spec, &dir.join("table-run"), buckets).unwrap();
    run.train(60_000, None).unwrap();
    let path = dir.join("table.bps");
    run.export().unwrap().file.save(&path).unwrap();
    std::fs::remove_file(&named).unwrap();
    path
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn search_table_match_and_lbr6_play_search6_by_name() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-seat6-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_table_blueprint(&tables, &dir);
    let file = strategy.display().to_string();
    let search = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_search"))
            .args(args)
            .output()
            .unwrap();
        let text = String::from_utf8(out.stdout).unwrap();
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        (out.status.success(), text, err)
    };
    let t = tables.display().to_string();

    // Its leaf tables (16 lanes: both players choose at the flop's leaves), next to the file.
    let (ok, _, err) = search(&[
        "leaf",
        "--strategy",
        &file,
        "--tables",
        &t,
        "--deals",
        "20000",
        "--lanes",
        "16",
        "--threads",
        "2",
    ]);
    assert!(ok, "{err}");
    assert!(PathBuf::from(format!("{file}.leaf")).exists());

    // table-match: R0's searcher at one place, the file at the others.
    let name = format!("search6:{file}?read=never-all-in&iters=40/30/100");
    let strategies = format!("{name},{file}");
    let line_of = |threads: &str| {
        let (ok, text, err) = search(&[
            "table-match",
            "--strategies",
            &strategies,
            "--tables",
            &t,
            "--deals",
            "40",
            "--seed",
            "3",
            "--threads",
            threads,
            "--lineup",
            "0,1,1",
        ]);
        assert!(ok, "{err}");
        serde_json::from_str::<serde_json::Value>(text.trim()).unwrap()
    };
    let one = line_of("1");
    let three = line_of("3");
    assert_eq!(one["command"], "table-match");
    assert_eq!(one["report"]["results"], three["report"]["results"]);
    let results = one["report"]["results"].as_array().unwrap();
    assert_eq!(
        results[0]["agent"],
        "0:search6:table.bps?read=never-all-in&iters=40/30/100"
    );
    assert_eq!(results[1]["agent"], "1:table.bps");
    for r in results {
        assert_eq!(r["illegal_actions"], 0, "{r}");
    }
    // The file's off-tree entry, and the searcher's counts under its name as given.
    assert_eq!(one["off_tree"].as_array().unwrap().len(), 1);
    let other = &one["other_seats"][0];
    assert_eq!(other["name"], serde_json::json!(name));
    let decisions = other["decisions"].as_u64().unwrap();
    let searched = other["searched"].as_u64().unwrap();
    assert!(searched > 0 && searched <= decisions, "{other}");
    assert_eq!(other["work_capped"], 0, "{other}");
    assert_eq!(one["other_seats"], three["other_seats"]);

    // The leaf options: the opponent alone choosing (7 of the 16 lanes) on the tables held in
    // f16. Every action legal, its name with them in the line, its pots of two searched.
    let leafed = format!(
        "search6:{file}?read=never-all-in&iters=40/30/100&leaf-choice=opponent&leaf-values=f16"
    );
    let (ok, text, err) = search(&[
        "table-match",
        "--strategies",
        &format!("{leafed},{file}"),
        "--tables",
        &t,
        "--deals",
        "40",
        "--seed",
        "3",
        "--threads",
        "3",
        "--lineup",
        "0,1,1",
    ]);
    assert!(ok, "{err}");
    let line: serde_json::Value = serde_json::from_str(text.trim()).unwrap();
    let results = line["report"]["results"].as_array().unwrap();
    assert_eq!(
        results[0]["agent"],
        "0:search6:table.bps?read=never-all-in&iters=40/30/100&leaf-choice=opponent\
         &leaf-values=f16"
    );
    for r in results {
        assert_eq!(r["illegal_actions"], 0, "{r}");
    }
    let other = &line["other_seats"][0];
    assert_eq!(other["name"], serde_json::json!(leafed));
    assert!(other["searched"].as_u64().unwrap() > 0, "{other}");

    // Refused: an unknown option, missing leaf tables.
    let bad = format!("search6:{file}?bogus=1,{file}");
    let (ok, _, err) = search(&["table-match", "--strategies", &bad, "--tables", &t]);
    assert!(!ok && err.contains("the options are"), "{err}");
    let bad = format!("search6:{file}?leaf=/nonexistent.leaf,{file}");
    let (ok, _, err) = search(&["table-match", "--strategies", &bad, "--tables", &t]);
    assert!(!ok && err.contains("no leaf tables"), "{err}");

    // lbr6: LBR6 against the searcher at every other seat, its counts in the report.
    let out = dir.join("lbr6.json");
    let (ok, _, err) = search(&[
        "lbr6",
        "--against",
        &format!("search6:{file}?iters=40/30/100"),
        "--players",
        "3",
        "--stack-bb",
        "10",
        "--deals",
        "4",
        "--seed",
        "5",
        "--tables",
        &t,
        "--max-runouts",
        "200",
        "--preflop-boards",
        "20",
        "--out",
        out.to_str().unwrap(),
    ]);
    assert!(ok, "{err}");
    let report: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(&out).unwrap()).unwrap();
    assert!(
        report
            .to_string()
            .contains("search6:table.bps?iters=40/30/100"),
        "{report}"
    );
    // The searcher's counts, added after the run: its solves, far fewer than LBR6's questions.
    let counts = &report["search6"]["search6:table.bps?iters=40/30/100"];
    let solves = counts["solves"].as_u64().unwrap();
    assert!(
        solves > 0 && solves < counts["decisions"].as_u64().unwrap(),
        "{counts}"
    );

    // table-latency: a set recorded with the searcher (searching its multiway pots too) and
    // the file, and one recorded by three calling bots, then the searcher timed on both with
    // two threads and its clock guard on. The file is trained by lock-free threads, so it
    // differs from run to run, and so does the first set: its six deals at 10 big blinds can
    // all end before the flop, leaving no point (flop, turn and river are recorded). The bots
    // check every street of every deal: 6 deals x 3 streets x 3 seats, three-way, whatever
    // the file.
    let named = format!("search6:{file}?iters=40/30/100&multi=average&miters=1024/1024/1024");
    let me = format!("blueprint:{file}");
    let agents = format!("{named},{me},{me}");
    let set = dir.join("set.json").display().to_string();
    let record = [
        "table-latency",
        "record",
        "--agents",
        &agents,
        "--deals",
        "6",
        "--seed",
        "4",
        "--stack",
        "10",
        "--tables",
        &t,
        "--out",
        &set,
    ];
    let (ok, _, err) = search(&record);
    assert!(ok, "{err}");
    let calls = dir.join("calls.json").display().to_string();
    let (ok, _, err) = search(&[
        "table-latency",
        "record",
        "--agents",
        "call,call,call",
        "--deals",
        "6",
        "--seed",
        "4",
        "--stack",
        "10",
        "--tables",
        &t,
        "--out",
        &calls,
    ]);
    assert!(ok, "{err}");
    let points = |path: &str| {
        let v: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap();
        v["points"].as_array().unwrap().len() as u64
    };
    assert_eq!(points(&calls), 54);
    let sets = format!("{set},{calls}");
    let report = dir.join("latency.json").display().to_string();
    let (ok, _, err) = search(&[
        "table-latency",
        "run",
        "--agent",
        &named,
        "--fallback",
        &me,
        "--sets",
        &sets,
        "--tables",
        &t,
        "--threads",
        "2",
        "--clock-ms",
        "5000",
        "--out",
        &report,
    ]);
    assert!(ok, "{err}");
    let r: serde_json::Value =
        serde_json::from_str(&std::fs::read_to_string(&report).unwrap()).unwrap();
    let n = r["groups"]["all"]["n"].as_u64().unwrap();
    assert!(n > 0, "{r}");
    assert_eq!(n, points(&set) + points(&calls), "{r}");
    let seat = &r["seats"]["search6:table.bps?iters=40/30/100&multi=average&miters=1024/1024/1024"];
    assert_eq!(seat["decisions"].as_u64(), Some(n), "{r}");
    assert!(seat["solves"].as_u64().unwrap() > 0, "{seat}");
    assert_eq!(
        (seat["threads"].as_u64(), seat["clock_ms"].as_f64()),
        (Some(2), Some(5000.0))
    );
    // Refused: the clock in a recording, a name's own threads.
    let mut clocked = record.to_vec();
    clocked.extend(["--clock-ms", "5000"]);
    let (ok, _, err) = search(&clocked);
    assert!(!ok && err.contains("--clock-ms is for run"), "{err}");
    let threaded = format!("{named}&mthreads=2");
    let (ok, _, err) = search(&[
        "table-latency",
        "run",
        "--agent",
        &threaded,
        "--fallback",
        &me,
        "--sets",
        &set,
        "--tables",
        &t,
        "--out",
        &report,
    ]);
    assert!(
        !ok && err.contains("mthreads= is the command's --threads"),
        "{err}"
    );
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn search_lbr6_plays_the_table_preflop_search_by_name() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-pfsearch-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_table_blueprint(&tables, &dir);
    let file = strategy.display().to_string();
    let t = tables.display().to_string();
    let search = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_search"))
            .args(args)
            .output()
            .unwrap();
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        (out.status.success(), err)
    };
    // Its tables from the command, or from the name as the bindings write it, memory-mapped.
    let name = format!("pfsearch:{file}?read=never-all-in");
    let named = format!("pfsearch:{file}?tables={t}&read=never-all-in&map=1");
    let lbr6 = |threads: &str, tag: &str, name: &str| {
        let (out, rows) = (
            dir.join(format!("{tag}.json")),
            dir.join(format!("{tag}.csv")),
        );
        let tables = if name.contains("tables=") {
            "/nonexistent"
        } else {
            t.as_str()
        };
        let (ok, err) = search(&[
            "lbr6",
            "--against",
            name,
            "--settings",
            "wide-t",
            "--players",
            "3",
            "--stack-bb",
            "10",
            "--deals",
            "20",
            "--seed",
            "5",
            "--tables",
            tables,
            "--threads",
            threads,
            "--max-runouts",
            "200",
            "--preflop-boards",
            "20",
            "--out",
            out.to_str().unwrap(),
            "--deal-rows",
            rows.to_str().unwrap(),
        ]);
        (ok, err, out, rows)
    };

    // Without its preflop leaf tables it is refused, naming them.
    let (ok, err, _, _) = lbr6("1", "none", &name);
    assert!(!ok && err.contains("preflop leaf tables"), "{err}");

    // Its preflop leaf tables, next to the file.
    let (ok, err) = search(&[
        "leaf",
        "--strategy",
        &file,
        "--tables",
        &t,
        "--start",
        "flop",
        "--deals",
        "4000",
        "--threads",
        "2",
    ]);
    assert!(ok, "{err}");
    assert!(PathBuf::from(format!("{file}.pfleaf")).exists());

    // LBR6-wide-T against it at both other seats, on 1 thread with the command's tables and
    // on 3 with the name's (the command's a directory that isn't there): the same deals,
    // figure for figure, and its counts under its name as given.
    let (ok, err, out1, rows1) = lbr6("1", "one", &name);
    assert!(ok, "{err}");
    let (ok, err, out3, rows3) = lbr6("3", "three", &named);
    assert!(ok, "{err}");
    assert_eq!(
        std::fs::read_to_string(&rows1).unwrap(),
        std::fs::read_to_string(&rows3).unwrap()
    );
    let read = |p: &Path| -> serde_json::Value {
        serde_json::from_str(&std::fs::read_to_string(p).unwrap()).unwrap()
    };
    let (one, three) = (read(&out1), read(&out3));
    assert!(one.get("search6").is_none(), "{one}");
    let c = &one["pfsearch"][name.as_str()];
    println!("{c}");
    let n = |k: &str| c[k].as_u64().unwrap_or_else(|| panic!("{k}: {c}"));
    assert!(
        n("preflop") >= n("off_menu") && n("off_menu") >= n("two"),
        "{c}"
    );
    assert_eq!(n("searched") + n("fallback"), n("two"), "{c}");
    assert!(n("searched") > 0 && n("solves") > 0, "{c}");
    assert!(n("blueprint_decisions") > 0, "{c}");
    // The decisions are the same on any number of threads (solves can be run twice when two
    // threads reach one at once).
    let c3 = &three["pfsearch"][named.as_str()];
    for k in ["preflop", "off_menu", "two", "searched", "fallback"] {
        assert_eq!(c[k], c3[k], "{k}: {c} against {c3}");
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn search_table_match_and_lbr6_play_search6_with_the_preflop_search_by_name() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-six-pf-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_table_blueprint(&tables, &dir);
    let file = strategy.display().to_string();
    let t = tables.display().to_string();
    let search = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_search"))
            .args(args)
            .output()
            .unwrap();
        let text = String::from_utf8(out.stdout).unwrap();
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        (out.status.success(), text, err)
    };
    // Its turn leaf tables (16 lanes), next to the file.
    let (ok, _, err) = search(&[
        "leaf",
        "--strategy",
        &file,
        "--tables",
        &t,
        "--deals",
        "4000",
        "--lanes",
        "16",
        "--threads",
        "2",
    ]);
    assert!(ok, "{err}");
    let name = format!("search6:{file}?read=never-all-in&iters=40/30/100&preflop=two");
    let label = "search6:table.bps?read=never-all-in&iters=40/30/100&preflop=two";
    let strategies = format!("{name},{file}");
    let table_match = |threads: &str| {
        search(&[
            "table-match",
            "--strategies",
            &strategies,
            "--tables",
            &t,
            "--deals",
            "40",
            "--seed",
            "3",
            "--threads",
            threads,
            "--lineup",
            "0,1,1",
        ])
    };

    // Without its preflop leaf tables it is refused, naming them.
    let (ok, _, err) = table_match("1");
    assert!(!ok && err.contains("preflop leaf tables"), "{err}");
    let (ok, _, err) = search(&[
        "leaf",
        "--strategy",
        &file,
        "--tables",
        &t,
        "--start",
        "flop",
        "--deals",
        "4000",
        "--threads",
        "2",
    ]);
    assert!(ok, "{err}");

    // table-match beside the file: legal, the same on 1 and 3 threads, its name in the line.
    // The file plays its menu, so no action before the flop is off it and the preflop
    // search never searches: every preflop decision counted, none of a pot of two after an
    // action off the menu.
    let line = |threads: &str| {
        let (ok, text, err) = table_match(threads);
        assert!(ok, "{err}");
        serde_json::from_str::<serde_json::Value>(text.trim()).unwrap()
    };
    let (one, three) = (line("1"), line("3"));
    assert_eq!(one["report"]["results"], three["report"]["results"]);
    let results = one["report"]["results"].as_array().unwrap();
    assert_eq!(results[0]["agent"], format!("0:{label}"));
    for r in results {
        assert_eq!(r["illegal_actions"], 0, "{r}");
    }
    let other = &one["other_seats"][0];
    assert_eq!(other["name"], serde_json::json!(name));
    let n = |c: &serde_json::Value, k: &str| c[k].as_u64().unwrap_or_else(|| panic!("{k}: {c}"));
    assert!(n(other, "preflop_decisions") > 0, "{other}");
    assert!(
        n(other, "decisions") > n(other, "preflop_decisions"),
        "{other}"
    );
    assert!(n(other, "searched") > 0, "{other}");
    for k in [
        "preflop_off_menu",
        "preflop_two",
        "preflop_searched",
        "preflop_solves",
    ] {
        assert_eq!(n(other, k), 0, "{k}: {other}");
    }
    assert_eq!(one["other_seats"], three["other_seats"]);

    // LBR6-wide-T against it at both other seats: its bets off the menu make it search before
    // the flop; the same deals on 1 thread and on 3, its counts under its label.
    let lbr6 = |threads: &str, tag: &str| {
        let (out, rows) = (
            dir.join(format!("{tag}.json")),
            dir.join(format!("{tag}.csv")),
        );
        let (ok, _, err) = search(&[
            "lbr6",
            "--against",
            &name,
            "--settings",
            "wide-t",
            "--players",
            "3",
            "--stack-bb",
            "10",
            "--deals",
            "20",
            "--seed",
            "5",
            "--tables",
            &t,
            "--threads",
            threads,
            "--max-runouts",
            "200",
            "--preflop-boards",
            "20",
            "--out",
            out.to_str().unwrap(),
            "--deal-rows",
            rows.to_str().unwrap(),
        ]);
        assert!(ok, "{err}");
        let report: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(&out).unwrap()).unwrap();
        (report, std::fs::read_to_string(&rows).unwrap())
    };
    let (r1, rows1) = lbr6("1", "one");
    let (r3, rows3) = lbr6("3", "three");
    assert_eq!(rows1, rows3);
    let c = &r1["search6"][label];
    println!("{c}");
    assert!(n(c, "preflop_decisions") >= n(c, "preflop_off_menu"), "{c}");
    assert!(n(c, "preflop_off_menu") >= n(c, "preflop_two"), "{c}");
    assert_eq!(
        n(c, "preflop_searched") + n(c, "preflop_fallback"),
        n(c, "preflop_two"),
        "{c}"
    );
    assert!(
        n(c, "preflop_searched") > 0 && n(c, "preflop_solves") > 0,
        "{c}"
    );
    // Its solves' times, one a solve that ran to the end (a failed one is counted, not timed).
    let ms = c["preflop_solve_ms"].as_array().unwrap();
    assert!(
        !ms.is_empty() && ms.len() as u64 <= n(c, "preflop_solves"),
        "{c}"
    );
    assert!(ms.iter().all(|x| x.as_f64().unwrap() > 0.0), "{c}");
    let c3 = &r3["search6"][label];
    for k in [
        "decisions",
        "preflop_decisions",
        "preflop_off_menu",
        "preflop_two",
        "preflop_searched",
        "preflop_fallback",
    ] {
        assert_eq!(c[k], c3[k], "{k}: {c} against {c3}");
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

/// The rows `search table-match --rows` wrote, without their header line (which names the
/// agents).
fn row_bytes(path: &Path) -> Vec<u8> {
    let bytes = std::fs::read(path).unwrap();
    let start = bytes.iter().position(|&b| b == b'\n').unwrap() + 1;
    bytes[start..].to_vec()
}

/// L3's X by name on built tables (`docs/research/runs/l3/DESIGN.md`, sections 9 and 10,
/// "Hosts"). In `search table-match`: X with an empty frozen book plays S's match bit for bit
/// (duplicate, on three threads), and so does each of its one-stream runs (`--rotation R`)
/// against S's duplicate rows at R; a learning X plays one stream, learns about the other
/// places' players by their ids and reports its counts and ledgers; refused without
/// `--rotation` and at two places. In `search lbr6`: X listed once a place, frozen and empty,
/// gives S's deal rows bit for bit (duplicate, three threads); a learning X plays one stream
/// with an instance a place, each reported; refused as one spec for every place and without
/// `--rotation`.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn search_table_match_and_lbr6_play_l3_s_x_by_name() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-seat6-x-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let strategy = small_table_blueprint(&tables, &dir);
    let file = strategy.display().to_string();
    let search = |args: &[&str]| {
        let out = Command::new(env!("CARGO_BIN_EXE_search"))
            .args(args)
            .output()
            .unwrap();
        let text = String::from_utf8(out.stdout).unwrap();
        let err = String::from_utf8_lossy(&out.stderr).into_owned();
        (out.status.success(), text, err)
    };
    let t = tables.display().to_string();
    let (ok, _, err) = search(&[
        "leaf", "--strategy", &file, "--tables", &t, "--deals", "20000", "--lanes", "16",
        "--threads", "2",
    ]);
    assert!(ok, "{err}");

    let s = format!("search6:{file}?iters=40/30/100");
    let x = |opts: &str| format!("search6:{file}?iters=40/30/100&adapt=on{opts}");
    let table_match = |agent: &str, rows: &Path, extra: &[&str]| {
        let strategies = format!("{agent},{file}");
        let rows = rows.display().to_string();
        let mut args = vec![
            "table-match", "--strategies", &strategies, "--tables", &t, "--deals", "30",
            "--seed", "9", "--lineup", "0,1,1", "--rows", &rows,
        ];
        args.extend_from_slice(extra);
        let (ok, text, err) = search(&args);
        (ok, text, err)
    };
    let line = |r: (bool, String, String)| -> serde_json::Value {
        assert!(r.0, "{}", r.2);
        serde_json::from_str(r.1.trim()).unwrap()
    };
    // S, duplicate, three threads; X frozen and empty: the same rows.
    let s_rows = dir.join("s.rows");
    let one = line(table_match(&s, &s_rows, &["--threads", "3"]));
    let x_rows = dir.join("x.rows");
    let frozen = x("&frozen=1");
    let two = line(table_match(&frozen, &x_rows, &["--threads", "3"]));
    assert_eq!(row_bytes(&s_rows), row_bytes(&x_rows));
    assert_eq!(
        one["report"]["results"][1]["bb_per_100"],
        two["report"]["results"][1]["bb_per_100"]
    );
    let report = &two["other_seats"][0];
    assert_eq!(report["frozen"], true, "{report}");
    assert_eq!(report["l3"]["x_decisions"], 0, "{report}");
    assert!(report["ledgers"].as_array().unwrap().is_empty(), "{report}");
    // The duplicate rows at each rotation, one stream each.
    let all = row_bytes(&s_rows);
    let row_len = all.len() / 90; // 30 deals x 3 rotations
    for r in 0..3usize {
        let rows = dir.join(format!("x{r}.rows"));
        let rs = r.to_string();
        let l = line(table_match(&frozen, &rows, &["--rotation", &rs]));
        assert_eq!(l["rotation"], r);
        let expected: Vec<u8> = (0..30)
            .flat_map(|d| {
                let k = 3 * d + r;
                all[k * row_len..(k + 1) * row_len].to_vec()
            })
            .collect();
        assert_eq!(row_bytes(&rows), expected, "rotation {r}");
    }
    // A learning X: one stream, its book about the other places' players.
    let learning = x("");
    let l = line(table_match(&learning, &dir.join("l.rows"), &["--rotation", "1"]));
    for result in l["report"]["results"].as_array().unwrap() {
        assert_eq!(result["illegal_actions"], 0, "{result}");
    }
    let report = &l["other_seats"][0];
    assert_eq!(report["frozen"], false, "{report}");
    assert_eq!(report["config"]["safety"], "measured", "the report names its safety form: {report}");
    let mut ids: Vec<&str> = report["ledgers"]
        .as_array()
        .unwrap()
        .iter()
        .map(|e| e["id"].as_str().unwrap())
        .collect();
    ids.sort_unstable();
    assert_eq!(ids, ["arena:table.bps#1", "arena:table.bps#2"], "{report}");
    assert!(report["s"]["decisions"].as_u64().unwrap() > 0, "{report}");
    // Refused: a learning X without --rotation, and at two places.
    let (ok, _, err) = table_match(&learning, &dir.join("no.rows"), &[]);
    assert!(!ok && err.contains("--rotation"), "{err}");
    let strategies = format!("{learning},{file}");
    let (ok, _, err) = search(&[
        "table-match", "--strategies", &strategies, "--tables", &t, "--deals", "3",
        "--lineup", "0,0,1", "--rotation", "0",
    ]);
    assert!(!ok && err.contains("one place"), "{err}");
    // Refused: a name for the simulator in the arena (rule 4: a book is for where it plays).
    let simulator = x("&frozen=1&env=simulator");
    let (ok, _, err) = table_match(&simulator, &dir.join("e.rows"), &[]);
    assert!(!ok && err.contains("env=simulator"), "{err}");

    // lbr6: S at both places, then X frozen and empty listed once a place: the same deals.
    let lbr6 = |against: &str, rows: &Path, extra: &[&str]| {
        let rows = rows.display().to_string();
        let out = dir.join("lbr6.json").display().to_string();
        let mut args = vec![
            "lbr6", "--against", against, "--players", "3", "--stack-bb", "10", "--deals", "6",
            "--seed", "5", "--tables", &t, "--max-runouts", "200", "--preflop-boards", "20",
            "--settings", "wide-t", "--deal-rows", &rows, "--out", &out,
        ];
        args.extend_from_slice(extra);
        let (ok, _, err) = search(&args);
        let report = ok.then(|| {
            serde_json::from_str::<serde_json::Value>(&std::fs::read_to_string(&out).unwrap())
                .unwrap()
        });
        (report, err)
    };
    let (r, err) = lbr6(&s, &dir.join("s.csv"), &["--threads", "3"]);
    assert!(r.is_some(), "{err}");
    let both = format!("{frozen},{frozen}");
    let (r, err) = lbr6(&both, &dir.join("x.csv"), &["--threads", "3"]);
    let r = r.unwrap_or_else(|| panic!("{err}"));
    assert_eq!(
        std::fs::read_to_string(dir.join("s.csv")).unwrap(),
        std::fs::read_to_string(dir.join("x.csv")).unwrap()
    );
    let l3 = r["l3"].as_object().unwrap();
    assert_eq!(l3.len(), 2, "{r}");
    // A learning X in one stream, an instance at each place.
    let both = format!("{learning},{learning}");
    let (r, err) = lbr6(&both, &dir.join("l.csv"), &["--rotation", "2"]);
    let r = r.unwrap_or_else(|| panic!("{err}"));
    assert_eq!(r["rotation"], 2);
    let l3 = r["l3"].as_object().unwrap();
    assert_eq!(l3.len(), 2, "{r}");
    for (name, report) in l3 {
        assert!(name.ends_with("#1") || name.ends_with("#2"), "{name}");
        assert_eq!(report["frozen"], false);
        let ids: Vec<&str> = report["ledgers"]
            .as_array()
            .unwrap()
            .iter()
            .map(|e| e["id"].as_str().unwrap())
            .collect();
        assert!(ids.contains(&"arena:lbr6-wide-t"), "{report}");
    }
    // Refused: X as one spec for every place; a learning X without --rotation.
    let (r, err) = lbr6(&learning, &dir.join("n.csv"), &["--rotation", "0"]);
    assert!(r.is_none() && err.contains("once a place"), "{err}");
    let (r, err) = lbr6(&both, &dir.join("n.csv"), &[]);
    assert!(r.is_none() && err.contains("--rotation"), "{err}");

    // table-latency (FC-S, DESIGN 8) on a set recorded by three calling bots: S (L-S), then X
    // frozen with an empty book (L-0) answer the same on every decision; X frozen with a book
    // learnt about two calling bots, read at every seat by --x-ids (L-W), plays the set
    // through, the ids and the book's players in its report.
    let calls = dir.join("calls.json").display().to_string();
    let (ok, _, err) = search(&[
        "table-latency", "record", "--agents", "call,call,call", "--deals", "6", "--seed", "4",
        "--stack", "10", "--tables", &t, "--out", &calls,
    ]);
    assert!(ok, "{err}");
    let fallback = format!("blueprint:{file}");
    let latency = |agent: &str, tag: &str, extra: &[&str]| -> (serde_json::Value, Vec<String>) {
        let out = dir.join(format!("{tag}.json")).display().to_string();
        let ms = dir.join(format!("{tag}-ms.json")).display().to_string();
        let mut args = vec![
            "table-latency", "run", "--agent", agent, "--fallback", &fallback, "--sets", &calls,
            "--tables", &t, "--deadline-ms", "600000", "--out", &out, "--ms-out", &ms,
        ];
        args.extend_from_slice(extra);
        let (ok, _, err) = search(&args);
        assert!(ok, "{tag}: {err}");
        let report: serde_json::Value =
            serde_json::from_str(&std::fs::read_to_string(&out).unwrap()).unwrap();
        let rows: Vec<serde_json::Value> =
            serde_json::from_str(&std::fs::read_to_string(&ms).unwrap()).unwrap();
        let actions = rows
            .iter()
            .map(|r| {
                assert_eq!(r["source"], "agent", "{tag}: {r}");
                r["action"].as_str().unwrap().to_string()
            })
            .collect();
        (report, actions)
    };
    let (l_s, s_actions) = latency(&s, "l-s", &[]);
    assert_eq!(s_actions.len(), 54, "{l_s}");
    let ids = "arena:call#1,arena:call#2,arena:call#1";
    let (l_0, x_actions) = latency(&frozen, "l-0", &["--x-ids", ids]);
    assert_eq!(x_actions, s_actions);
    let seat = l_0["seats"].as_object().unwrap().values().next().unwrap();
    assert_eq!(seat["frozen"], true, "{seat}");
    assert_eq!(seat["l3"]["x_decisions"], 0, "{seat}");
    assert_eq!(seat["x_ids"], serde_json::json!(ids.split(',').collect::<Vec<_>>()));
    // The book: a learning X at place 0 of three, against two calling bots, 60 deals.
    let book = dir.join("calls.psbook");
    {
        use arena::{Player, View};
        let named = parse(&format!("{file}?iters=40/30/100&adapt=on"));
        let x = search::adapt_host::open_x(
            &named,
            Some(&tables),
            Load::Read,
            &oppmodel::Environment::arena(),
        )
        .unwrap();
        x.set_places(0, &[None, Some("arena:call#1".into()), Some("arena:call#2".into())])
            .unwrap();
        let x = Arc::new(x);
        let mut players: Vec<Box<dyn Player>> = vec![
            search::adapt_host::x_agent("x", Arc::clone(&x)).player(),
            arena::bots::builtin("call").unwrap().player(),
            arena::bots::builtin("call").unwrap().player(),
        ];
        let config = nlhe::Config::new(&[1_000, 1_000, 1_000], 50, 100, 0, 0).unwrap();
        for d in 0..60u64 {
            let mut state = nlhe::State::from_seed(&config, 9_000 + d);
            for (seat, p) in players.iter_mut().enumerate() {
                p.begin_hand(&View::new(&state, seat, d * 7 + seat as u64));
            }
            while let Some(seat) = state.current_player() {
                let view = View::new(&state, seat, d * 7 + seat as u64);
                let a = players[seat].act(&view);
                assert!(view.legal().allows(a), "deal {d}: {a:?}");
                state.apply(a).unwrap();
            }
            for (seat, p) in players.iter_mut().enumerate() {
                p.end_hand(&View::new(&state, seat, d * 7 + seat as u64));
            }
        }
        x.save_book(&book).unwrap();
    }
    let warm = x(&format!("&frozen=1&book={}", book.display()));
    let (l_w, w_actions) = latency(&warm, "l-w", &["--x-ids", ids]);
    assert_eq!(w_actions.len(), 54);
    assert_eq!(l_w["groups"]["all"]["fallbacks"], 0, "{l_w}");
    let seat = l_w["seats"].as_object().unwrap().values().next().unwrap();
    assert_eq!(seat["frozen"], true, "{seat}");
    let mut held: Vec<&str> = seat["ledgers"]
        .as_array()
        .unwrap()
        .iter()
        .map(|e| e["id"].as_str().unwrap())
        .collect();
    held.sort_unstable();
    assert_eq!(held, ["arena:call#1", "arena:call#2"], "{seat}");
    assert!(seat["s"]["decisions"].as_u64().unwrap() > 0, "{seat}");
    // Refused: a learning X; ids for a table of two.
    let (ok, _, err) = search(&[
        "table-latency", "run", "--agent", &learning, "--fallback", &fallback, "--sets", &calls,
        "--tables", &t, "--x-ids", ids, "--out", "/dev/null",
    ]);
    assert!(!ok && err.contains("frozen book"), "{err}");
    let (ok, _, err) = search(&[
        "table-latency", "run", "--agent", &frozen, "--fallback", &fallback, "--sets", &calls,
        "--tables", &t, "--x-ids", "-,arena:call#1", "--out", "/dev/null",
    ]);
    assert!(!ok && err.contains("a table of 3"), "{err}");
    std::fs::remove_dir_all(&dir).ok();
}

#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn the_thinking_step_plays_by_name_and_lbr6_reads_the_arenas_names() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES") else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let tables = PathBuf::from(tables);
    let dir = std::env::temp_dir().join(format!("search-think-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let file = small_table_blueprint(&tables, &dir);
    let options = format!("{}?tables={}&read=never-all-in&map=1", file.display(), tables.display());
    let open = |name: &str| search::agents::agent(name, 0, &nlhe::Rake::NONE).unwrap();
    let base = open(&format!("blueprint:{options}"));
    let arms = [open(&format!("think:{options}&n=5")), base.clone()];
    let play = |threads| {
        let config = arena::SessionConfig { hands: 40, stack: 1000, threads, ..arena::SessionConfig::new(3, 6) };
        arena::play_sessions(&config, &arms, &|_| vec![base.clone(); 2], &|_| {}).unwrap()
    };
    let rows = play(1);
    assert_eq!(rows, play(3));
    assert!(rows.iter().all(|r| r.illegal == [0, 0]));
    assert!(rows.iter().any(|r| r.bb_per_100[0] != r.bb_per_100[1]), "it changed no move");

    let rows = dir.join("rows.csv").display().to_string();
    let read = |spec: &str, more: &[&str]| {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_search"));
        cmd.args(["lbr6", "--against", spec, "--players", "3", "--stack-bb", "10", "--deals", "60", "--seed", "5"]);
        let out = cmd.args(["--threads", "2", "--a6", "off", "--deal-rows", &rows]).args(more).output().unwrap();
        assert!(out.status.success(), "{}", String::from_utf8_lossy(&out.stderr));
        std::fs::read_to_string(&rows).unwrap()
    };
    let old = read(&format!("blueprint:{}?read=never-all-in", file.display()), &["--tables", tables.to_str().unwrap()]);
    assert_eq!(old.lines().count(), 61);
    assert_eq!(old, read(&format!("blueprint:{options}"), &[]));
    assert_eq!(old, read(&format!("blueprint:{options}"), &["--tables", "/nowhere"]));
    std::fs::remove_dir_all(&dir).ok();
}
