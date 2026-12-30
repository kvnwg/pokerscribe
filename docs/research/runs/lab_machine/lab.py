"""A test on the big rented machine that needs only its own script (README.md)::

    L=docs/research/runs/lab_machine/lab.py; J=the job's folder, with its plan.json, or another plan of that folder by its name, as folder/other.json
    python3 $L --job $J price             # the steps, their minutes, the money, and what an hour costs
    python3 $L --job $J try DIR [STEP..]  # the same job here in miniature ($0): the plan's own small files and sizes, results and page in DIR. Again with the same DIR it goes on; new sizes want a new one
    python3 $L --job $J commands          # LAUNCH.md with this job's names in it
    python3 $L --job $J settings          # on the owner's Mac: the tools/cloud file, the config and the scripts, outside the repo
    python3 $L --job $J ready             # the last look before a launch. It fails if anything is not as planned, so that `ready && launch` never launches it
    python3 $L --job $J files             # every file the run takes from the bucket: name, size
    python3 $L --job $J digest NAME [AT]  # the sha256 of a file of files.json that has none yet, from a copy at AT, or read once from the bucket
    python3 $L --job $J put NAME AT       # one of the plan's own files, from the owner's Mac to its place in the bucket, beside its run. What is there is never written over
    python3 $L --job $J result DIR        # how each step ended, and the pages that are there
    python3 $L --job $J rows DIR TO       # the results as the script had them, folder by folder

``plan.json``: ``name``, ``about``, ``cap`` (dollars), ``machine`` (one of MACHINES, without it the 64 cores), ``most hours`` (what the cap may buy, without it 3), ``start`` (minutes until the first step), ``disk`` (GB), ``script`` (the shell script, by its place in the repo), ``brings`` (what else of the repo it
needs: files, or folders with all their small text files), ``files`` (names of files.json or of ../exam/after/prepare.py), ``its own files`` ({name: ``run``, ``file``, ``bytes``, ``sha256``, ``cards``}), ``env``,
``keep`` (patterns of paths in $OUT that are results, ``!`` before what never is), ``page`` (text files that ``result`` prints), ``steps`` and ``here``.
``must hold``: a Python script of the repo and its words, run with ``env`` before the settings are written and once more by ``ready``: if it ends badly, nothing is launched.
Only for an exam's own job: ``may name judging seeds`` ({``seeds``: these and no others, ``why``}; without it a job whose files name one is refused, and sealed seeds always are), and
``the owner's yes`` ({``dollars``: up to EXAM_DOLLARS instead of MOST_DOLLARS, ``until``: after that moment it counts no more, ``said``: the words, and where they are written down}).
A step: ``name``, ``about``, ``run`` (the script's arguments), ``expects`` (minutes: it starts only if they are left), ``limit`` (minutes: then it is ended), ``if it fails`` (goes on, or stops the job),
and if it needs them ``starts with`` (minutes: a step that goes on where a stopped machine left off may start with fewer than it ``expects``), ``each machine`` (true for a build), ``env``, ``script`` (another one), ``files`` (only these of the plan's: the outside bot's file, ``b``, is some minutes on its way, and no other step waits for it).
``here``: ``files`` ({name: [file, its card tables]}, small ones on this computer; a file that isn't named is left out), ``env`` (small sizes, practice seeds), ``slower`` (how much longer a limit is here).

A script finds OUT (one folder for all steps, where it writes), T (threads), the engine beside it as in the repo, cargo, and python3 with numpy. In ``env``: ``{names}/NAME.bps`` and
``{names}/NAME.cards``, whatever else tools/exam/steps.py fills in, and ``{made from}``: the launched commit and the hash of its engine, for a script that writes them beside its rows (there is no git there). It must go on after a stop: what is there already is never played again.

The machine, the stops, the uploads and the cap are tools/cloud's and tools/exam/steps.py's. Standard library only."""
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 4))
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("lab_prepare", os.path.join(HERE, "..", "exam", "after", "prepare.py"))
P = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(P)                     # type: ignore[union-attr]

from tools.cloud import settings as cloud  # noqa: E402

