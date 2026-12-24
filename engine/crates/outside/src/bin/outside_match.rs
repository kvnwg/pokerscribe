//! `blueprint table-match` with an outside bot at the table. The options are the same; a name
//! in `--strategies` may also be `outside:127.0.0.1:PORT[?search=on]` or `bot:NAME`.
//! The line also has `by_street` (`outside::streets`).

fn main() {
    let flags: Vec<String> = std::env::args().skip(1).collect();
    if let Err(e) = outside::command(&flags) {
        eprintln!("outside-match: {e}");
        std::process::exit(1);
    }
}
