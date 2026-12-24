//! The tests' stand-in server by itself, for trying the programs by hand: prints its address and waits.
#[path = "../tests/common/mod.rs"]
mod common;

fn main() {
    println!("{}", common::stand_in(common::Mood::ByHand));
    std::thread::sleep(std::time::Duration::from_secs(3600));
}
