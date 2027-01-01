"""Everything `cargo test --release` runs, with the test programs side by side
(.github/workflows/rust.yml).

    python3 tools/ci/cargo_tests.py [--part 1|2|3|4|5|6] [--jobs 3] [--report times.json]

`cargo test` builds the test programs, then runs one after another. This has cargo build the same
programs (`cargo test --release --locked --no-run`, the release profile untouched), then runs
several at once: the longest first, then the ones that measure time, each by itself. The
documentation's tests run through cargo (`cargo test --doc`) among the others.

GitHub runs it in six parts, each on a machine of its own, since the tests keep every core busy.
Building is as much work as testing: every program is linked with the whole engine optimized into
it, about 15 seconds of one core each. Cargo chooses tests by name alone, whatever their crate, so
a file's name decides (`place`):

    1  the longest files, those in HEAVY: four of the search crate's and one of the council's
    2  the search crate's others
    3  the council's others and the exam's
    4  every crate's unit tests, the documentation's, the cfr crate's files, and the examples
    5  every other file, and every name that several crates have
    6  the play crate's as_the_exam alone: the table of the app, held move by move against the exam's bots

So a new crate or file is in some part by itself: the search crate's in 2, a new crate's in 4 and 5.

Minutes of the parts on 26 December 2026, with nothing cached: 14.9, 10.6, 11.9, 13.7 and 16.6. Most of
4 and 5 is building, which the cache shortens. Part 1 can't be shorter than its longest file (adapt, 7 to
12 minutes). The same tests on a slow machine take 1.6 times as long as on a fast one. More parts would
hardly help: GitHub gives the project 20 machines at once, and one pull request takes 11 to 13 of them.
On 1 January 2027 part 5 took 48 and 49 of its 50 minutes: 39 of them were as_the_exam (89 minutes of
processor time) with the other 123 programs beside it. So it got part 6 to itself.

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

PARTS = 6                   # as many as rust.yml's matrix has; a test compares the two
UNITS = 4                   # the part with the unit tests, the documentation's tests and the examples

# Part 1's files.
HEAVY = {("search", "adapt"), ("search", "agent"), ("search", "hidden_info"), ("search", "preflop"),
         ("council", "strategy")}
# Part 6's.
OWN = {("play", "as_the_exam")}

# Started first, the longest first, so none is left running by itself at the end. Only the order
# depends on this list: a program that isn't on it runs too.
LONGEST = [
    ("search", "adapt"), ("council", "strategy"), ("search", "agent"), ("search", "preflop"),
    ("search", "hidden_info"), ("council", "paper"), ("exam", "reads"), ("exam", "forks"),
    ("council", "second"), ("exam", "holes"), ("council", "pays"), ("council", "people"),
    ("search", "both"), ("search", "six_preflop"), ("search", "table_leaf"), ("search", "valuedata"),
    ("search", "phase9"), ("search", "quality"), ("search", "multi_resolve"), ("search", "multi_turn"),
    ("search", "l3_hooks"), ("search", "multi_focus"), ("search", "six"),
    ("cfr", "batched"), ("cfr", "kuhn2"), ("cfr", "every_hand"), ("subgame", "lib subgame"),
    ("abstract_game", "lib abstract_game"),
    ("search", "mapped"), ("blueprint", "shared_limps"), ("abstract_game", "push_fold"),
    ("play", "as_the_exam"), ("bank", "errors"), ("bank", "bucket"), ("bank", "menu"),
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


def place(kind, name, crates):
    """The part of a test program, by its name and the crates that have a test file of that name."""
    if kind != "test":
        return UNITS
    if HEAVY & {(crate, name) for crate in crates}:
        return 1
    if OWN & {(crate, name) for crate in crates}:
        return 6
    if crates == {"search"}:
        return 2
    if crates <= {"council", "exam"}:
        return 3
    return UNITS if crates == {"cfr"} else 5


def known(metadata, part):
    """The test programs cargo knows (`cargo metadata`) that belong to this part (None: all). An
    example is one only if its Cargo.toml says `test = true`."""
    crates = {}
    for p in metadata["packages"]:
        for t in p["targets"]:
            if t["kind"] == ["test"]:
                crates.setdefault(t["name"], set()).add(p["name"])
    keys = []
    for p in metadata["packages"]:
        for t in p["targets"]:
            kind = "lib" if set(t["kind"]) & LIBRARY else t["kind"][0]
            if not t["test"] or kind not in ("lib", "bin", "test", "example"):
                continue
            if part in (None, place(kind, t["name"], crates.get(t["name"]))):
                keys.append((os.path.basename(os.path.dirname(p["manifest_path"])),
                             t["name"] if kind == "test" else f"{kind} {t['name']}"))
    return keys


def selection(part, keys):
    """The arguments that have cargo build this part's programs, `keys`, and no others."""
    if part is None:
        return []
    out = ["--lib", "--bins"] if part == UNITS else []
    for name in sorted({name for _, name in keys}):
        kind, _, rest = name.rpartition(" ")
        if kind in ("", "example"):
            out += [f"--{kind or 'test'}", rest]
    return out


def build(part, keys):
    """Has cargo build this part's test programs; its messages. One part builds the examples too, as
    `cargo test` does, to see that they compile."""
    p = subprocess.run([CARGO, "test", "--release", "--locked", "--no-run", "--message-format=json-render-diagnostics",
                        *selection(part, keys)], cwd=ENGINE, stdout=subprocess.PIPE, text=True)
    if p.returncode == 0 and part == UNITS:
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
    ap.add_argument("--part", type=int, choices=range(1, PARTS + 1), help="one of the parts (default: everything)")
    ap.add_argument("--jobs", type=int, default=3, help="programs side by side (each runs its tests on every core)")
    ap.add_argument("--report", help="write each program's times and counts here (JSON)")
    a = ap.parse_args()

    started = time.time()
    metadata = json.loads(subprocess.run([CARGO, "metadata", "--locked", "--no-deps", "--format-version=1"],
                                         cwd=ENGINE, stdout=subprocess.PIPE, check=True).stdout)
    expected = known(metadata, a.part)
    everything = known(metadata, None)
    lost = (ALONE | set(LONGEST) | HEAVY | OWN) - set(everything)
    if lost:  # a renamed program would otherwise quietly lose its place, ALONE's above all
        sys.exit(f"No such test program, correct the lists in tools/ci/cargo_tests.py: {sorted(lost)}")
    programs = built(build(a.part, expected))
    if sorted(p.key for p in programs) != sorted(expected):
        sys.exit("cargo didn't build the test programs it knows: "
                 f"{sorted({p.key for p in programs} ^ set(expected)) or 'one of them twice'}")
    built_s = time.time() - started
    print(f"Built {len(programs)} test programs in {built_s:.0f} s.", flush=True)

    if a.part in (None, UNITS):
        programs.append(Program(*DOC, [CARGO, "test", "--release", "--locked", "--doc"], ENGINE))
    programs = order(programs)
    run_all(programs, a.jobs)

    failed = [p for p in programs if p.problem]
    print("\nThe longest:")
    for p in sorted(programs, key=lambda p: -p.seconds)[:15]:
        print(f"  {p.seconds:6.1f} s  {p.cpu:6.1f} s of processor time  {' '.join(p.key)}")
    print(f"\nBuild {built_s:.0f} s, tests {time.time() - started - built_s:.0f} s. {len(programs)} programs"
          f"{', the doc tests among them' if a.part in (None, UNITS) else ''}: {sum(p.passed for p in programs)} passed, {sum(p.ignored for p in programs)} ignored.")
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
