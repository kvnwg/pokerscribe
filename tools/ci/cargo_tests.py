"""Everything `cargo test --release` runs, with the test programs side by side
(.github/workflows/rust.yml).

    python3 tools/ci/cargo_tests.py [--part 1|2|3] [--jobs 3] [--report times.json]

`cargo test` builds the test programs, then runs one after another. This has cargo build the same
programs (`cargo test --release --locked --no-run`, the release profile untouched), then runs
several at once: the longest first, then the ones that measure time, each by itself. The
documentation's tests run through cargo (`cargo test --doc`) among the others.

GitHub runs it in three parts, each on a machine of its own, since the tests keep every core busy.
The search crate's tests are two thirds of the work, and cargo chooses tests by name alone, whatever
their crate. Part 1 is every tests/NAME.rs named in HEAVY, part 2 every other one whose name the
search crate has, and part 1 also has the remaining names of the cfr crate. Part 3 is everything
else, so a new crate or file that isn't in the first two is in part 3.

It can't look green with a test missing. The programs built are compared with the ones cargo knows.
Each program is first asked for its list of tests; a program that fails, dies, or doesn't account
for every test on its list fails the run. All the others still run, so one push shows every failure.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time

ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "engine")
CARGO = os.environ.get("CARGO", "cargo")
DOC = ("cargo", "doc tests")
LIBRARY = {"lib", "rlib", "cdylib", "proc-macro"}

# Programs with a test that measures time: nothing runs beside them.
ALONE = {
    ("arena", "latency"),         # the guard's deadlines, to the millisecond
    ("cfr", "sigterm"),           # a signal sent while it works
    ("search", "multi_limit"),    # the solver's clock guard
    ("search", "latency"),        # the search agent behind the guard
    ("subgame", "answer_keys"),   # the river's p95
}

# Part 1's files of the search crate.
HEAVY = {"adapt", "agent", "hidden_info", "preflop"}

# Started first, the longest first, so none is left running by itself at the end. Only the order
# depends on this list: a program that isn't on it runs too.
LONGEST = [
    ("search", "adapt"), ("search", "agent"), ("search", "preflop"), ("search", "hidden_info"),
    ("search", "six_preflop"), ("search", "phase9"), ("search", "valuedata"), ("search", "l3_hooks"),
    ("search", "mapped"), ("abstract_game", "push_fold"), ("search", "multi_focus"), ("cfr", "kuhn2"),
    ("subgame", "lib subgame"), ("bank", "errors"), ("cfr", "batched"), ("search", "six"),
    ("abstract_game", "lib abstract_game"), ("search", "multi_turn"), ("bank", "bucket"),
    ("lbr6", "decision_rows"), ("search", "table_pot"), ("bank", "menu"),
]

SUMMARY = re.compile(r"^test result: (\w+)\. (\d+) passed; (\d+) failed; (\d+) ignored; "
                     r"(\d+) measured; (\d+) filtered out", re.M)


class Program:
    """One test program: which it is, where it runs, and what came of it."""

    def __init__(self, crate, name, command, folder):
        self.key = (crate, name)
        self.command, self.folder = command, folder
        self.listed = self.passed = self.ignored = 0
        self.seconds = self.cpu = 0.0
        self.output = ""
        self.problem = None


def built(messages):
    """The test programs in cargo's build messages (one JSON object a line)."""
    programs = []
    for line in messages.splitlines():
        if not line.startswith("{"):
            continue
        m = json.loads(line)
        if m.get("reason") != "compiler-artifact" or not m.get("executable") or not m["profile"]["test"]:
            continue
        if not m["target"]["test"]:  # `test = false` (the Python bindings): --lib builds it all the same
            continue
        folder = os.path.dirname(m["manifest_path"])
        kind, name = m["target"]["kind"][0], m["target"]["name"]
        kind = "lib" if set(m["target"]["kind"]) & LIBRARY else kind
        # an integration test by its file's name; a library's or a program's own tests by both
        programs.append(Program(os.path.basename(folder), name if kind == "test" else f"{kind} {name}",
                                [m["executable"]], folder))
    return programs


def known(metadata, part):
    """The test programs cargo knows (`cargo metadata`) that belong to this part (None: all). An
    example is one only if its Cargo.toml says `test = true`."""
    search, cfr = ({t["name"] for p in metadata["packages"] if p["name"] == crate
                    for t in p["targets"] if t["kind"] == ["test"]} for crate in ("search", "cfr"))
    keys = []
    for p in metadata["packages"]:
        for t in p["targets"]:
            kind = "lib" if set(t["kind"]) & LIBRARY else t["kind"][0]
            if not t["test"] or kind not in ("lib", "bin", "test", "example"):
                continue
            name = t["name"] if kind == "test" else None
            place = 1 if name in HEAVY else 2 if name in search else 1 if name in cfr else 3
            if part in (None, place):
                keys.append((os.path.basename(os.path.dirname(p["manifest_path"])),
                             t["name"] if kind == "test" else f"{kind} {t['name']}"))
    return keys


def selection(part, keys):
    """The arguments that have cargo build this part's programs, `keys`, and no others."""
    if part is None:
        return []
    out = ["--lib", "--bins"] if part == 3 else []
    for name in sorted({name for _, name in keys}):
        kind, _, rest = name.rpartition(" ")
        if kind in ("", "example"):
            out += [f"--{kind or 'test'}", rest]
    return out


