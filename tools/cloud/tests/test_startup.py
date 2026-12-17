"""vm/startup.sh, run for real in a sandbox: every path under a temporary root, a folder for the
metadata server, the fake gcloud for the bucket, and stubs for systemctl, apt-get and cargo
that write down how they were called."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile

from tools.cloud import control

from .helpers import FAKE_GCLOUD, make_settings

STARTUP = control.STARTUP_SCRIPT


def stub(path, body):
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(0o755)


class Sandbox:
    def __init__(self, tmp_path, s, machine="root"):
        self.tmp = tmp_path
        self.s = s
        self.root = tmp_path / machine
        self.gcs = tmp_path / "gcs"
        self.meta = tmp_path / "meta"
        self.bin = tmp_path / "bin"
        for d in (self.gcs, self.meta, self.bin):
            d.mkdir(exist_ok=True)
        stub(self.bin / "gcloud", f'exec "{sys.executable}" "{FAKE_GCLOUD}" "$@"\n')
        stub(self.bin / "systemctl", f'echo "$@" >> "{tmp_path}/systemctl.log"\n')
        stub(self.bin / "apt-get", f'echo "$@" >> "{tmp_path}/apt.log"\n')
        stub(self.bin / "cargo", f'''echo "$PWD $@" >> "{tmp_path}/cargo.log"
bin=""
while [ $# -gt 0 ]; do
  if [ "$1" = "--bin" ]; then bin="$2"; fi
  shift
done
mkdir -p target/release
printf '#!/bin/sh\\necho built trainer\\n' > "target/release/$bin"
chmod +x "target/release/$bin"
''')
        self.bucket = self.gcs / "test-bucket" / "runs" / s.RUN_NAME

    def publish(self, version=None):
        """Build the bundle and put it where launch would: the bucket and the metadata."""
        folder = self.tmp / "bundle-src"
        if folder.exists():
            shutil.rmtree(folder)
        m = control.build_bundle(self.s, str(folder))
        dest = self.bucket / "bundle"
        dest.mkdir(parents=True, exist_ok=True)
        for f in m["files"] + ["manifest.json"]:
            (dest / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / f, dest / f)
        (self.meta / "pscloud-store").write_text(self.s.store_url)
        (self.meta / "pscloud-bundle-version").write_text(version or m["version"])
        return m

    def run(self):
        env = dict(os.environ, PSCLOUD_ROOT=str(self.root),
                   PSCLOUD_METADATA_URL=f"file://{self.meta}/",
                   PSCLOUD_POWEROFF="systemctl poweroff", PSCLOUD_RETRY_WAIT="0",
                   FAKE_GCS_ROOT=str(self.gcs), PATH=f"{self.bin}:{os.environ['PATH']}")
        return subprocess.run(["bash", STARTUP], env=env, capture_output=True, text=True,
                              timeout=120)

    def log(self, name):
        p = self.tmp / name
        return p.read_text().splitlines() if p.exists() else []

    def gcloud_calls(self):
        return self.log("gcs/calls.log")


def test_startup_script_parses():
    assert subprocess.run(["bash", "-n", STARTUP]).returncode == 0


def test_first_and_second_boot_copy_mode(tmp_path):
    s = make_settings(tmp_path)
    box = Sandbox(tmp_path, s)
    m = box.publish()
    p = box.run()
    assert p.returncode == 0, p.stderr
    opt = box.root / "opt" / "pscloud"
    for f in ("supervisor.py", "run.json", "config/train.json", "trainer"):
        assert (opt / "bundle" / f).is_file(), f
    assert os.access(opt / "bundle" / "trainer", os.X_OK)
    assert (opt / "installed-version").read_text().strip() == m["version"]
    assert json.loads((opt / "bundle" / "run.json").read_text())["run"] == "hu-test"
    unit = (box.root / "etc" / "systemd" / "system" / "pscloud-trainer.service").read_text()
    assert ("ExecStart=/usr/bin/python3 /opt/pscloud/bundle/supervisor.py --run-config "
            "/opt/pscloud/bundle/run.json") in unit
    assert "KillMode=control-group" in unit and "Restart=on-failure" in unit
    assert f"TimeoutStopSec={m['stop_timeout_seconds']}" in unit
    assert "OnFailure=pscloud-on-failure.service" in unit and "WantedBy=multi-user.target" in unit
    assert (box.root / "etc" / "systemd" / "system" / "pscloud-on-failure.service").exists()
    onfail = (opt / "on-failure.sh").read_text()
    assert "STORE=gs://test-bucket/runs/hu-test" in onfail and "systemctl poweroff" in onfail
    assert subprocess.run(["bash", "-n", str(opt / "on-failure.sh")]).returncode == 0
    assert box.log("systemctl.log") == ["daemon-reload", "enable pscloud-trainer.service",
                                        "start --no-block pscloud-trainer.service"]
    # A second boot of the same machine: nothing is downloaded again.
    downloads = len(box.gcloud_calls())
    p = box.run()
    assert p.returncode == 0, p.stderr
    assert len(box.gcloud_calls()) == downloads
    assert box.log("systemctl.log")[-1] == "start --no-block pscloud-trainer.service"


def test_trainer_files_are_installed_under_bundle_files(tmp_path):
    tables = tmp_path / "k200"
    tables.mkdir()
    (tables / "river.abs").write_bytes(b"r" * 5000)
    (tables / "turn.abs").write_bytes(b"t" * 50)
    s = make_settings(tmp_path, TRAINER_FILES=str(tables))
    box = Sandbox(tmp_path, s)
    m = box.publish()
    assert m["extra_files"] == ["files/k200/river.abs", "files/k200/turn.abs"]
    p = box.run()
    assert p.returncode == 0, p.stderr
    got = box.root / "opt" / "pscloud" / "bundle" / "files" / "k200"
    assert (got / "river.abs").read_bytes() == b"r" * 5000
    assert (got / "turn.abs").read_bytes() == b"t" * 50
    assert not list(got.glob("*.part"))
    assert "installed 2 trainer file(s)" in p.stderr


def test_build_mode_builds_once_per_run(tmp_path):
    eng = tmp_path / "engine"
    (eng / "crates" / "trainer" / "src").mkdir(parents=True)
    (eng / "Cargo.toml").write_text("[workspace]\nmembers = [\"crates/*\"]\n")
    (eng / "crates" / "trainer" / "src" / "main.rs").write_text("fn main() {}\n")
    s = make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="blueprint-train",
                      TRAINER_CARGO_PACKAGE="trainer", ENGINE_DIR=str(eng))
    box = Sandbox(tmp_path, s, machine="machine-1")
    m = box.publish()
    p = box.run()
    assert p.returncode == 0, p.stderr
    cargo = box.log("cargo.log")
    assert len(cargo) == 1 and cargo[0].endswith(
        "engine build --release --bin blueprint-train -p trainer")
    trainer = box.root / "opt" / "pscloud" / "bundle" / "trainer"
    assert "built trainer" in trainer.read_text()
    built = box.bucket / "bundle" / f"trainer-built-{m['version']}"
    assert built.read_text() == trainer.read_text()            # saved for the next machine
    # A new machine of the same run downloads the build instead of building.
    box2 = Sandbox(tmp_path, s, machine="machine-2")
    p = box2.run()
    assert p.returncode == 0, p.stderr
    assert len(box2.log("cargo.log")) == 1
    assert "built trainer" in (box2.root / "opt" / "pscloud" / "bundle" / "trainer").read_text()


def test_failed_setup_marks_the_run_and_powers_off(tmp_path):
    s = make_settings(tmp_path)
    box = Sandbox(tmp_path, s)
    box.publish(version="0123456789abcdef")         # the metadata names a bundle not there
    p = box.run()
    assert p.returncode == 1
    state = json.loads((box.bucket / "state.json").read_text())
    assert state["state"] == "failed" and "launch again" in state["detail"]
    assert box.log("systemctl.log")[-1] == "poweroff"
    assert list((box.bucket / "logs").glob("startup-*.log"))
    assert not (box.root / "opt" / "pscloud" / "installed-version").exists()


def build_mode_settings(tmp_path, lock=True):
    eng = tmp_path / "engine"
    (eng / "crates" / "trainer" / "src").mkdir(parents=True)
    (eng / "Cargo.toml").write_text("[workspace]\nmembers = [\"crates/*\"]\n")
    (eng / "crates" / "trainer" / "src" / "main.rs").write_text("fn main() {}\n")
    if lock:
        (eng / "Cargo.lock").write_text("version = 4\n")
    return make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="blueprint",
                         TRAINER_CARGO_PACKAGE="trainer", ENGINE_DIR=str(eng))


def test_failed_build_marks_the_run_saves_the_log_and_powers_off(tmp_path):
    # Phase 6 calibration, 27 Nov 2026: the lockfile in the bundle didn't list a new crate,
    # `cargo build --locked` exited with 101, and the script ended there: no log in the bucket,
    # no failed state, no power-off, and the machine billed for nothing until stopped by hand.
    s = build_mode_settings(tmp_path)
    box = Sandbox(tmp_path, s)
    stub(box.bin / "cargo", f'''echo "$PWD $@" >> "{tmp_path}/cargo.log"
echo "error: cannot update the lock file Cargo.lock because --locked was passed" >&2
exit 101
''')
    m = box.publish()
    p = box.run()
    assert p.returncode == 1, p.stderr
    assert box.log("cargo.log")[0].endswith("build --release --bin blueprint -p trainer --locked")
    state = json.loads((box.bucket / "state.json").read_text())
    assert state["state"] == "failed" and "cargo build exited with status 101" in state["detail"]
    assert box.log("systemctl.log") == ["poweroff"]
    # cargo's error is on the serial console and in the log saved to the bucket
    assert "cargo: error: cannot update the lock file" in p.stderr
    logs = list((box.bucket / "logs").glob("startup-*.log"))
    assert len(logs) == 1 and "cannot update the lock file" in logs[0].read_text()
    assert not (box.root / "opt" / "pscloud" / "installed-version").exists()
    assert not (box.bucket / "bundle" / f"trainer-built-{m['version']}").exists()


def test_a_failure_inside_any_function_powers_off(tmp_path):
    # fetch() fails (a bundle file is missing from the bucket): the same clean failure as a
    # failure in the main script, once.
    s = make_settings(tmp_path)
    box = Sandbox(tmp_path, s)
    box.publish()
    (box.bucket / "bundle" / "supervisor.py").unlink()
    p = box.run()
    assert p.returncode == 1
    state = json.loads((box.bucket / "state.json").read_text())
    assert state["state"] == "failed"
    assert "gave up after 6 attempts: gcloud storage cp" in p.stderr
    assert "bundle/supervisor.py" in p.stderr
    assert box.log("systemctl.log") == ["poweroff"]
    assert p.stderr.count("FAILED:") == 1
    assert list((box.bucket / "logs").glob("startup-*.log"))


def test_build_without_a_lockfile_is_not_locked(tmp_path):
    s = build_mode_settings(tmp_path, lock=False)
    box = Sandbox(tmp_path, s)
    box.publish()
    p = box.run()
    assert p.returncode == 0, p.stderr
    assert box.log("cargo.log")[0].endswith("build --release --bin blueprint -p trainer")


def test_missing_metadata_fails_cleanly(tmp_path):
    s = make_settings(tmp_path)
    box = Sandbox(tmp_path, s)
    p = box.run()                                   # no metadata at all
    assert p.returncode == 1 and "no pscloud-store" in p.stderr
    assert box.log("systemctl.log") == ["poweroff"]


def test_a_python_trainer_gets_the_built_binary_as_its_engine(tmp_path):
    eng = tmp_path / "engine"
    (eng / "crates" / "search" / "src").mkdir(parents=True)
    (eng / "Cargo.toml").write_text("[workspace]\nmembers = [\"crates/*\"]\n")
    (eng / "crates" / "search" / "src" / "main.rs").write_text("fn main() {}\n")
    s = make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="search",
                      TRAINER_CARGO_PACKAGE="search", ENGINE_DIR=str(eng),
                      TRAINER_PYTHON_MODULE="tools.slumbot.job",
                      TRAINER_PYTHON_PACKAGES="tools/slumbot")
    assert s.problems(for_launch=True) == []
    box = Sandbox(tmp_path, s)
    m = box.publish()
    assert m["python_module"] == "tools.slumbot.job"
    assert "python/tools/__init__.py" in m["extra_files"]
    assert "python/tools/slumbot/job.py" in m["extra_files"]
    assert not [n for n in m["extra_files"] if "/tests/" in n or "__pycache__" in n]
    p = box.run()
    assert p.returncode == 0, p.stderr
    bundle = box.root / "opt" / "pscloud" / "bundle"
    assert "built trainer" in (bundle / "engine-bin").read_text()
    assert os.access(bundle / "engine-bin", os.X_OK) and os.access(bundle / "trainer", os.X_OK)
    wrapper = (bundle / "trainer").read_text()
    assert "export PYTHONPATH=/opt/pscloud/bundle/python" in wrapper
    assert "export PSCLOUD_ENGINE_BIN=/opt/pscloud/bundle/engine-bin" in wrapper
    assert 'exec /usr/bin/python3 -m tools.slumbot.job "$@"' in wrapper
    assert (bundle / "python" / "tools" / "slumbot" / "job.py").is_file()
    # The binary saved for the next machine is the engine, not the wrapper.
    built = box.bucket / "bundle" / f"trainer-built-{m['version']}"
    assert "built trainer" in built.read_text()
    assert subprocess.run(["sh", "-n", str(bundle / "trainer")]).returncode == 0


def test_a_python_trainers_next_machine_gets_the_engine_source_too(tmp_path):
    # Route L's review, M3: a machine that downloads the run's build has the engine source (and
    # Rust) for the job's own cargo builds; a plain trainer's next machine doesn't fetch it.
    eng = tmp_path / "engine"
    (eng / "crates" / "search" / "src").mkdir(parents=True)
    (eng / "Cargo.toml").write_text("[workspace]\nmembers = [\"crates/*\"]\n")
    (eng / "crates" / "search" / "src" / "main.rs").write_text("fn main() {}\n")
    for module, gets in (("tools.slumbot.job", True), ("", False)):
        run = "py" if module else "plain"
        extra = dict(TRAINER_PYTHON_MODULE=module, TRAINER_PYTHON_PACKAGES="tools/slumbot") \
            if module else {}
        s = make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="search",
                          TRAINER_CARGO_PACKAGE="search", ENGINE_DIR=str(eng),
                          RUN_NAME=f"run-{run}", **extra)
        Sandbox(tmp_path, s, machine=f"{run}-1").publish()
        assert Sandbox(tmp_path, s, machine=f"{run}-1").run().returncode == 0
        box2 = Sandbox(tmp_path, s, machine=f"{run}-2")
        p = box2.run()
        assert p.returncode == 0, p.stderr
        src = box2.root / "opt" / "pscloud" / "src" / "engine" / "Cargo.toml"
        assert src.is_file() == gets
    # One build a run: the second machines downloaded.
    assert len((tmp_path / "cargo.log").read_text().splitlines()) == 2


def python_trainer_settings(tmp_path, **over):
    eng = tmp_path / "engine"
    (eng / "crates" / "search" / "src").mkdir(parents=True, exist_ok=True)
    (eng / "Cargo.toml").write_text("[workspace]\nmembers = [\"crates/*\"]\n")
    (eng / "crates" / "search" / "src" / "main.rs").write_text("fn main() {}\n")
    return make_settings(tmp_path, TRAINER_MODE="build", TRAINER_CARGO_BIN="search",
                         TRAINER_CARGO_PACKAGE="search", ENGINE_DIR=str(eng),
                         TRAINER_PYTHON_MODULE="tools.valuenet",
                         TRAINER_PYTHON_PACKAGES="tools/valuenet", **over)


def wheel(folder, name="pscloud_demo", version="1.0"):
    """A small pure-Python wheel, and a package index (PEP 503 layout) in ``folder`` that
    serves it; returns (the index's file:// URL, the wheel's sha256)."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}-{version}-py3-none-any.whl"
    files = {f"{name}/__init__.py": b"VALUE = 42\n",
             f"{name}-{version}.dist-info/METADATA":
                 f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n".encode(),
             f"{name}-{version}.dist-info/WHEEL":
                 b"Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\nTag: py3-none-any\n"}
    record = ""
    for n, b in files.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b"=").decode()
        record += f"{n},sha256={digest},{len(b)}\n"
    record += f"{name}-{version}.dist-info/RECORD,,\n"
    with zipfile.ZipFile(path, "w") as z:
        for n, b in files.items():
            z.writestr(n, b)
        z.writestr(f"{name}-{version}.dist-info/RECORD", record)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    page = folder / "simple" / name.replace("_", "-")
    page.mkdir(parents=True, exist_ok=True)
    (page / "index.html").write_text(f'<a href="{path.as_uri()}#sha256={sha}">{path.name}</a>\n')
    return (folder / "simple").as_uri(), sha


