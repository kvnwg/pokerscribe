"""The exam of `four-flopturn` with council, thinking and guess (docs/research/runs/exam/thinker/FOUR.md): its page on made-up rows, who plays what, the one switch, and a machine's start line."""
import copy
import json
import os
import subprocess

import pytest

import tools.exam.tests.made_up as M
import tools.exam.tests.test_thinker_kit as T
import tools.exam.tests.test_thinker_new_file as F

K, N = F.K, F.N
D = T.program("deal_four")
FULL = {"four-flopturn": "49c50ef7d6fd2477ce776522a6539d368da56ae88c7714acff7d048923134d55", "five": "836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f"}
STRONG, WEAK = ("five", "stranger", "second", "bot"), ("formula", "amateur", "learned")
RENTED = {"page": "reading.txt", "raw": "raw.tar.xz", "file": "four-flopturn", "bot": "four-flopturn-council"}


@pytest.fixture
def cfg(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EXAM", "FOUR")
    return {**K.settings(), **dict.fromkeys(K.BESIDE), "br6 in its own tree": {"holds": True, "said": "It wins 1 less than from R+."}, "rented": RENTED}


def exam(cfg, monkeypatch, tmp_path, adds=2.0, best=2.0, old=2.0, lead=1.0, asked=None):
    """The whole page. ``adds``: what thinking adds on the new file, ``best``: to five of `five` in the fresh rows, ``old``: to `five` elsewhere, in its own exam's rows."""
    swap = lambda x: x.replace("five", "four-flopturn").replace("big-tree", "five")
    monkeypatch.setattr(F, "STRONG", STRONG)
    rows = F.rented_rows(strong=lead, se=0.2, weak_se=0.5)
    rows = {k: {**x, "names": [swap(n) for n in x["names"]]} if "names" in x else {"bad": [], "sha256": {"a.bps": FULL["four-flopturn"], "b.bps": FULL["five"]}} for k, x in rows.items()}
    F.packed(rows, tmp_path / "raw.tar.xz")
    (tmp_path / "reading.txt").write_text(F.reading({**cfg, "rented": {"file": "four-flopturn", "bot": "four-flopturn-council"}}, rows).replace("# five", "# four-flopturn"), encoding="utf-8")
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    small = 40 * cfg["session"]
    cfg = {**cfg, "best": {**cfg["best"], "hands": {"strong": {"five": small}, "weak": 0, "alone": {"five": small}}}}
    cfg, got = T.rows(cfg, {"strong": adds, "weak": 0.5, "alone": -adds, "best-five": best, "best-alone-five": -best})
    before = K.settings(os.path.join(T.KIT, "settings-FIVE.json"))
    before, old_got = T.rows(before, {"strong": old, "weak": 0.5, "alone": -old, "rival": 9.0})
    if asked is not None:
        asked.append(({k: x[1] for k, x in got.items()}, {k: x[1] for k, x in old_got.items()}, {k: x for k, x in rows.items() if "names" in x}))
    return N.read(cfg, got, (before, old_got, K.parts(before), []), {})


row = lambda page, of: next(x for x in page.splitlines() if x.startswith(f"| {of} |") or x.startswith(f"| **{of}**")).split("|")
whole = lambda page, of: float(row(page, of)[6].strip("* ").split(" ")[0])


def test_the_sum_takes_fresh_rows_only_where_five_never_sat(cfg, monkeypatch, tmp_path):
    page = exam(cfg, monkeypatch, tmp_path, adds=2.0, best=1.5, old=1.0)
    # The file +1.0. Thinking adds 2.0 to it, 1.5 to five of `five` (fresh rows), 1.0 to `five` elsewhere (its own exam).
    assert abs(whole(page, "five") - 1.5) < 0.02 and all(abs(whole(page, x) - 2.0) < 0.02 for x in ("small (stranger)", "second (stranger)", "bot (stranger)"))
    assert abs(whole(page, "formula") - 0.6) < 0.02
    alone = {x.split(" | ")[0][2:]: float(x.split(" | ")[2].split(" ")[0]) for x in page.splitlines() if x.startswith(("| five | -", "| small | -"))}
    assert abs(alone["five"] + 1.5) < 0.02 and abs(alone["small"] + 2.0) < 0.02
    assert "Today's best is `five` with the council and `D`'s thinking." in page and "Try number 4 of a bot that thinks." in page and "`G`'s thinking" in page
    assert "FIVE's exam were" not in page and "no mend on either side" in page
    said = next(x for x in page.splitlines() if x.startswith("# The exam"))
    assert "BUT NOT TO BE ADOPTED YET: nobody has looked for hidden holes" in said and "it has no mend of its own for very big raises" in said


def test_the_second_program_comes_to_the_same_figures(cfg, monkeypatch, tmp_path):
    """results/FOUR/second.py shares nothing with the kit but the rules."""
    spec = T.importlib.util.spec_from_file_location("second_of_four", os.path.join(T.J.ROOT, "docs/research/runs/exam/thinker/results/FOUR/second.py"))
    second = T.importlib.util.module_from_spec(spec)
    spec.loader.exec_module(second)
    asked = []
    page = exam(cfg, monkeypatch, tmp_path, adds=2.0, best=1.5, old=1.0, asked=asked)
    new, old, rows = asked[0]
    got = second.S.pool(second.cells(new, old, rows), "whole")
    for name, of in (("five", "five"), ("small", "small (stranger)"), ("bot", "bot (stranger)"), ("formula", "formula"), ("learned", "learned"), ("all strong files", "All strong files"), ("all weak tables", "All weak tables")):
        mean, se = (float(x) for x in row(page, of)[6].strip("* ").split(" ± "))
        assert abs(got[name][0] - mean) < 0.006 and abs(got[name][1] / se - 1) < 0.25, (name, got[name], mean, se)
    won = {"strong players": "the strong files", "weaker players": "the weak tables"}
    third = page.split("**3. The whole bot against today's best: yes**")[1].split("**")[0]
    assert second.S.limits(got) == ([w for k, w in won.items() if f"- a clear win against {k}, in both tests" in third], []) and "a clear win" in third
    parts = K.parts(cfg)
    assert second.SESSIONS == {n: p["sessions"] for n, p in parts.items() if p["kind"] != "beside" and "again" not in p}


def test_the_hole_in_the_file_fails_its_line_and_every_other_figure_stands(cfg, monkeypatch, tmp_path):
    """The settings' own figure, as it was read on 28 December 2026: 5.06 more, 5 allowed."""
    held = exam(cfg, monkeypatch, tmp_path)
    looked = K.settings()["br6 in its own tree"]
    assert looked["holds"] is False and "5.06 bb/100 more" in looked["said"] and "THIS LINE FAILS" in looked["said"]
    page = exam({**cfg, "br6 in its own tree": looked}, monkeypatch, tmp_path)
    assert next(x for x in page.splitlines() if x.startswith("# The exam")).endswith("`G`'s thinking: don't adopt")
    assert "**1. The file by itself (the rented exam): NO**" in page and f"- BR6 in the new file's own tree: {looked['said']}" in page
    assert "**2. The thinking by itself, on the new file: yes**" in page and "**3. The whole bot against today's best: yes**" in page
    tables = lambda x: [y for y in x.splitlines() if y.startswith("|")]
    assert tables(page) == tables(held) and len(tables(page)) > 15 and "passes" in next(x for x in held.splitlines() if x.startswith("# The exam"))


def test_no_lead_is_no_win(cfg, monkeypatch, tmp_path):
    page = exam(cfg, monkeypatch, tmp_path, lead=0.0, adds=2.0, best=2.0, old=2.0)
    assert "thinking: don't adopt" in page and "no clear win over today's best" in page


def test_a_table_that_nobody_played_for_today_s_best_stops_the_reading(cfg, monkeypatch, tmp_path):
    parts = K.parts({**cfg, "best": {**cfg["best"], "hands": {"strong": 0, "weak": 0, "alone": 0}}})
    before = K.settings(os.path.join(T.KIT, "settings-FIVE.json"))
    lead_of = {(k, t, i): K.Fig(1.0, 0.1) for k, of in (("strong", cfg["strong"]), ("weak", cfg["weak"]), ("alone", cfg["strong"])) for t in of for i in (1, 2)}
    with pytest.raises(SystemExit, match="five-1: nobody has played what thinking adds"):
        N.pieces(cfg, {}, {"five-1": parts["five-1"]}, (before, {}, K.parts(before)), lead_of)


def test_the_rows_of_before_have_to_be_today_s_best_word_for_word(cfg, monkeypatch):
    before = K.settings(os.path.join(T.KIT, "settings-FIVE.json"))
    before, got = T.rows({**before, "best": {**before["best"], "hands": {"strong": 40 * before["session"], "weak": 0, "alone": 0}}}, {"strong": 2.0, "weak": 0.5, "alone": -2.0})
    monkeypatch.setattr(K, "settings", lambda path=None: before)
    monkeypatch.setattr(K, "load", lambda: got)
    assert N.old_rows(cfg)[3] == [] and os.environ["EXAM"] == "FOUR"
    words = copy.deepcopy(cfg["searchers"])
    words["D"]["search"] += "&unless=odd"
    for other in ({"council": cfg["council"] + "&x=1"}, {"read": "never-all-in"}, {"searchers": words}, {"best": {**cfg["best"], "file": "four-flopturn"}}):
        assert "another bot sat there" in N.old_rows({**cfg, **other})[3][0], other


def test_the_bots_are_the_ones_that_the_plan_names(cfg):
    parts, seeds = K.parts(cfg), {**cfg["practice"], "deals": 1318966}
    arms = lambda name: K.command(cfg, parts[name], 0, 4, seeds, "forks", 4)[4].split(",")
    council, both, same, cut = arms("formula-1")
    D_ = K.words(cfg)["D"]["search"]
    assert "four-flopturn/strategy.bps?tables=" in council and "k200-flopturn&read=never-all-in+near-all-in+tiny-first" in council
    assert both == "both:hands=posterior@river:" + council + "|over:" + D_ + "@blueprint:" + council.split(":", 1)[1].split("&kinds")[0] and (same, cut) == ("same", "cut:" + council)
    assert (cfg["candidate"], cfg["open"]) == ("G", [])      # step X, 28 December 2026: the resting rule stays out (docs/research/runs/adapting/x/result.txt)
    rests = K.command({**cfg, "candidate": "GO"}, parts["formula-1"], 0, 4, seeds, "forks", 4)[4].split(",")
    assert rests[1].replace("&unless=odd", "") == both != rests[1] and [rests[0], *rests[2:]] == [council, same, cut]
    # Today's best is the bot of FIVE's exam to the letter.
    before = K.settings(os.path.join(T.KIT, "settings-FIVE.json"))
    five = K.command(before, K.parts(before)["formula-1"], 0, 4, seeds, "forks", 4)[4].split(",")
    assert arms("best-five-1") == [*five[:2], "same"] == arms("best-alone-five-2")
    assert [n for n in parts if n.startswith("best-")] == ["best-five-1", "best-five-2", "best-alone-five-1", "best-alone-five-2"]
    assert "posterior" not in "".join(arms("best-five-1")) and "patch" not in json.dumps([arms(n) for n in parts])


def test_the_seeds_are_new_and_written_down(cfg):
    known = open(os.path.join(T.J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8").read()
    judging = cfg["judging"]
    assert '"seeds": [1320161, 1320200]' in known and all(f"{n:,}" in known for n in judging["players"])
    last = judging["deals"] + max(p["place"] for p in K.parts(cfg).values())
    assert judging["deals"] == 1320161 and last <= 1320200
    for other in ("", "-D", "-FIVE", "-NEXT"):
        was = json.load(open(os.path.join(T.KIT, f"settings{other}.json")))["judging"]
        assert not set(judging["players"]) & set(was["players"]) and abs(was["deals"] - judging["deals"]) > 40


def test_everything_is_dealt_once_to_machines_that_have_the_files(cfg):
    dealt, parts = json.load(open(D.OUT)), K.parts(cfg)
    assert dealt == json.loads(json.dumps(D.table(cfg)))
    them, seen = {m: set(files) for m, files, _ in D.MACHINES}, {p: {} for p in parts}
    for m in dealt:
        for p, a, b in m["plays"]:
            assert set(K.needs(cfg, parts[p])) <= them[m["machine"]] & set(m["files"])
            for n in range(a, b + 1):
                assert n not in seen[p]
                seen[p][n] = m["n"]
    assert all(sorted(seen[p]) == list(range(parts[p]["sessions"])) for p in parts)
    assert all(seen[p][n] != seen[x["again"]][n] for p, x in parts.items() if "again" in x for n in range(x["sessions"]))
    assert len(dealt) == 12 and max(m["hours"] for m in dealt) <= 12 and sum("bot" in m["files"] for m in dealt) == 2


def test_the_switch_changes_two_lines_and_nothing_else():
    text = open(D.SETTINGS, encoding="utf-8").read()
    for word in ("G", "GO"):
        new = D.closed(text, word)
        cfg = json.loads(new)
        assert cfg["candidate"] == word and cfg["open"] == [] and D.closed(new, word) == new
        other = [(a, b) for a, b in zip(text.splitlines(), new.splitlines()) if a != b]
        assert len(text.splitlines()) == len(new.splitlines()) and all(b.startswith((' "candidate": ', ' "open": ')) for _, b in other)
    for word in ("", "D", "g", "GO&x"):
        with pytest.raises(SystemExit):
            D.closed(text, word)


def test_a_machine_goes_from_nothing_to_pushed_rows(tmp_path):
    """four.sh with a made-up kit: it waits for the word, plays its own parts, tries again what waits for a file, and pushes the rows to its own branch and nowhere else."""
    run = lambda *a, cwd=None, **env: subprocess.run(a, cwd=cwd, env={**os.environ, "HOME": str(tmp_path), "GIT_AUTHOR_NAME": "x", "GIT_AUTHOR_EMAIL": "x@x", "GIT_COMMITTER_NAME": "x", "GIT_COMMITTER_EMAIL": "x@x", **env},
                                                     capture_output=True, text=True, timeout=120)
    main, away, repo, kit = "claude/exam-thinker-1", tmp_path / "away.git", tmp_path / "repo", "docs/research/runs/exam/thinker/kit"
    run("git", "init", "-q", "--bare", str(away))
    run("git", "init", "-q", "-b", main, str(repo))
    run("git", "remote", "add", "origin", str(away), cwd=repo)
    (repo / kit).mkdir(parents=True)
    (repo / kit / "four.sh").write_text(open(os.path.join(T.KIT, "four.sh")).read().replace("sleep 300", "sleep 0").replace("sleep 60", "sleep 1"))
    (repo / kit / "deal_four.py").write_text('import sys\nprint("a-1 0-3\\nb-1 4-7" if sys.argv[1] == "line" else "four-flopturn x\\nbot y")\n')
    (repo / kit / "kit.sh").write_text('KIT=docs/research/runs/exam/thinker/kit\n[ -n "${CARDS:-}" ] && { echo "cards of $CARDS"; exit 0; }\n[ "$PART" = a-1 ] && [ ! -e ~/came ] && { touch ~/came; exit 1; }\n'
                                       'mkdir -p $KIT/rows-FOUR; echo "$PART $SHARE" > $KIT/rows-FOUR/$PART.from-${SHARE%-*}.tar.xz\n')
    save = lambda words: (run("git", "add", "-A", cwd=repo), run("git", "commit", "-q", "--allow-empty", "-m", words, cwd=repo), run("git", "push", "-q", "origin", main, cwd=repo))
    save("first")
    script = str(repo / kit / "four.sh")
    for bad in (("3", "main"), ("", "claude/x"), ("3", main), ("3",)):
        assert run("bash", script, *bad, cwd=repo, INSIDE="1").returncode == 1
    save("FOUR'S EXAM: CLOSED, the word is GO")
    word = run("git", "rev-parse", "HEAD", cwd=repo).stdout.strip()
    save("something later")
    got = run("bash", script, "3", "claude/mine", "inside", cwd=repo, INSIDE="1")
    assert got.returncode == 0 and got.stdout.splitlines()[-1].endswith("MACHINE 3: ALL DONE") and f"plays from {word}" in got.stdout and "not played yet: a-1" in got.stdout, got.stdout + got.stderr
    show = lambda *a: run("git", "--git-dir", str(away), *a).stdout
    assert show("log", "-1", "--format=%s", "claude/mine").strip() == "FOUR'S EXAM, machine 3: ALL DONE, unread"
    assert show("ls-tree", "--name-only", "claude/mine:" + kit + "/rows-FOUR").split() == ["a-1.from-0.tar.xz", "b-1.from-4.tar.xz"]
    assert show("diff", "--name-only", word, "claude/mine").split() == [f"{kit}/rows-FOUR/{x}-1.from-{n}.tar.xz" for x, n in (("a", 0), ("b", 4))]
    assert show("log", "-1", "--format=%s", main).strip() == "something later"
    # The branch goes on somewhere else meanwhile: merged, never overwritten. And a second start plays nothing twice.
    other = tmp_path / "other"
    run("git", "clone", "-q", "-b", "claude/mine", str(away), str(other))
    (other / "note").write_text("x")
    run("git", "add", "-A", cwd=other), run("git", "commit", "-q", "-m", "a note", cwd=other), run("git", "push", "-q", cwd=other)
    again = run("bash", script, "3", "claude/mine", "inside", cwd=repo, INSIDE="1")
    assert again.returncode == 0 and "ALL DONE" in again.stdout and "note" in show("ls-tree", "--name-only", "claude/mine").split(), again.stdout + again.stderr
