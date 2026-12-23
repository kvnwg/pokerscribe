"""Makes the stored spots of the port test with the audit's program ($0)::

    python3 docs/research/runs/council/prototype/spots.py WORK

WORK gets a copy of ``x24`` that stands on a small formula strategy instead of a strategy file
(``engine/crates/council/tests/common/toy.rs``) and writes down the hands its council plays. The
council's own code isn't touched: ``x24.patched.rs`` differs from the audit's file in the lines
below and nowhere else. A line of the output is one hand::

    ARM SEED HAND BUTTON MOVES

ARM is ``core`` (no notes, no gate) or ``full``. MOVES are everybody's, in order: f, k (check), c, or rN
(a raise to N); a ``*`` after one of seat 0's says that it isn't the move the strategy itself makes."""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
X24 = os.path.join(ROOT, "docs/research/runs/audit_2026_12_23/programs/x24")
POPS = os.path.join(ROOT, "docs/research/runs/audit_2026_12_23/programs/pops")

SHIM = '''
#[path = "TOY"]
mod toy;
/// A strategy file, or the formula if the file is called "toy".
struct TableBlueprint<T>(Option<blueprint::TableBlueprint<T>>);
impl TableBlueprint<Arc<blueprint::Buckets>> {
    fn open(f: &Path, k: Option<&Path>, l: blueprint::Load) -> std::io::Result<Self> {
        if f == Path::new("toy") { return Ok(TableBlueprint(None)); }
        blueprint::TableBlueprint::open(f, k, l).map(|b| TableBlueprint(Some(b)))
    }
    fn with_read_rules(self, r: blueprint::ReadRules) -> Self { TableBlueprint(self.0.map(|b| b.with_read_rules(r))) }
    fn action_probs_uncounted(&self, p: &PublicState<'_>, h: [Card; 2], o: &mut ActionProbs) {
        match &self.0 { Some(b) => b.action_probs_uncounted(p, h, o), None => toy::Toy.chances(p, h, o) }
    }
    fn action_prob_for_range(&self, p: &PublicState<'_>, a: Action, h: &[[Card; 2]], o: &mut [f64]) {
        match &self.0 { Some(b) => b.action_prob_for_range(p, a, h, o), None => toy::Toy.action_prob_for_range(p, a, h, o) }
    }
}
static HANDS: std::sync::Mutex<Vec<String>> = std::sync::Mutex::new(Vec::new());
'''

# (the audit's text, ours); each must be there exactly once
CHANGES = [
    ("use blueprint::TableBlueprint;\n", ""),
    ("const BB: u32 = 100;\n", SHIM + "const BB: u32 = 100;\n"),
    # whether each of our moves is another than the file's
    ("    let mut odds = vec![[0f64; N]; ms.len()];\n", "    let mut odds = vec![[0f64; N]; ms.len()];\n    let mut other: Vec<bool> = vec![];\n"),
    ("            if a != home {\n                seen.exploited += 1;\n                let mut truth",
     "            other.push(a != home);\n            if a != home {\n                seen.exploited += 1;\n                let mut truth"),
    ("    let _ = session;\n    seen.rollouts += counts.rollouts;\n", '''    let _ = session;
    seen.rollouts += counts.rollouts;
    let mut other = other.into_iter();
    let moves: Vec<String> = s.history().iter().map(|m| {
        let star = if m.seat == 0 && other.next().unwrap() { "*" } else { "" };
        match m.action { Action::Fold => format!("f{star}"), Action::Check => format!("k{star}"), Action::Call => format!("c{star}"), Action::RaiseTo(x) => format!("r{x}{star}") }
    }).collect();
    let arm = if rule.blind && rule.open { "core" } else { "full" };
    HANDS.lock().unwrap().push(format!("{arm} {seed} {h} {} {}", h % N, moves.join(" ")));
'''),
    ('if args.iter().any(|x| x == "--council") { council_mode(&args, &t); return; }',
     'if args.iter().any(|x| x == "--council") { council_mode(&args, &t); for l in HANDS.lock().unwrap().iter() { eprintln!("{l}"); } return; }'),
]


def patched(toy: str) -> str:
    with open(os.path.join(X24, "src/main.rs")) as f:
        text = f.read()
    for old, new in CHANGES:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new.replace("TOY", toy))
    return text


def build(work: str) -> str:
    os.makedirs(os.path.join(work, "src"), exist_ok=True)
    with open(os.path.join(work, "src/main.rs"), "w") as f:
        f.write(patched(os.path.join(ROOT, "engine/crates/council/tests/common/toy.rs")))
    with open(os.path.join(X24, "Cargo.toml")) as f:
        toml = f.read().replace("../../../../../../engine", os.path.join(ROOT, "engine"))
    with open(os.path.join(work, "Cargo.toml"), "w") as f:
        f.write(toml)
    with open(os.path.join(X24, "Cargo.lock")) as f, open(os.path.join(work, "Cargo.lock"), "w") as g:
        g.write(f.read())
    subprocess.run(["cargo", "build", "--release"], cwd=work, check=True)
    return os.path.join(work, "target/release/x24")


def play(x24: str, file: str, tables: str, table: str, arms: str, seed: int, session: int, secs: float,
         threads: int, more=()) -> list:
    """The hands one table played."""
    cmd = [x24, "--council", "yes", "--bp", file, "--tables", tables, "--threads", str(threads),
           "--library", f"{POPS}/small-even.bin,{POPS}/big-even.bin", "--netlib", f"{POPS}/doubles-big-even2.bin",
           "--table", table, "--arms", arms, "--seed", str(seed), "--session", str(session), "--secs", str(secs), *more]
    out = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return [x for x in out.stderr.splitlines() if x.startswith(("core ", "full "))]


def main() -> None:
    work = os.path.abspath(sys.argv[1])
    x24 = build(work)
    print("built", x24)


if __name__ == "__main__":
    main()
