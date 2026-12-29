"""The line that brings our best bot to the owner's Mac (docs/PLAY_OUR_BEST_BOT.md, step 3), as it stands on the page:
in a made-up home folder, against the stand-in for the storage. A person will do it again when something went wrong."""
import os
import re
import shutil
import subprocess
import sys

import pytest

from tools.cloud.tests.helpers import FAKE_GCLOUD

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BOT = bytes(range(256)) * 40
SHELLS = [s for s in ("bash", "zsh") if shutil.which(s)]  # a Mac's Terminal has zsh


def the_line() -> str:
    with open(os.path.join(ROOT, "docs", "PLAY_OUR_BEST_BOT.md"), encoding="utf-8") as f:
        found = re.findall(r"^cd ~/pokerscribe && .*small-one-tree-817750000\.bps.*$", f.read(), re.M)
    assert len(found) == 1
    return found[0]


class Mac:
    def __init__(self, folder):
        self.home, self.store, self.programs = folder / "home", folder / "store", folder / "programs"
        self.bot = self.home / "bots" / "five"
        groups = self.home / "abstraction" / "k200"
        settings = self.home / ".config" / "pokerscribe" / "cloud-one-tree-1.env"
        for x in (groups, settings.parent, self.programs):
            x.mkdir(parents=True)
        for x in ("flop", "turn", "river"):
            (groups / f"{x}.abs").write_text(x)
        (self.home / "pokerscribe").symlink_to(ROOT)
        with open(os.path.join(ROOT, "docs/research/runs/next_tree/one_tree/cloud-one-tree-1.env.example"), encoding="utf-8") as f:
            text = f.read()
        for key, value in (("PROJECT", "lab-project"), ("BUCKET", "lab-bucket"), ("SERVICE_ACCOUNT", "lab@lab-project.iam.gserviceaccount.com")):
            text, n = re.subn(rf"(?m)^{key}=.*$", f"{key}={value}", text)
            assert n == 1
        settings.write_text(text)
        there = self.store / "lab-bucket" / "runs" / "one-tree-1" / "artifacts" / "small-one-tree-817750000.bps"
        there.parent.mkdir(parents=True)
        there.write_bytes(BOT)
        self.gcloud(f'exec "{sys.executable}" "{FAKE_GCLOUD}" "$@"')

    def gcloud(self, does):
        for name, text in (("gcloud", does), ("python3", f'exec "{sys.executable}" "$@"')):
            (self.programs / name).write_text(f"#!/bin/sh\n{text}\n")
            (self.programs / name).chmod(0o755)

    def fetched(self) -> int:
        calls = self.store / "calls.log"
        return len(re.findall(r"(?m)^storage cp ", calls.read_text())) if calls.exists() else 0

    def does_it(self, shell) -> bool:
        env = dict(os.environ, HOME=str(self.home), FAKE_GCS_ROOT=str(self.store),
                   PATH=f"{self.programs}{os.pathsep}{os.environ['PATH']}")
        done = subprocess.run([shell, "-c", the_line()], env=env, capture_output=True, text=True, timeout=120)
        good = done.stdout.rstrip().endswith("The bot is there.")
        assert good == (done.returncode == 0), done.stdout + done.stderr
        return good

    def has_it(self):
        assert (self.bot / "strategy.bps").read_bytes() == BOT
        assert sorted(x.name for x in self.bot.iterdir()) == ["strategy.bps", "tables"]
        assert {x.name: x.read_text() for x in (self.bot / "tables").iterdir()} == {f"{x}.abs": x for x in ("flop", "turn", "river")}


@pytest.fixture(params=SHELLS)
def mac(request, tmp_path):
    x = Mac(tmp_path)
    x.shell = request.param
    return x


def test_a_second_time_it_fetches_nothing(mac):
    assert mac.does_it(mac.shell) and mac.fetched() == 1
    mac.has_it()
    (mac.bot / "tables" / "river.abs").write_text("ri")  # a copy that was cut off
    assert mac.does_it(mac.shell) and mac.fetched() == 1
    mac.has_it()


def test_after_a_download_that_was_cut_off(mac):
    whole = (mac.programs / "gcloud").read_text().split("\n", 1)[1]
    # it writes a part, then the connection is gone
    mac.gcloud(f'case "$2" in cp) for x; do :; done; printf part > "$x/small-one-tree-817750000.bps"; echo "connection lost" >&2; exit 1;; esac\n{whole}')
    assert not mac.does_it(mac.shell)
    assert not (mac.bot / "strategy.bps").exists()
    mac.gcloud(whole)
    # and what the last one leaves behind when the Terminal is closed in the middle of it
    (mac.bot / ".download").mkdir()
    (mac.bot / ".download" / "small-one-tree-817750000.bps").write_text("part")
    assert mac.does_it(mac.shell)
    mac.has_it()


def test_closed_between_the_download_and_the_new_name(mac):
    mac.bot.mkdir(parents=True)
    (mac.bot / "small-one-tree-817750000.bps").write_bytes(BOT)
    assert mac.does_it(mac.shell) and mac.fetched() == 0
    mac.has_it()