def test_a_python_trainer_without_pinned_wheels_installs_nothing(tmp_path):
    s = python_trainer_settings(tmp_path)
    assert s.problems(for_launch=True) == []
    box = Sandbox(tmp_path, s)
    m = box.publish()
    assert "python_requirements" not in m and "python-requirements.txt" not in m["files"]
    p = box.run()
    assert p.returncode == 0, p.stderr
    opt = box.root / "opt" / "pscloud"
    assert 'exec /usr/bin/python3 -m tools.valuenet "$@"' in (opt / "bundle" / "trainer").read_text()
    assert not (opt / "venv").exists() and "pinned Python wheels" not in p.stderr
    assert box.log("apt.log") == []


def test_pinned_wheels_are_installed_into_the_trainers_venv(tmp_path):
    index, sha = wheel(tmp_path / "index")
    req = tmp_path / "requirements.txt"
    req.write_text(f"# pinned\npscloud-demo==1.0 \\\n    --hash=sha256:{sha}\n")
    s = python_trainer_settings(tmp_path, TRAINER_PYTHON_REQUIREMENTS=str(req),
                                TRAINER_PYTHON_INDEXES=index)
    assert s.problems(for_launch=True) == []
    box = Sandbox(tmp_path, s)
    m = box.publish()
    assert m["python_requirements"] == "python-requirements.txt"
    assert m["python_indexes"] == [index] and "python-requirements.txt" in m["files"]
    p = box.run()
    assert p.returncode == 0, p.stderr
    opt = box.root / "opt" / "pscloud"
    assert (opt / "bundle" / "python-requirements.txt").read_text() == req.read_text()
    wrapper = (opt / "bundle" / "trainer").read_text()
    assert 'exec /opt/pscloud/venv/bin/python -m tools.valuenet "$@"' in wrapper
    assert "export PSCLOUD_ENGINE_BIN=/opt/pscloud/bundle/engine-bin" in wrapper
    # The venv has the wheel; the system Python doesn't.
    got = subprocess.run([str(opt / "venv" / "bin" / "python"), "-c",
                          "import pscloud_demo; print(pscloud_demo.VALUE)"], capture_output=True, text=True)
    assert got.stdout.strip() == "42", got.stderr
    assert "--require-hashes --no-deps --only-binary=:all:" in p.stderr
    assert f"--index-url {index}" in p.stderr
    assert "installed the pinned Python wheels" in p.stderr
    assert (opt / "installed-version").read_text().strip() == m["version"]


