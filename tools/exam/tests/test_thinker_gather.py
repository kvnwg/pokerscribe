"""The rows of an exam from every branch in one folder (docs/research/runs/exam/thinker/gather.py), on made-up branches."""
import io
import json
import os
import tarfile

import pytest

import tools.exam.tests.test_thinker_kit as T

spec = T.importlib.util.spec_from_file_location("thinker_gather", os.path.join(os.path.dirname(T.KIT), "gather.py"))
G = T.importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)


def packed(numbers, seconds):
    """An archive with these sessions."""
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:xz") as f:
        for name, text in (("x.json", json.dumps({"commit": "c" * 40, "settings": "s" * 16, "engine": "e" * 40})), ("x.0-4.jsonl", "\n".join(json.dumps({"number": n, "seconds": seconds}) for n in numbers))):
            info = tarfile.TarInfo(name)
            info.size = len(text)
            f.addfile(info, io.BytesIO(text.encode()))
    return out.getvalue()


def test_what_two_machines_packed_under_one_name_is_kept_twice_and_a_copy_once(monkeypatch, tmp_path, capsys):
    late, helper, half = packed(range(0, 60), 9.0), packed(range(0, 96), 1.0), packed(range(96, 250), 1.0)
    branches = {"origin/late": {"rows-D/copies-2.from-0.tar.xz": late}, "origin/helper": {"rows-D-piece-3/copies-2.from-0.tar.xz": helper, "rows-D-practice/copies-2.from-0.tar.xz": b"practice"},
                "origin/other": {"rows-D/copies-2.from-96.tar.xz": half, "rows/copies-2.from-0.tar.xz": b"another exam's", "kit.py": b""}, "origin/merged": {"rows-D/copies-2.from-96.tar.xz": half}}

    def git(*what):
        if what[0] == "for-each-ref":
            return "\n".join(branches).encode()
        if what[0] == "ls-tree":
            return "\n".join(f"{G.KIT}/{n}" for n in branches[what[4]]).encode()
        branch, path = what[1].split(":")
        return branches[branch][path[len(G.KIT) + 1:]]
    monkeypatch.setattr(G, "git", git)
    monkeypatch.setenv("EXAM", "D")
    G.gather(str(tmp_path / "rows"), "D")
    kept = {n: (tmp_path / "rows" / n).read_bytes() for n in os.listdir(tmp_path / "rows")}
    assert kept == {"copies-2.from-0.tar.xz": late, "copies-2.from-0-1.tar.xz": helper, "copies-2.from-96.tar.xz": half}
    # kit.py finds both under the part's name.
    assert {n.split(".from-")[0] for n in kept} == {"copies-2"}
    capsys.readouterr()
    G.count(str(tmp_path / "rows"), "D")
    said = capsys.readouterr().out
    assert "The last page still lacks" in said
    assert "copies-2         whole" in said and "bot-1            missing 0-249\n" in said and "tiny             missing 0-333   (the first page doesn't need it)" in said and "The first page still lacks" in said
    with pytest.raises(SystemExit, match="isn't empty"):
        G.gather(str(tmp_path / "rows"), "D")
    # C's rows lie in rows/, without a letter, and are counted by C's own settings.
    G.gather(str(tmp_path / "of-C"), "C")
    assert {n: (tmp_path / "of-C" / n).read_bytes() for n in os.listdir(tmp_path / "of-C")} == {"copies-2.from-0.tar.xz": b"another exam's"}
    (tmp_path / "of-C" / "copies-2.from-0.tar.xz").write_bytes(packed(range(167), 1.0))
    capsys.readouterr()
    G.count(str(tmp_path / "of-C"), "C")
    assert "copies-2         whole" in capsys.readouterr().out
