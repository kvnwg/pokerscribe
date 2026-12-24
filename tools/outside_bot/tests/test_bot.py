"""The outside bot's start: what is downloaded, and that nothing of it runs unless it is locked up."""
import io
import json
import os
import subprocess
import sys
import tarfile

import pytest

from tools.outside_bot import bot as B

HERE = os.path.dirname(os.path.abspath(__file__))


# --- the cage, for real ------------------------------------------------------------------------------

def lock(case):
    if not sys.platform.startswith("linux"):
        pytest.skip("the outside bot runs on Linux only")
    cmd = [sys.executable, os.path.join(HERE, "lock.py"), case]
    if os.geteuid() != 0:
        cmd = ["sudo", "-n", *cmd]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    *said, ended = p.stdout.strip().splitlines()
    assert ended == "ended with the cage"
    return "\n".join(said)


def test_a_cage_reaches_nothing_and_reads_nothing_of_ours():
    assert lock("locked") == "locked"


@pytest.mark.parametrize("case, why", [
    ("network", ["the metadata address can be reached", "the machine's loopback can be reached", "its networks are"]),
    ("loopback-server", ["the metadata address can be reached"]),
    ("files", ["ours/strategy.bps can be read"]),
    ("writable", ["/code can be written"]),
    ("processes", []),
])
def test_the_check_fails_when_a_wall_is_missing(case, why):
    said = lock(case)
    assert "not started" in said and all(w in said for w in why)


GOOD = {"reached": [], "read": [], "wrote": [], "ids": [str(B.NOBODY)], "rights": ["0"] * 5, "no_new_rights": "1",
        "networks": ["lo"], "first_process": "sleep"}


class NoCage:
    folders = [("x", "/code", False)]

    def __init__(self, *_):
        self.asked = []

    def inside(self, cmd, env=None, **_):
        return ["in the cage", *map(str, cmd)]

    def beside(self, cmd):
        return ["beside", *map(str, cmd)]

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass


@pytest.mark.parametrize("found, why", [
    ({"reached": ["the store"]}, "the store can be reached"), ({"reached": ["the internet"]}, "the internet can be reached"),
    ({"read": ["/root"]}, "/root can be read"), ({"wrote": ["/usr"]}, "/usr can be written"),
    ({"ids": ["0"]}, "it runs as"), ({"rights": ["0", "0", "1", "0", "0"]}, "has rights"),
    ({"no_new_rights": "0"}, "has rights"), ({"networks": ["lo", "eth0"]}, "its networks"),
    ({"first_process": "systemd"}, "sees the machine's processes")])
def test_each_finding_alone_stops_it(tmp_path, found, why):
    assert B.check(NoCage(), [str(tmp_path)], lambda *a, **k: json.dumps(GOOD))["files_tried"] == 1
    with pytest.raises(B.Refused, match=why):
        B.check(NoCage(), [str(tmp_path)], lambda *a, **k: json.dumps({**GOOD, **found}))


def test_a_check_that_looks_for_nothing_or_breaks_is_no_check(tmp_path):
    good = lambda *a, **k: json.dumps(GOOD)     # noqa: E731
    with pytest.raises(B.Refused, match="nothing to look for"):
        B.check(NoCage(), [], good)
    with pytest.raises(B.Refused, match="nothing to look for"):
        B.check(NoCage(), [str(tmp_path / "gone")], good)

    def breaks(*a, **k):
        raise B.Failed("no such program")
    for run in (breaks, lambda *a, **k: "not JSON"):
        with pytest.raises(B.Refused, match="could not be made"):
            B.check(NoCage(), [str(tmp_path)], run)


@pytest.mark.parametrize("step", ["build", "start"])
def test_nothing_of_theirs_runs_after_a_failed_check(tmp_path, monkeypatch, step):
    monkeypatch.setattr(B, "Cage", NoCage)
    monkeypatch.setattr(B.os, "chown", lambda *a, **k: None)
    monkeypatch.setattr(B.subprocess, "Popen", lambda *a, **k: pytest.fail("a server was started"))
    ran = []

    def run(name, cmd, **_):
        ran.append(name)
        return json.dumps({**GOOD, "reached": ["the metadata address"]}) if name == "check" else "/rust"
    bot = B.Bot(str(tmp_path / "bot"), run, cargo="/x/cargo", secret=[str(tmp_path)])
    with pytest.raises(B.Refused, match="the metadata address can be reached"):
        bot.build() if step == "build" else bot.start([8391])
    assert ran[-1] == "check" and "build-outside-bot" not in ran


# --- the downloads -------------------------------------------------------------------------------------

def run(name, cmd, *, cwd=None, env=None, limit=60):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True,
                       text=True, timeout=limit)
    if p.returncode:
        raise B.Failed(p.stderr)
    return p.stdout


def tar_of(path, members):
    with tarfile.open(path, "w:gz") as t:
        for name, kind, data in members:
            m = tarfile.TarInfo(name)
            m.type, m.size, m.mode = kind, len(data) if kind == tarfile.REGTYPE else 0, 0o644
            m.linkname = data.decode() if kind == tarfile.SYMTYPE else ""
            t.addfile(m, io.BytesIO(data))
    return str(path)


