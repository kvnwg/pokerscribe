//! `blueprint table-match` with an outside bot at the table. The options are the same; a name
//! in `--strategies` may also be `outside:127.0.0.1:PORT[?search=on]` or `bot:NAME`.

fn main() {
    let flags: Vec<String> = std::env::args().skip(1).collect();
    if let Err(e) = blueprint::table_match::command(&flags, &outside::table_seat) {
        eprintln!("outside-match: {e}");
        std::process::exit(1);
    }
}
