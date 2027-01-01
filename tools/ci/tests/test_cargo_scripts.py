"""Tests of tools/ci/cargo_tests.py and cargo_freshness.py (plain unittest: rust.yml runs them
with the runner's own Python). Not in pytest.ini's folders, so not among the suite's tests."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cargo_freshness as F  # noqa: E402
import cargo_tests as T  # noqa: E402

FAKE = """#!{python}
import os, sys
if "--list" in sys.argv:
    print("a: test\\nb::c: test\\nslow: test\\nspeed: benchmark\\n\\n3 tests, 1 benchmark")
    sys.exit()
print("running 3 tests")
{body}
"""
OK = "print('test result: ok. 2 passed; 0 failed; 1 ignored; 0 measured; 0 filtered out; finished in 0.00s')"


class Programs(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def go(self, *bodies, jobs=2, keys=None):
        programs = []
        for k, body in enumerate(bodies):
            path = os.path.join(self.dir.name, f"p{k}")
            with open(path, "w") as f:
                f.write(FAKE.format(python=sys.executable, body=body))
            os.chmod(path, 0o755)
            programs.append(T.Program(*(keys[k] if keys else ("crate", f"p{k}")), [path], self.dir.name))
        with contextlib.redirect_stdout(io.StringIO()) as said:
            T.run_all(programs, jobs)
        return programs, said.getvalue()

    def test_a_good_program_passes_and_every_program_runs(self):
        programs, _ = self.go(*[OK] * 7)
        self.assertEqual([(p.problem, p.listed, p.passed, p.ignored) for p in programs], [(None, 3, 2, 1)] * 7)

    def test_whatever_goes_wrong_is_told(self):
        for body, problem in [
                (OK + "\nsys.exit(101)", "code 101"),
                (OK + "\nsys.stdout.flush(); os.kill(os.getpid(), 9)", "code -9"),
                ("pass", "no summary"),
                (OK.replace("2 passed", "1 passed"), "3 tests listed, 1 passed and 1 ignored"),
                (OK.replace("0 failed", "1 failed"), "isn't ok"),
                (OK.replace("ok.", "FAILED."), "isn't ok")]:
            programs, said = self.go(OK, body, OK)
            self.assertIn(problem, programs[1].problem)
            self.assertIn("::error::crate p1", said)
            self.assertIsNone(programs[0].problem or programs[2].problem)

    def test_a_program_that_cannot_start_is_told(self):
        p = T.Program("crate", "gone", [os.path.join(self.dir.name, "gone")], self.dir.name)
        T.run(p)
        self.assertIn("it didn't run", p.problem)

    def test_the_ones_that_measure_time_run_by_themselves_at_the_end(self):
        log = os.path.join(self.dir.name, "log")
        body = (f"import time\nlog = open({log!r}, 'ab', buffering=0)\nlog.write(b'+')\ntime.sleep(0.3)\n"
                f"log.write(b'-')\n{OK}")
        alone = sorted(T.ALONE)[:2]
        programs, _ = self.go(*[body] * 6, jobs=4, keys=[alone[0], alone[1]] + [("c", str(k)) for k in range(4)])
        self.assertEqual([p.problem for p in programs], [None] * 6)
        with open(log) as f:
            said = f.read()
        self.assertEqual(said[-4:], "+-+-")
        self.assertIn("++", said[:8])

    def test_cargo_s_messages(self):
        def artifact(kind, name, test, exe="/x", wanted=True):
            return json.dumps({"reason": "compiler-artifact", "manifest_path": "/e/crates/cfr/Cargo.toml",
                               "target": {"kind": [kind], "name": name, "test": wanted},
                               "profile": {"test": test}, "executable": exe})
        text = "\n".join([artifact("lib", "cfr", False, None), artifact("lib", "cfr", True),
                          artifact("bin", "run", False), artifact("bin", "run", True),
                          artifact("cdylib", "py", True, wanted=False),
                          artifact("example", "e", False), artifact("test", "kuhn2", True),
                          json.dumps({"reason": "build-finished", "success": True})])
        self.assertEqual([(p.key, p.folder) for p in T.built(text)],
                         [(("cfr", n), "/e/crates/cfr") for n in ("lib cfr", "bin run", "kuhn2")])

    def test_the_parts_are_everything_and_share_nothing(self):
        def package(name, *targets):
            return {"name": name, "manifest_path": f"/e/crates/{name}/Cargo.toml",
                    "targets": [{"kind": [k], "name": n, "test": k not in ("example", "bench") or n == "tested"}
                                for k, n in targets]}
        metadata = {"packages": [
            package("search", ("lib", "search"), ("bin", "search"), ("test", "adapt"), ("test", "rake"),
                    ("test", "newest"), ("example", "e")),
            package("cfr", ("lib", "cfr"), ("example", "tested"), ("test", "rake"), ("test", "kuhn2"), ("bench", "b")),
            package("council", ("test", "strategy"), ("test", "both_have")), package("exam", ("test", "both_have")),
            package("py", ("cdylib", "pokerscribe_engine")), package("new", ("lib", "new"), ("test", "new")),
            package("play", ("test", "as_the_exam"))]}
        parts = [T.known(metadata, part) for part in range(1, T.PARTS + 1)]
        everything = T.known(metadata, None)
        self.assertEqual(parts[0], [("search", "adapt"), ("council", "strategy")])
        self.assertEqual(parts[1], [("search", "newest")])
        self.assertEqual(parts[2], [("council", "both_have"), ("exam", "both_have")])
        self.assertEqual(parts[4], [("search", "rake"), ("cfr", "rake"), ("new", "new")])
        self.assertEqual(parts[5], [("play", "as_the_exam")])
        self.assertEqual(T.selection(1, parts[0]), ["--test", "adapt", "--test", "strategy"])
        self.assertEqual(T.selection(4, parts[3]), ["--lib", "--bins", "--example", "tested", "--test", "kuhn2"])
        self.assertEqual(T.selection(None, everything), [])
        self.assertEqual(sorted(sum(parts, [])), sorted(everything))
        self.assertEqual(len(everything), 16)

    def test_every_program_of_the_engine_is_in_exactly_one_part(self):
        said = subprocess.run([T.CARGO, "metadata", "--locked", "--no-deps", "--format-version=1"], cwd=T.ENGINE,
                              stdout=subprocess.PIPE, check=True).stdout
        metadata = json.loads(said)
        parts = [T.known(metadata, part) for part in range(1, T.PARTS + 1)]
        self.assertEqual(sorted(sum(parts, [])), sorted(T.known(metadata, None)))
        # Cargo picks by name: a name must not be asked for in two parts, or both would run it.
        files = [{name for _, name in part if " " not in name} for part in parts]
        self.assertEqual(sum(map(len, files)), len(set().union(*files)))
        self.assertTrue(all(parts))

    def test_the_workflow_runs_every_part(self):
        with open(os.path.join(os.path.dirname(T.ENGINE), ".github", "workflows", "rust.yml"), encoding="utf-8") as f:
            workflow = f.read()
        self.assertIn(f"        part: {list(range(1, T.PARTS + 1))}\n", workflow)
        self.assertIn(f"part ${{{{ matrix.part }}}} of {T.PARTS}\n", workflow)

    def test_the_longest_come_first_and_none_is_lost(self):
        programs = [T.Program(*key, [], "") for key in [("z", "z"), T.LONGEST[1], T.LONGEST[0]]]
        self.assertEqual([p.key for p in T.order(programs)], [T.LONGEST[0], T.LONGEST[1], ("z", "z")])


class Freshness(unittest.TestCase):
    def test_only_files_with_the_same_content_are_dated_back(self):
        with tempfile.TemporaryDirectory() as root:
            def git(*args):
                subprocess.run(["git", "-C", root, "-c", "user.name=x", "-c", "user.email=x@example.com", *args],
                               check=True, stdout=subprocess.DEVNULL)

            def write(path, text):
                with open(os.path.join(root, path), "w") as f:
                    f.write(text)

            def old(path):
                return os.path.getmtime(os.path.join(root, path)) == F.OLD

            os.makedirs(os.path.join(root, "engine", "target"))
            write(".gitignore", "target/\n")
            for name in ("same", "changed", "dirty_then", "dirty_now"):
                write(f"engine/{name}.rs", name)
            git("init", "-q")
            git("add", "-A")
            git("commit", "-qm", "one")
            self.assertEqual(F.restore(root), (0, None))  # no note yet: nothing touched
            self.assertFalse(old("engine/same.rs"))
            write("engine/dirty_then.rs", "not what git has")
            F.save(root)
            git("checkout", "-q", "engine/dirty_then.rs")
            write("engine/changed.rs", "another")
            write("engine/new.rs", "new")
            git("add", "-A")
            git("commit", "-qm", "two")
            write("engine/dirty_now.rs", "not what git has")
            same, new = F.restore(root)
            self.assertEqual(new, ["engine/changed.rs", "engine/dirty_then.rs", "engine/new.rs"])
            self.assertEqual([n for n in ("same", "changed", "dirty_then", "dirty_now", "new")
                              if old(f"engine/{n}.rs")], ["same"])
            self.assertEqual(same, 2)  # and .gitignore


if __name__ == "__main__":
    unittest.main()