def pins(tmp_path):
    """A small bot: its weights in two parts, its cards in a tar, its source."""
    parts = [bytes(range(256)) * 40, b"the end"]
    for i, data in enumerate(parts):
        (tmp_path / f"w{i}").write_bytes(data)
    cards = tar_of(tmp_path / "cards", [("buckets-200/a", tarfile.REGTYPE, b"a")])
    source = tar_of(tmp_path / "source", [("top/Cargo.toml", tarfile.REGTYPE, b"[x]")])
    return b"".join(parts), {
        "source": {"url": f"file://{source}", "tree": B.tree_of({"Cargo.toml": (False, b"[x]")})},
        "weights": {"file": "w.plcp", "bytes": 10247, "sha256": B.hashlib.sha256(b"".join(parts)).hexdigest(),
                    "parts": [[f"file://{tmp_path}/w{i}", len(d)] for i, d in enumerate(parts)]},
        "cards": {"file": "c.tar", "folder": "buckets-200", "sha256": B.sha256_of(cards),
                  "parts": [[f"file://{cards}", os.path.getsize(cards)]]}}


def test_the_weights_come_in_pieces_and_a_piece_is_tried_again(tmp_path, monkeypatch):
    whole, pinned = pins(tmp_path)
    monkeypatch.setattr(B, "PIECE", 1000)
    monkeypatch.setattr(B.time, "sleep", lambda s: None)
    tried = []

    def flaky(name, cmd, **k):
        tried.append(name)
        if name == "download-weights-3" and tried.count(name) == 1:
            raise B.Failed("the connection broke")
        return run(name, cmd, **k)
    bot = B.Bot(str(tmp_path / "bot"), flaky, cargo="cargo", secret=["/"], pinned=pinned)
    bot.fetch_weights()
    with open(bot.path("weights", "w.plcp"), "rb") as f:
        assert f.read() == whole
    assert tried.count("download-weights-3") == 2 and len([t for t in tried if "weights" in t]) == 13
    assert os.path.isfile(bot.path("cards", "buckets-200", "a"))
    tried.clear()
    bot.fetch_weights()
    assert tried == []      # here and checked


@pytest.mark.parametrize("what", ["weights", "cards", "source"])
def test_another_checksum_stops_it(tmp_path, what):
    _, pinned = pins(tmp_path)
    pinned[what]["tree" if what == "source" else "sha256"] = "0" * 64
    bot = B.Bot(str(tmp_path / "bot"), run, cargo="/does/not/run", secret=["/"], pinned=pinned)
    with pytest.raises(B.Refused, match="another checksum"):
        bot.fetch_source() if what == "source" else bot.fetch_weights()
    assert not os.path.exists(bot.path("code")) and not os.path.exists(bot.path("w.plcp" if what == "weights" else "c.tar"))


def test_cargo_finds_its_compiler_where_rust_is_not_on_the_path(tmp_path, monkeypatch):
    # The rented machine (24 Dec 2026): the job stopped at "could not execute process `rustc -vV`".
    rust = tmp_path / "rust" / "bin"
    rust.mkdir(parents=True)
    for name, does in (("cargo", "rustc -vV"), ("rustc", "echo rustc 1.97.0")):
        (rust / name).write_text(f"#!/bin/sh\nexec {does}\n")
        (rust / name).chmod(0o755)
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    said = {}
    bot = B.Bot(str(tmp_path / "bot"), lambda name, cmd, **k: said.setdefault(name, run(name, cmd, **k)),
                cargo=str(rust / "cargo"), secret=["/"], env={"CARGO_HOME": str(tmp_path / "rust")},
                pinned=pins(tmp_path)[1])
    bot.fetch_source()
    assert said["download-packages"] == "rustc 1.97.0\n"


@pytest.mark.parametrize("member", [("top/x", tarfile.SYMTYPE, b"/etc/shadow"), ("top/../../x", tarfile.REGTYPE, b"x"),
                                    ("/top/x", tarfile.REGTYPE, b"x"), ("x", tarfile.REGTYPE, b"x")])
def test_a_tar_can_only_hold_plain_files(tmp_path, member):
    with pytest.raises(B.Refused, match="not a plain file"):
        B.read_tar(tar_of(tmp_path / "t", [member]), 1)


def test_a_checksum_of_a_folder_sees_names_contents_and_programs():
    files = {"a": (False, b"1"), "b": (False, b"2")}
    others = [{"a": (False, b"1")}, {"a": (False, b"2"), "b": (False, b"1")}, {**files, "a": (True, b"1")}]
    assert len({B.tree_of(x) for x in (files, *others)}) == 4


def test_the_pins_are_the_readmes():
    with open(os.path.join(HERE, *[".."] * 3, "docs/research/runs/outside_bot/README.md"), encoding="utf-8") as f:
        readme = f.read()
    assert B.COMMIT in readme and B.PINNED["weights"]["sha256"] in readme
    assert B.WEIGHTS.rsplit("/", 1)[1] in readme
    assert sum(n for _, n in B.PINNED["weights"]["parts"]) == B.PINNED["weights"]["bytes"]
