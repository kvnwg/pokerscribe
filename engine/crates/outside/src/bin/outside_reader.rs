//! Our reader of the outside bot's file (`outside::plcp`), checked against the bot's server.
//!
//! `outside-reader check AT FILE?tables=DIR menu|any|server [DEALS] [SEED] [THREADS]`: fails unless every answer
//! is the server's, to the last digit it sends, and every move the one it plays.
//!
//! `outside-reader speed FILE?tables=DIR [SITUATIONS] [SEED]`: how long one question takes on one thread, by street
//! (`outside::plcp::speed`). No server.

use std::process::ExitCode;
use std::sync::Arc;

use outside::plcp::check::{hands, Style};
use outside::plcp::reader::Reader;

fn number(args: &[String], i: usize, usual: u64) -> Result<u64, String> {
    args.get(i).map_or(Ok(usual), |x| {
        x.parse().map_err(|_| format!("{x:?} is not a number"))
    })
}

fn run(args: &[String]) -> Result<bool, String> {
    let usage = "outside-reader check 127.0.0.1:PORT FILE?tables=DIR menu|any|server [DEALS] [SEED] [THREADS]";
    match args.first().map(String::as_str) {
        Some("check") if args.len() >= 4 => {
            let style = match args[3].as_str() {
                "menu" => Style::Menu,
                "any" => Style::Any,
                "server" => Style::Server,
                _ => return Err(usage.into()),
            };
            let reader = Arc::new(Reader::named(&args[2])?);
            let (deals, seed) = (number(args, 4, 1000)?, number(args, 5, 1)?);
            let threads = number(args, 6, 0)? as usize;
            let done = hands(&args[1], reader, style, deals, seed, threads)?;
            println!("{}", done.to_json());
            Ok(done.all_the_same())
        }
        Some("speed") if args.len() >= 2 => {
            let reader = Reader::named(&args[1])?;
            let (n, seed) = (number(args, 2, 1000)?, number(args, 3, 1)?);
            println!(
                "{}",
                outside::plcp::speed::measure(&reader, n as usize, seed)
            );
            Ok(true)
        }
        _ => Err(usage.into()),
    }
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match run(&args) {
        Ok(true) => ExitCode::SUCCESS,
        Ok(false) => ExitCode::FAILURE,
        Err(e) => {
            eprintln!("outside-reader: {e}");
            ExitCode::from(2)
        }
    }
}
