//! `lbr6` with an outside bot to attack: a name in `--against` or `--play` may also be
//! `outside:127.0.0.1:PORT[-LAST_PORT][?suits=on]` (`outside::strategy`), or its file read by us,
//! `plcp:FILE?tables=DIR` (`outside::plcp`). At the end one line on the
//! error output says what the bot was asked. It fails if an answer couldn't be used.
//!
//! `outside-lbr6 check AT DEALS SEED [THREADS]`: does an attacker read what the bot's seat plays?

use std::process::ExitCode;
use std::sync::Mutex;

use outside::strategy::{check, opponent};

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().is_some_and(|a| a == "check") {
        let number = |i: usize, usual| args.get(i).map_or(Some(usual), |x| x.parse::<u64>().ok());
        let (Some(at), Some(deals), Some(seed), Some(threads)) =
            (args.get(1), number(2, 1000), number(3, 1), number(4, 0))
        else {
            eprintln!(
                "outside-lbr6 check 127.0.0.1:PORT[-LAST_PORT][?suits=on] [DEALS] [SEED] [THREADS]"
            );
            return ExitCode::from(2);
        };
        return match check(at, deals, seed, threads as usize) {
            Ok(line) => {
                println!("{line}");
                ExitCode::from(u8::from(line["exactly_the_same"] != line["decisions"]))
            }
            Err(e) => {
                eprintln!("outside-lbr6: {e}");
                ExitCode::FAILURE
            }
        };
    }
    let made = Mutex::default();
    let done = lbr6::cli::main_with(args, &|ask| {
        opponent(ask.spec, &made).or_else(|| outside::plcp::reader::opponent(ask.spec))
    });
    let mut unusable = 0;
    for bot in made.into_inner().expect("not poisoned") {
        let counts = bot.counts();
        let counts = counts.lock().expect("the counts");
        eprintln!("{}", counts.to_json());
        unusable += counts.refused + counts.bad_answers;
    }
    if unusable > 0 {
        eprintln!(
            "outside-lbr6: {unusable} answers couldn't be used, so this reading doesn't count"
        );
        return ExitCode::FAILURE;
    }
    done
}