def build(part, keys):
    """Has cargo build this part's test programs; its messages. The examples are built too, as
    `cargo test` does, to see that they compile."""
    p = subprocess.run([CARGO, "test", "--release", "--locked", "--no-run", "--message-format=json-render-diagnostics",
                        *selection(part, keys)], cwd=ENGINE, stdout=subprocess.PIPE, text=True)
    if p.returncode == 0 and part == 3:
        p.returncode = subprocess.run([CARGO, "build", "--release", "--locked", "--examples"], cwd=ENGINE).returncode
    if p.returncode != 0:
        sys.exit("The tests didn't build.")
    return p.stdout


def count_listed(text):
    """How many tests a program names when asked (`--list`), ignored ones included."""
    return sum(line.endswith(": test") for line in text.splitlines())


def judge(program, code):
    """Reads the program's own summary: the reason it isn't good, or None."""
    found = SUMMARY.findall(program.output)
    program.passed = sum(int(f[1]) for f in found)
    program.ignored = sum(int(f[3]) for f in found)
    if code != 0:
        return f"it ended with code {code}"
    if not found:
        return "it printed no summary"
    if any(f[0] != "ok" or f[2] != "0" for f in found):
        return "its summary isn't ok"
    if program.key != DOC and program.passed + program.ignored != program.listed:
        return f"{program.listed} tests listed, {program.passed} passed and {program.ignored} ignored"
    return None


def environment(program):
    env = dict(os.environ)
    if program.key != DOC:  # what cargo itself sets for a test program
        env["CARGO_MANIFEST_DIR"] = program.folder
    return env


def run(program):
    started = time.time()
    try:
        if program.key != DOC:
            asked = subprocess.run(program.command + ["--list"], cwd=program.folder, env=environment(program),
                                   stdout=subprocess.PIPE, text=True, check=True)
            program.listed = count_listed(asked.stdout)
        p = subprocess.Popen(program.command, cwd=program.folder, env=environment(program), stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        with p.stdout:
            program.output = p.stdout.read().decode("utf-8", "replace")
        _, status, used = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(status)
        program.cpu = used.ru_utime + used.ru_stime
        program.problem = judge(program, p.returncode)
    except Exception as e:  # a program that can't be started is a failure like another
        program.problem = f"it didn't run: {e!r}"
    program.seconds = time.time() - started


def tell(program, lock):
    with lock:
        name = " ".join(program.key)
        word = "FAILED" if program.problem else "ok"
        title = (f"{word}  {name}: {program.passed} passed, {program.ignored} ignored, "
                 f"{program.seconds:.1f} s ({program.cpu:.1f} s of processor time)")
        if program.problem:  # in the open, not folded away
            print(f"{title}\n{program.output}\n::error::{name}: {program.problem}", flush=True)
        else:
            print(f"::group::{title}\n{program.output}\n::endgroup::", flush=True)


def run_all(programs, jobs):
    """`jobs` at a time, in the order given, then the ALONE ones one by one."""
    waiting = [p for p in programs if p.key not in ALONE]
    lock = threading.Lock()

    def worker():
        while True:
            with lock:
                if not waiting:
                    return
                p = waiting.pop(0)
            run(p)
            tell(p, lock)

    threads = [threading.Thread(target=worker) for _ in range(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for p in programs:
        if p.key in ALONE:
            run(p)
            tell(p, lock)


def order(programs):
    place = {key: k for k, key in enumerate(LONGEST)}
    return sorted(programs, key=lambda p: place.get(p.key, len(place)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", type=int, choices=(1, 2, 3), help="one of the three parts (default: everything)")
    ap.add_argument("--jobs", type=int, default=3, help="programs side by side (each runs its tests on every core)")
    ap.add_argument("--report", help="write each program's times and counts here (JSON)")
    a = ap.parse_args()

    started = time.time()
    metadata = json.loads(subprocess.run([CARGO, "metadata", "--locked", "--no-deps", "--format-version=1"],
                                         cwd=ENGINE, stdout=subprocess.PIPE, check=True).stdout)
    expected = known(metadata, a.part)
    everything = known(metadata, None)
    lost = (ALONE | set(LONGEST) | {("search", name) for name in HEAVY}) - set(everything)
    if lost:  # a renamed program would otherwise quietly lose its place, ALONE's above all
        sys.exit(f"No such test program, correct the lists in tools/ci/cargo_tests.py: {sorted(lost)}")
    programs = built(build(a.part, expected))
    if sorted(p.key for p in programs) != sorted(expected):
        sys.exit("cargo didn't build the test programs it knows: "
                 f"{sorted({p.key for p in programs} ^ set(expected)) or 'one of them twice'}")
    built_s = time.time() - started
    print(f"Built {len(programs)} test programs in {built_s:.0f} s.", flush=True)

    if a.part in (None, 3):
        programs.append(Program(*DOC, [CARGO, "test", "--release", "--locked", "--doc"], ENGINE))
    programs = order(programs)
    run_all(programs, a.jobs)

    failed = [p for p in programs if p.problem]
    print("\nThe longest:")
    for p in sorted(programs, key=lambda p: -p.seconds)[:15]:
        print(f"  {p.seconds:6.1f} s  {p.cpu:6.1f} s of processor time  {' '.join(p.key)}")
    print(f"\nBuild {built_s:.0f} s, tests {time.time() - started - built_s:.0f} s. {len(programs)} programs"
          f"{', the doc tests among them' if a.part in (None, 3) else ''}: {sum(p.passed for p in programs)} passed, {sum(p.ignored for p in programs)} ignored.")
    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            json.dump([{"program": " ".join(p.key), "seconds": round(p.seconds, 2), "cpu": round(p.cpu, 2),
                        "listed": p.listed, "passed": p.passed, "ignored": p.ignored, "problem": p.problem}
                       for p in programs], f, indent=1)
    for p in failed:
        print(f"FAILED  {' '.join(p.key)}: {p.problem}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
