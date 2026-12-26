//! The exam's tools. `exam tables` prints how often the weak players of each table fold, call
//! and raise, beside real people. `exam play` plays one table for the test job. `exam learn`,
//! `exam score` and `exam people` make and check the learned players. See README.md.

fn main() -> Result<(), String> {
    exam::cli::main_with(std::env::args().skip(1))
}
