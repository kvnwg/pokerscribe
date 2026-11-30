//! `valuenet`: a value network file from the command line.
//!
//! ```text
//! valuenet info FILE                                   the header, as JSON
//! valuenet forward --net FILE --inputs X.npy --out Y.npy [--threads T]
//! valuenet random --kind flop_end|turn|river --hidden 64,64 --seed S --out FILE
//! ```
//!
//! `forward` runs the network as it is, with the zero-sum layer, on rows already in the
//! standard naming (`X`: float32, rows x 2,705) and writes the outputs (float32, rows x
//! 2,652). `tools/valuenet` checks it against PyTorch's forward pass. `random` writes a
//! network with made-up weights (`Net::random`), as `search netfile` does.

use std::collections::HashMap;
use std::path::Path;

use valuenet::{npy, Net, INPUTS, OUTPUTS};

fn options(args: &[String]) -> HashMap<String, String> {
    let mut opts = HashMap::new();
    let mut i = 0;
    while i < args.len() {
        let key = args[i]
            .strip_prefix("--")
            .unwrap_or_else(|| fail(&format!("unexpected argument {}", args[i])));
        let value = args
            .get(i + 1)
            .unwrap_or_else(|| fail(&format!("--{key} needs a value")));
        opts.insert(key.to_string(), value.clone());
        i += 2;
    }
    opts
}

fn fail(msg: &str) -> ! {
    eprintln!("valuenet: {msg}");
    std::process::exit(2)
}

fn need<'a>(opts: &'a HashMap<String, String>, key: &str) -> &'a str {
    opts.get(key)
        .map(String::as_str)
        .unwrap_or_else(|| fail(&format!("--{key} is needed")))
}

fn load(path: &str) -> Net {
    Net::load(Path::new(path)).unwrap_or_else(|e| fail(&e.to_string()))
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("info") if args.len() == 2 => {
            let net = load(&args[1]);
            let mut v = serde_json::to_value(&net.header).unwrap();
            v["parameters"] = net.parameters().into();
            println!("{v}");
        }
        Some("forward") => {
            let opts = options(&args[1..]);
            for key in opts.keys() {
                if !["net", "inputs", "out", "threads"].contains(&key.as_str()) {
                    fail(&format!("unknown option --{key}"));
                }
            }
            if let Some(t) = opts.get("threads") {
                let n: usize = t.parse().unwrap_or_else(|_| fail("--threads takes a number"));
                rayon::ThreadPoolBuilder::new().num_threads(n).build_global().unwrap();
            }
            let net = load(need(&opts, "net"));
            let inputs = need(&opts, "inputs");
            let (rows, cols, x) =
                npy::read::<f32>(Path::new(inputs)).unwrap_or_else(|e| fail(&e.to_string()));
            if cols != INPUTS {
                fail(&format!("{inputs}: {cols} columns, a network takes {INPUTS}"));
            }
            let y = net.forward(&x, rows);
            npy::write(Path::new(need(&opts, "out")), rows, OUTPUTS, &y)
                .unwrap_or_else(|e| fail(&e.to_string()));
        }
        Some("random") => {
            let opts = options(&args[1..]);
            let kind = valuenet::Kind::named(need(&opts, "kind"))
                .unwrap_or_else(|| fail("--kind flop_end, turn or river"));
            let hidden: Vec<usize> = need(&opts, "hidden")
                .split(',')
                .map(|h| h.trim().parse().unwrap_or_else(|_| fail("--hidden: widths like 64,64")))
                .collect();
            let seed: u64 = need(&opts, "seed").parse().unwrap_or_else(|_| fail("--seed takes a number"));
            Net::random(kind, &hidden, seed)
                .save(Path::new(need(&opts, "out")))
                .unwrap_or_else(|e| fail(&e.to_string()));
        }
        _ => fail("usage: valuenet info FILE | forward --net FILE --inputs X.npy --out Y.npy [--threads T] | random --kind K --hidden W --seed S --out FILE"),
    }
}
