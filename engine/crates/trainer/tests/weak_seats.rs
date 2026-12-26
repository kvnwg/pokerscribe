//! The rented machine's program with weak seats, from its command line, on a small game of six with built card tables.

use std::path::{Path, PathBuf};
use std::process::{Command, Output};

use serde_json::{json, Value};

fn lines(text: &[u8]) -> Vec<Value> {
    String::from_utf8_lossy(text).lines().map(|l| serde_json::from_str(l).unwrap()).collect()
}

fn why(out: &Output) -> String {
    assert!(!out.status.success(), "{out:?}");
    String::from_utf8_lossy(&out.stderr).into_owned()
}

struct Lab {
    tables: PathBuf,
    base: PathBuf,
}

impl Lab {
    fn spec(&self, threads: usize, weak: &Value) -> Value {
        let mut training = json!({"seed": 5, "threads": threads, "compact_scale": 100.0, "regret_floor": -3.1e6, "linear": [100, 1000],
                                  "pruning": null, "dense": {}, "every_hand": true, "hands_per_deal": 128});
        if !weak.is_null() {
            training["weak_seats"] = weak.clone();
        }
        json!({"players": 6, "stack_bb": 100, "menu": "six-test", "abstraction": self.tables, "training": training})
    }

    fn train(&self, name: &str, weak: &Value, until: u64) -> Output {
        let (config, dir) = (self.base.join("config.json"), self.base.join(name));
        std::fs::create_dir_all(&dir).unwrap();
        let c = json!({"spec": self.spec(1, weak), "until": until, "every_minutes": 5.0, "huge_pages": false,
                       "sharing": {"patient": true, "merge_every": 64}, "written_first": true});
        std::fs::write(&config, c.to_string()).unwrap();
        let mut c = Command::new(env!("CARGO_BIN_EXE_trainer"));
        c.arg("--config").arg(&config).arg("--checkpoint-dir").arg(&dir);
        if dir.join("checkpoint.ckpt").exists() {
            c.arg("--resume");
        }
        c.output().unwrap()
    }

    /// What the file plays, without its clock.
    fn fingerprint(&self, name: &str) -> String {
        let out = Command::new(env!("CARGO_BIN_EXE_trainer")).arg("info").arg(self.base.join(name).join("strategy.bps")).output().unwrap();
        let info: Value = serde_json::from_slice(&out.stdout).unwrap();
        info["fingerprint"].as_str().unwrap().to_string()
    }
}

/// One thread. A run with weak seats differs from one without, says so in its first line and in its log, and goes on after a
/// stop as if it had never stopped. With other weak seats, or none, it doesn't go on, also on a new machine that has only the
/// checkpoint and the log. On 64 threads with copies of their own no update is lost.
#[test]
#[ignore = "needs built tables: set BLUEPRINT_TABLES to their directory"]
fn a_run_keeps_its_weak_seats() {
    let Some(tables) = std::env::var_os("BLUEPRINT_TABLES").map(PathBuf::from) else {
        eprintln!("BLUEPRINT_TABLES is not set: nothing to check");
        return;
    };
    let base = Path::new(env!("CARGO_TARGET_TMPDIR")).join("weak-seats");
    let _ = std::fs::remove_dir_all(&base);
    let lab = Lab { tables: std::fs::canonicalize(tables).unwrap(), base };
    let weak = json!({"chance": 0.1, "kinds": "GTDR", "people": 7});
    let ok = |name: &str, weak: &Value, until| {
        let out = lab.train(name, weak, until);
        assert!(out.status.success(), "{name}: {out:?}");
        let first = &lines(&out.stdout)[0];
        assert_eq!(first.get("weak_seats").unwrap_or(&Value::Null), weak, "{first}");
    };
    ok("without", &Value::Null, 3_000);
    ok("whole", &weak, 3_000);
    ok("stopped", &weak, 1_100);
    let run = lab.base.join("stopped");
    for new_machine in [false, true] {
        for other in [Value::Null, json!({"chance": 0.2, "kinds": "GTDR", "people": 7}), json!({"chance": 0.1, "kinds": "GR", "people": 7}), json!({"chance": 0.1, "kinds": "GTDR", "people": 8})] {
            if new_machine {
                let _ = std::fs::remove_file(run.join("spec.json"));
            }
            let why = why(&lab.train("stopped", &other, 3_000));
            assert!(why.contains(if new_machine { "keeps its trembling hand and its weak seats" } else { "holds another run" }), "{why}");
        }
    }
    let _ = std::fs::remove_file(run.join("spec.json"));
    ok("stopped", &weak, 3_000);
    let log = lines(&std::fs::read(run.join("log.jsonl")).unwrap());
    assert!(log.len() >= 2 && log.iter().all(|x| x["weak_seats"] == weak), "{log:?}");
    assert_eq!(lab.fingerprint("whole"), lab.fingerprint("stopped"));
    assert_ne!(lab.fingerprint("whole"), lab.fingerprint("without"));
    for (bad, word) in [(json!({"chance": 0.1, "kinds": "GX", "people": 7}), "X: a kind is"), (json!({"chance": 0, "kinds": "G", "people": 7}), "nobody is weak")] {
        let why = why(&lab.train(&word[..1], &bad, 1_000));
        assert!(why.contains(word), "{why}");
    }

    let mut spec = lab.spec(4, &Value::Null);
    spec["training"]["linear"] = Value::Null;
    let leg = |name: &str, weak: &Value| json!({"name": name, "threads": 64, "patient": true, "merge_every": 7, "weak_seats": weak, "pieces": [1.0]});
    let plan = json!({"spec": spec, "starts": [{"name": "count", "written_first": true, "count_updates": true, "legs": [leg("weak", &weak), leg("none", &Value::Null)]}]});
    let file = lab.base.join("plan.json");
    std::fs::write(&file, plan.to_string()).unwrap();
    let out = Command::new(env!("CARGO_BIN_EXE_trainer")).arg("speeds").arg("--plan").arg(&file).output().unwrap();
    assert!(out.status.success(), "{out:?}");
    let got = lines(&out.stdout);
    let speeds: Vec<_> = got.iter().filter(|x| x["event"] == "speed").map(|x| x.get("weak_seats").unwrap_or(&Value::Null)).collect();
    assert_eq!(speeds, [&weak, &Value::Null]);
    let updates = got.last().unwrap();
    assert!(updates["added"]["strategies"].as_u64().unwrap() > 0);
    assert_eq!(updates["lost"]["regrets"], 0, "{updates}");
    assert!(updates["lost"]["strategies"].as_f64().unwrap().abs() < 0.5, "{updates}");
}
