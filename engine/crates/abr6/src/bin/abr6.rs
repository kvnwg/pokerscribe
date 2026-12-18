//! The `abr6` program (`abr6::cli`).

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match abr6::cli::main_with(&args) {
        Ok(out) => println!("{out}"),
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    }
}