S, MC = P.S, P.MC
MOST_DOLLARS, MOST_HOURS, MACHINE = 5.0, 3.0, "c4a-highcpu-64"      # the owner's limits for a job of this kind. A plan may name its own hours and one of the machines below, never more dollars
LONGEST = 24.0              # hours, whatever a plan says
EXAM_DOLLARS = 10.0         # an exam's own job, with the owner's yes to it and until that yes ends. Nothing here goes above it
# Spot and standard dollars an hour, and the GB that programs may take. A core costs the same in every size: an eighth of the 64 cores' prices, Google's pricing pages, November 2026.
# Beside the big machine only 8 more cores fit into the project's 72.
MACHINES = {MACHINE: (1.445888, 2.42432, 110), "c4a-highcpu-8": (0.180736, 0.30304, 13), "c4a-standard-8": (0.214272, 0.3591, 28), "c4a-highmem-8": (0.28135, 0.47152, 56)}
PLAN = {"name", "about", "cap", "machine", "most hours", "start", "disk", "script", "brings", "files", "its own files", "env", "keep", "page", "steps", "here", "may name judging seeds", "the owner's yes", "must hold"}
STEP = {"name", "about", "run", "expects", "limit", "if it fails", "starts with", "each machine", "env", "script", "files"}
TEXT, SMALL = (".py", ".sh", ".txt", ".json", ".csv"), 1e6
SHARED = "lab"              # the one folder, and its files are after-lab--... in the bucket
JUDGING = P.S.R.RANGES["judging"]
small_run = False           # True in `try`
plan_file = "plan.json"


def plan() -> dict:
    with open(os.path.join(P.JOB, plan_file), encoding="utf-8") as f:
        p = json.load(f)
    wrong = sorted(set(p) - PLAN) + sorted({k for s in p["steps"] for k in s} - STEP)
    if wrong:
        raise SystemExit(f"plan.json: {', '.join(wrong)} isn't known")
    if strange := sorted({f for s in p["steps"] for f in s.get("files", ())} - set(p["files"])):
        raise SystemExit(f"plan.json: a step needs {', '.join(strange)}, and files doesn't name it")
    if p.get("machine", MACHINE) not in MACHINES:
        raise SystemExit(f"plan.json: the machine is one of {', '.join(MACHINES)}")
    if not isinstance(h := p.get("most hours", MOST_HOURS), (int, float)) or not 0 < h <= LONGEST:
        raise SystemExit(f"plan.json: most hours is a number up to {LONGEST:g}")
    if "may name judging seeds" in p and not (set(x := p["may name judging seeds"]) == {"seeds", "why"} and x["why"].strip() and x["seeds"] and all(JUDGING[0] <= n <= JUDGING[1] for n in x["seeds"])):
        raise SystemExit("plan.json: may name judging seeds has the seeds, one by one, and why")
    if "the owner's yes" in p and not (set(x := p["the owner's yes"]) == {"dollars", "until", "said"} and x["said"].strip() and "may name judging seeds" in p):
        raise SystemExit("plan.json: the owner's yes has dollars, until and said, and only an exam's own job has one")
    if not all(s.get("if it fails") in ("goes on", "stops the job") for s in p["steps"]):
        raise SystemExit("plan.json: every step says if it fails: goes on, or stops the job")
    return p


def job(at: str) -> None:
    global plan_file
    P.JOB, plan_file = os.path.split(os.path.abspath(at)) if at.endswith(".json") else (os.path.abspath(at), "plan.json")
    P.NAME = plan()["name"]
    P.EXAMPLE, P.SETTINGS, P.CONFIG, P.load = os.path.join(HERE, "cloud-lab.env.example"), f"cloud-{P.NAME}.env", f"{P.NAME}.json", load


