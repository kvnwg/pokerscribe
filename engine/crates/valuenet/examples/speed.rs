//! The forward pass's speed at the plan's three sizes (S 4 x 512, M 6 x 1,024, L 6 x 1,536)
//! and batches of 1, 20 and 960, on made-up weights (speed doesn't depend on them).
//!
//! cargo run --release -p valuenet --example speed [-- --threads N]

use std::time::Instant;

use valuenet::{Kind, Net, INPUTS};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if let Some(i) = args.iter().position(|a| a == "--threads") {
        let n: usize = args[i + 1].parse().expect("--threads N");
        rayon::ThreadPoolBuilder::new().num_threads(n).build_global().unwrap();
    }
    println!("threads: {}", rayon::current_num_threads());
    for (name, hidden) in [("S", vec![512; 4]), ("M", vec![1024; 6]), ("L", vec![1536; 6])] {
        let net = Net::random(Kind::FlopEnd, &hidden, 1);
        for rows in [1usize, 20, 960] {
            let x: Vec<f32> = (0..rows * INPUTS).map(|i| ((i * 7919) % 1000) as f32 / 1e5).collect();
            net.forward(&x, rows);
            let (mut n, t0) = (0, Instant::now());
            while t0.elapsed().as_secs_f64() < 1.5 {
                std::hint::black_box(net.forward(&x, rows));
                n += 1;
            }
            let dt = t0.elapsed().as_secs_f64() / n as f64;
            println!(
                "{name} ({:.1}M parameters), batch {rows}: {:.2} ms a batch, {:.0} GFLOPS",
                net.parameters() as f64 / 1e6,
                dt * 1e3,
                2.0 * net.parameters() as f64 * rows as f64 / dt / 1e9
            );
        }
    }
}