def test_a_wheel_that_doesnt_match_its_sha256_stops_the_setup(tmp_path):
    index, sha = wheel(tmp_path / "index")
    other = ("0" if sha[0] != "0" else "1") + sha[1:]
    req = tmp_path / "requirements.txt"
    req.write_text(f"pscloud-demo==1.0 --hash=sha256:{other}\n")
    s = python_trainer_settings(tmp_path, TRAINER_PYTHON_REQUIREMENTS=str(req),
                                TRAINER_PYTHON_INDEXES=index)
    assert s.problems(for_launch=True) == []          # the file is well formed: pip finds out
    box = Sandbox(tmp_path, s)
    box.publish()
    p = box.run()
    assert p.returncode == 1, p.stderr
    said = "a Python wheel does not match its pinned sha256 in python-requirements.txt"
    assert said in p.stderr and "pip: " in p.stderr and "DO NOT MATCH THE HASHES" in p.stderr
    state = json.loads((box.bucket / "state.json").read_text())
    assert state["state"] == "failed" and said in state["detail"]
    assert box.log("systemctl.log") == ["poweroff"]
    logs = list((box.bucket / "logs").glob("startup-*.log"))
    assert len(logs) == 1 and "DO NOT MATCH THE HASHES" in logs[0].read_text()
    opt = box.root / "opt" / "pscloud"
    assert not (opt / "venv").exists() and not (opt / "installed-version").exists()