def scripts(p: dict) -> Dict[str, str]:
    """Every file of the repo that goes along, with its sha256. None of them may name a sealed seed, nor a judging one that the plan doesn't name openly."""
    openly = set(p.get("may name judging seeds", {}).get("seeds", ()))
    out, first = {}, [p["script"], *(s["script"] for s in p["steps"] if "script" in s)]
    for x in [*first, *p.get("brings", ())]:
        top = os.path.join(ROOT, x)
        if not os.path.exists(top):
            raise SystemExit(f"plan.json: {x} isn't in the repo")
        for f in [x] if os.path.isfile(top) else subprocess.run(["git", "ls-files", x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")[:-1]:
            at = os.path.join(ROOT, f)
            if f != x and not (f.endswith(TEXT) and os.path.getsize(at) < SMALL):
                continue
            with open(at, encoding="utf-8", errors="replace") as text:
                words = text.read() if f.endswith((".py", ".sh", ".json")) else ""
            bad = S.sealed(words) + [n for n in re.findall(r"\d{7}", re.sub(r"(?<=\d)[,_](?=\d{3})", "", words)) if JUDGING[0] <= int(n) <= JUDGING[1] and int(n) not in openly]
            if bad:
                raise SystemExit(f"{f} names {', '.join(sorted(set(bad)))}: judging or sealed, and never for a lab job" + (" but an exam's own, whose plan names them" if not S.sealed(words) else ""))
            out[f] = MC.sha256_of(at)
    return dict(sorted(out.items()))


def made_from() -> str:
    return subprocess.run(["git", "rev-parse", "HEAD", "HEAD:engine"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.replace("\n", " ").strip()


def load(name: str, none=None) -> dict:
    """The plan as the list of steps that ../exam/after/prepare.py and tools/exam/steps.py know."""
    if name != "steps.json":
        return none or {}
    p, here = plan(), {}
    with open(os.path.join(HERE, "files.json"), encoding="utf-8") as f:
        own = {**json.load(f)["files"], **p.get("its own files", {})}
    if small_run:
        here = p["here"]
        own = {n: {"run": "here", "file": f"{n}.bps", "bytes": 1, "sha256": "0" * 64, "cards": "k200"} for n in here["files"]}
    steps = []
    for s in p["steps"]:
        words = shlex.split(s["run"])
        steps.append({"name": s["name"], "about": s["about"], "on": "yes", "expects": s["expects"], "minutes": s.get("starts with", s["expects"]), "limit": s["limit"] * here.get("slower", 1), "needs": [f for f in s.get("files", p["files"]) if not here or f in here["files"]],
                      "stops": s["if it fails"] == "stops the job", "each machine": bool(s.get("each machine")), "shares": SHARED, "only": p["keep"],
                      "runs": [{"to": f"said-{s['name']}.txt", "cmd": ["bash", "{repo}/" + s.get("script", p["script"]), *words],
                                "env": {"OUT": "{out}", "T": "{threads}", **{k: v.replace("{made from}", made_from()) for k, v in {**p.get("env", {}), **s.get("env", {}), **here.get("env", {})}.items()}}}]})
    return {"about": p["about"], "start": p["start"], "files": own, "steps": steps, "repo": {"dir": ROOT if small_run else f"{MC.FILES}/{P.NAME}-repo", "files": scripts(p)}}


# --- the money ------------------------------------------------------------------------------------------------

def more() -> Dict[str, str]:
    p = plan()
    kind = p.get("machine", MACHINE)
    own = {} if kind == MACHINE else {"MACHINE_TYPE": kind, **dict(zip(("SPOT_PRICE_PER_HOUR", "STANDARD_PRICE_PER_HOUR", "TRAINER_MEMORY_GB"), map(str, MACHINES[kind])))}
    return {"RUN_NAME": p["name"], "BUDGET_USD": f"{p['cap']:.2f}", "DISK_SIZE_GB": str(p["disk"]), **own}


def hourly(values: Dict[str, str]) -> float:
    """What the machine costs an hour with everything, as tools/cloud counts it against the cap."""
    filled = {k: cloud.convert(k, kind, values[k]) if values.get(k) else none for k, (kind, none, _) in cloud.SPEC.items()}
    return cloud.Settings(filled, source=None).price_per_hour


def holds() -> List[str]:
    """What the plan's own question finds wrong."""
    p = plan()
    if "must hold" not in p:
        return []
    got = subprocess.run([sys.executable, *shlex.split(p["must hold"])], cwd=ROOT, capture_output=True, text=True, env={**os.environ, **{k: v for k, v in p.get("env", {}).items() if "{" not in v}})
    return [] if got.returncode == 0 else [(got.stderr or got.stdout).strip()[-600:] or f"{p['must hold']} ended badly"]


def now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def most_dollars(p: dict) -> float:
    yes = p.get("the owner's yes")
    return min(EXAM_DOLLARS, yes["dollars"]) if yes and now() < datetime.datetime.fromisoformat(yes["until"].replace("Z", "+00:00")) else MOST_DOLLARS


def limits(values: Dict[str, str]) -> List[str]:
    """What of a plan or of its settings is over a limit, in words."""
    p, hour, cap = plan(), hourly(values), float(values["BUDGET_USD"])
    most, yes = most_dollars(p), p.get("the owner's yes")
    kind, hours = p.get("machine", MACHINE), p.get("most hours", MOST_HOURS)
    asks = p["start"] + sum(s["expects"] for s in p["steps"])
    has = 60 * cap / hour - float(values["BUDGET_MARGIN_MINUTES"])
    return [what for wrong, what in (
        (values["MACHINE_TYPE"] != kind or values["PROVISIONING"] != "SPOT", f"the machine is {kind}, Spot, and nothing else"),
        (not 0 < cap <= most, f"the cap is ${cap:.2f}, and ${most:.2f} is the most" + (f". The owner's yes ended at {yes['until']}" if yes and most == MOST_DOLLARS else "")),
        (cap / hour > hours, f"the cap buys {cap / hour:.2f} hours, and {hours:g} are the most: ${int(100 * hours * hour) / 100:.2f}"),
        (asks > has, f"the steps need {asks:g} minutes with the start, and the cap leaves {has:.0f}"),
        *((s["limit"] < s["expects"], f"{s['name']}: its limit is under what it needs") for s in p["steps"])) if wrong]


def price() -> str:
    p, values = plan(), {**P.env(P.EXAMPLE), **more()}
    hour = hourly(values)
    minutes = p["start"] + sum(s["expects"] for s in p["steps"]) + P.END
    lines = [f"{s['name']}: about {s['expects']:g} minutes, ${s['expects'] * hour / 60:.2f}, ended after {s['limit']:g}. If it fails, the job {'is over' if s['if it fails'] == 'stops the job' else 'goes on'}" for s in p["steps"]]
    return "\n".join([*lines, f"the machine itself: {p['start']} minutes before the first step, {P.END} after the last one, ${(p['start'] + P.END) * hour / 60:.2f}",
                      f"together about {minutes:g} minutes and ${minutes * hour / 60:.2f}, cap ${p['cap']:.2f} ({p['cap'] / hour:.1f} hours). One hour costs ${hour:.2f} in all, on {values['MACHINE_TYPE']}",
                      *(f"NOT ALLOWED: {x}" for x in limits(values))])


# --- on the owner's Mac ---------------------------------------------------------------------------------------

def bring(conf: str) -> str:
    return os.path.join(conf, f"{P.NAME}-repo")


def settings(conf: str = P.CONF) -> str:
    unknown = [n for n, f in load("steps.json")["files"].items() if n in plan()["files"] and not f["sha256"]]
    wrong = [*limits({**P.env(P.EXAMPLE), **more()}), *holds(), *(f"{n} has no sha256 yet: digest {n}" for n in unknown)]
    if wrong:
        raise SystemExit("NOT ALLOWED: " + "; ".join(wrong))
    said = P.settings(conf, more(), [bring(conf)])
    if said.startswith("ready"):
        for f in load("steps.json")["repo"]["files"]:
            os.makedirs(os.path.dirname(at := os.path.join(bring(conf), f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), at)
    return said


def ready(conf: str = P.CONF) -> str:
    """Everything that can be wrong before money is spent. Today's Spot price may be typed into the settings, and nothing else."""
    now, then = P.env(os.path.join(conf, P.SETTINGS)), {**P.env(P.EXAMPLE), **more()}
    mine = {*P.ACCOUNT, "TRAINER_CONFIG", "REUSE_ARTIFACTS", "TRAINER_FILES", "SPOT_PRICE_PER_HOUR"}
    wrong = [f"{k} in the settings isn't the plan's" for k in sorted({*now, *then} - mine) if now.get(k) != then.get(k)]
    if float(now["SPOT_PRICE_PER_HOUR"]) < float(then["SPOT_PRICE_PER_HOUR"]) / 2:
        wrong.append("SPOT_PRICE_PER_HOUR is less than half of what it was: the cap counts with it")
    wrong += [*limits(now), *holds()] if not wrong else []
    said = P.sources(conf)
    wrong += [] if said.startswith("sources match") else [said]
    wrong += [f"{f} beside the settings is another one" for f, sha in load("steps.json")["repo"]["files"].items() if not os.path.isfile(at := os.path.join(bring(conf), f)) or MC.sha256_of(at) != sha]
    if wrong:
        raise SystemExit("NOT READY, don't launch: " + "; ".join(wrong))
    return said + f". Cap ${float(now['BUDGET_USD']):.2f}, {float(now['BUDGET_USD']) / hourly(now):.1f} hours at ${hourly(now):.2f}"


def digest(name: str, at: str = "", conf: str = P.CONF) -> str:
    """Written into files.json, for a pull request. The size must be the planned one."""
    path = os.path.join(HERE, "files.json")
    with open(path, encoding="utf-8") as f:
        page = json.load(f)
    x, h, n = page["files"][name], hashlib.sha256(), 0
    cat = None if at else subprocess.Popen(["gcloud", "storage", "cat", f"gs://{P.env(os.path.join(conf, P.OLD))['BUCKET']}/runs/{x['run']}/artifacts/{x['file']}"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    with cat.stdout if cat else open(os.path.expanduser(at), "rb") as f:        # type: ignore[union-attr]
        while some := f.read(1 << 22):
            h.update(some)
            n += len(some)
    if (cat and cat.wait()) or n != x["bytes"] or x["sha256"] not in ("", h.hexdigest()):
        raise SystemExit(f"{name}: {n:,} bytes, planned {x['bytes']:,}" + (", and another sha256 than the page's" if x["sha256"] else "") + ". Nothing is written")
    x["sha256"] = h.hexdigest()
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(page, indent=1) + "\n")
    return f"{name}: {n:,} bytes, sha256 {x['sha256']}, written into files.json"


def put(name: str, at: str, conf: str = P.CONF) -> str:
    """For a file that no run has made. Size and sha256 must be the plan's, and an error's own words would name the bucket, so they aren't printed."""
    x, at = plan()["its own files"][name], os.path.expanduser(at)
    if os.path.getsize(at) != x["bytes"] or MC.sha256_of(at) != x["sha256"]:
        raise SystemExit(f"{at} isn't the plan's {name}. Nothing is sent")
    to = f"gs://{P.env(os.path.join(conf, P.OLD))['BUCKET']}/runs/{x['run']}/artifacts/{x['file']}"
    if subprocess.run(["gcloud", "storage", "ls", to], capture_output=True).returncode == 0:
        raise SystemExit(f"{x['file']} is there already. Nothing is sent")
    if subprocess.run(["gcloud", "storage", "cp", "--no-clobber", at, to], capture_output=True).returncode:
        raise SystemExit(f"{x['file']} didn't go")
    return f"{x['file']}: {x['bytes']:,} bytes lie beside the files of {x['run']}"


def commands() -> str:
    with open(os.path.join(HERE, "LAUNCH.md"), encoding="utf-8") as f:
        return f.read().replace("THE_MACHINE", plan().get("machine", MACHINE)).replace("JOB", os.path.relpath(os.path.join(P.JOB, "" if plan_file == "plan.json" else plan_file), ROOT)).replace("NAME", P.NAME)


# --- the answers ----------------------------------------------------------------------------------------------

def rows(folder: str, to: str) -> str:
    folder, to, head, n = os.path.expanduser(folder), os.path.expanduser(to), f"{S.PREFIX}{SHARED}--", 0
    for f in sorted(os.listdir(folder)):
        if f.startswith(head):
            at = os.path.join(to, *f[len(head):].split("--"))
            os.makedirs(os.path.dirname(at), exist_ok=True)
            shutil.copy(os.path.join(folder, f), at)
            n += 1
    return f"{n} files in {to}"


def result(folder: str) -> str:
    folder, out = os.path.expanduser(folder), [P.result(folder)]
    for x in plan().get("page", ()):
        at = os.path.join(folder, f"{S.PREFIX}{SHARED}--" + x.replace("/", "--"))
        if os.path.exists(at):
            with open(at, encoding="utf-8", errors="replace") as f:
                out.append(f"## {x}\n\n```\n{f.read().rstrip()}\n```\n")
        else:
            out.append(f"## {x}: not there\n")
    return "\n".join(out)


# --- here, in miniature -----------------------------------------------------------------------------------------

def small_config() -> dict:
    """The job's config for this computer: the same steps, scripts and order, with the plan's small files and sizes."""
    global small_run
    small_run = True
    try:
        cfg, here = P.config(), plan()["here"]
    finally:
        small_run = False
    cargo = shutil.which("cargo") or os.path.expanduser("~/.cargo/bin/cargo")
    cfg.update(engine={**cfg["engine"], "path": os.path.join(ROOT, "engine")}, trained={}, fetched=[], agents={}, files={}, cards={},
               cargo={"path": cargo, "env": {k: v for k, v in os.environ.items() if k in ("CARGO_HOME", "RUSTUP_HOME")}})
    for n in here["files"]:
        file, cards = map(os.path.expanduser, here["files"][n])
        cfg["files"][n] = {"file": f"{n}.bps", "bytes": os.path.getsize(file), "sha256": MC.sha256_of(file), "cards": n, "read": MC.READ}
        cfg["cards"][n] = {"dir": os.path.abspath(cards), "files": {c: MC.sha256_of(os.path.join(cards, c)) for c in sorted(os.listdir(cards)) if c.endswith(".abs")}}
    S.check_config(cfg)
    return cfg


def try_here(folder: str, *only: str) -> str:
    folder = os.path.abspath(os.path.expanduser(folder))
    cfg, run = small_config(), os.path.join(folder, "run")
    os.makedirs(run, exist_ok=True)
    for n, (file, _) in plan()["here"]["files"].items():
        if n in cfg["files"] and not os.path.exists(at := os.path.join(run, f"{n}.bps")):
            os.symlink(os.path.abspath(os.path.expanduser(file)), at)
    if only:
        cfg["steps"] = [s for s in cfg["steps"] if s["name"] in only]
    text = json.dumps(cfg)
    if os.path.exists(old := os.path.join(run, S.JOB)):     # another list of steps, or a script that was mended: the rows that are there stay
        os.remove(old)
        for f in os.listdir(run):
            if f.endswith(".json") and (S.read_json(run, f) or {}).get("state") == "failed":
                os.remove(os.path.join(run, f))
    machine = S.Steps(cfg, run, text=text)
    for x in (signal.SIGTERM, signal.SIGINT):
        signal.signal(x, machine.on_signal)
    code = machine.run()
    odd = [f for f in os.listdir(run) if f.startswith(S.PREFIX) and not re.fullmatch(r"[\w.+=,@:&%-]+", f)]
    return result(run) + (f"\n**Names that storage takes badly:** {', '.join(odd)}\n" if odd else "") + ("" if code == 0 else f"\n**It ended with {code}.**\n")


if __name__ == "__main__":
    what = {"price": price, "try": try_here, "commands": commands, "settings": settings, "ready": ready, "files": P.stored, "digest": digest, "put": put, "result": result, "rows": rows}
    if sys.argv[1:2] != ["--job"] or len(sys.argv) < 4 or sys.argv[3] not in what:
        raise SystemExit(__doc__)
    job(sys.argv[2])
    print(what[sys.argv[3]](*sys.argv[4:]))
