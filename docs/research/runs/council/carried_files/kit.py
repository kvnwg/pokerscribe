"""The work of one of N machines (README.md, "Shared out over nine machines"; free.sh starts it). $0.
  kit.py find               which strategy files lie here, each held against its sha256; links to them in $W/files, their words in $OUT/has.txt
  kit.py pack SCHOOL        the school's first pages (up to the turn, or only up to the flop if that is over 100 MB packed) in pieces under 45 MB, into $OUT/school
  kit.py evenings           its tables of the practice evenings (or, WHICH=counted, of the counted ones), as the schools come in on the branches; then what others are late with
  kit.py collect FOLDER     every machine's rows and sizes from its branch, for carried.py. For whoever reads
  kit.py key                whether KEY is this job's
A school is locked with KEY before it goes into $OUT/school, because the repository is public.
Settings, by the environment: KEY, W (work), OUT (what is pushed), K and N (this machine and how many), BRANCHES (all N, in their order), REMOTE, WHICH (practice, counted, try), BIN (programs), MINUTES."""
import hashlib, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); AT = "docs/research/runs/council/carried_files/rows"
W, OUT = os.environ.get("W", ""), os.environ.get("OUT", ""); K, N = int(os.environ.get("K", 0)), int(os.environ.get("N", 0))
BRANCHES, REMOTE, WHICH = os.environ.get("BRANCHES", "").split(), os.environ.get("REMOTE", "origin"), os.environ.get("WHICH", "practice")
LATE = int(os.environ.get("LATE", 900)); SCHOOLS = [f"school{x}" for x in "ABCDEF"]
MOST, PIECE = 100_000_000, 44_000_000

# word: bytes, sha256, its card groups, where the link goes
FILES = {"five": (749941327, "8853ca444a6bdbfa706f3cd0fdb15a483031cd77f7fab29582faca110f606c1d", "k200", "five.bps"),
         "patch": (18115954, "53f720e79086febe5cc301adf3bb246775b6bacf6d2f26ca8abd143d1991b25b", None, "big.patch"),
         "second": (416376195, "1bfd3fde9bfd7a19dee45108dd55ed88c937592451fd31b64b78959054edcb64", "k200-second", "second.bps"),
         "small": (320796980, "ae30338d2e5a2024665da76999a0db507550ec75b3290d8b05065c96c1bf67fd", "k10", "small.bps"),
         "big": (988522300, "05a2ae6814f43a49e8a1cc17c04909ca39b1ba1e10170a34ea6a7f74404d154c", "k200", "big.bps"),
         "out": (4221849608, "5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03", "buckets-200", "out.plcp")}
# folder: what it holds, how it is built if it isn't there (None: then its file can't sit here)
CARDS = {"k200": ({"flop.abs": "668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc", "turn.abs": "5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e",
                   "river.abs": "2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325"}, ["--buckets", "200"]),
         "k10": ({"flop.abs": "222620ba24c6e719331befb06dc16c9780ba1cf60aa1f822f6e3dffbae2c2565", "turn.abs": "3e4caf6920def81ad38b736f77d91d614e4b8e0105fd8ee20d762b1b8574e333",
                  "river.abs": "db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36"}, ["--buckets", "10", "--seed", "1"]),
         "k200-second": ({"flop.abs": "b3538008788a1b661cec5438af5bff525c88e0490824d61a6fbc5418893cbea3", "turn.abs": "488db7f84bf9bbe866ee4dd636582d4c447b1382033425cdf043aa9c7c222064",
                          "river.abs": "c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8"}, ["--buckets", "200", "--seed", "1317261", "--river-feature", "equity", "--turn-histogram", "equity"]),
         "buckets-200": ({"flop.u16": "c595615942571a78d8ea47b078248bf189b0fc7ed33113c0ef3cccf4ecc455c8", "turn.u16": "d1e2acdd7cad583dea18bab67bcf32e71b971f5bf0484eef2e71550f7a6a22a8",
                          "river.u16": "9e7228a9116f666cdcb3eaa5f887246a3547f5425871211dade9dca7ae7d6e21"}, None)}
# table: whose file has to lie there beside ours, and how long it takes beside the others
TABLES = {"strong-out": ("out", 24), "strong-small": ("small", 24), "strong-second": ("second", 24), "folk": ("second", 20), "formula": ("second", 20), "amateur": ("second", 20),
          "learned": ("second", 20), "gut": ("second", 20), "copies": (None, 8)}


def say(x):
    with open(os.path.join(W, "steps.txt"), "a") as f: f.write(f"{time.strftime('%FT%TZ', time.gmtime())} {x}\n")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while part := f.read(1 << 22): h.update(part)
    return h.hexdigest()


def git(*args, text=True): return subprocess.run(["git", *args], capture_output=True, text=text, check=True).stdout


def push(headline): subprocess.run(["bash", os.path.join(HERE, "free.sh"), "push", headline], check=False)


# --- the files that lie here

def find():
    os.makedirs(os.path.join(W, "files", "cards"), exist_ok=True); at = lambda *x: os.path.join(W, "files", *x)
    sizes, rivers, seen = {x[0]: w for w, x in FILES.items()}, [], {}
    skip = {"proc", "sys", "dev", "node_modules", ".git", "target"}
    for root in (os.path.expanduser("~"), "/"):
        for folder, folders, names in os.walk(root):
            folders[:] = [x for x in folders if x not in skip and not os.path.join(folder, x).startswith(W + os.sep)]
            for x in names:
                p = os.path.join(folder, x)
                if x in ("river.abs", "river.u16"): rivers.append(folder)
                elif x.endswith((".bps", ".plcp", ".patch")) and not os.path.islink(p) and (word := sizes.get(os.path.getsize(p))) and word not in seen and sha(p) == FILES[word][1]: seen[word] = p
        if {"five", "patch"} <= set(seen): break
    only = os.environ.get("ONLY")      # for the try: as if nothing else lay here
    if only is not None: seen = {w: p for w, p in seen.items() if w in ("five", "patch", *only.split())}
    for name, (files, _) in CARDS.items():
        for folder in rivers:
            if all(os.path.exists(os.path.join(folder, x)) for x in files) and all(sha(os.path.join(folder, x)) == h for x, h in files.items()): link(folder, at("cards", name)); break
    if not os.path.exists(at("cards", "buckets-200")): seen.pop("out", None)
    for word, p in seen.items(): link(p, at(FILES[word][3]))
    has = [w for w in FILES if w in seen]
    with open(os.path.join(OUT, "has.txt"), "w") as f: f.write(" ".join(has) + "\n")
    say("files here: " + " ".join(has) + "; cards: " + " ".join(x for x in CARDS if os.path.exists(at("cards", x))))


def link(old, new):
    if os.path.lexists(new): os.remove(new)
    os.symlink(os.path.realpath(old), new)


def cards(word):
    """The card groups of a file that lies here, built if they don't (k200: about 20 minutes)."""
    name = FILES[word][2]; there = os.path.join(W, "files", "cards", name)
    if os.path.exists(there): return
    files, how = CARDS[name]; made = os.path.join(W, "made", name); say(f"building {name}")
    subprocess.run([os.path.join(BIN(), "abstraction-build"), "build", *how, "--threads", "4", "--out", made], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert all(sha(os.path.join(made, x)) == h for x, h in files.items()), f"the card groups {name} came out otherwise"
    link(made, there)


def BIN(): return os.environ["BIN"]


# This tells this job's KEY from another one and gives nothing of it away (12 digits of a hash of 256 random bits). KEY_IS: another one, for the try.
KEY_IS = os.environ.get("KEY_IS", "edc49538106a") if WHICH == "try" else "edc49538106a"
def key(): return hashlib.sha256(b"files to carry, which key: " + os.environ["KEY"].encode()).hexdigest()[:12]


def lock(old, new, what, back=False):
    """One piece locked or unlocked, with a pass of its own. No salt, so the pass also holds the sha256 of the whole plain file (`what`): the same pass never locks two different contents."""
    subprocess.run(["openssl", "enc", *(["-d"] if back else []), "-aes-256-ctr", "-pbkdf2", "-iter", "200000", "-md", "sha256", "-nosalt", "-pass", "env:PASS", "-in", old, "-out", new],
                   env=os.environ | {"PASS": f"{os.environ['KEY']}-{what}"}, check=True)


def pieces(p, to, name):
    """The file p in pieces under 45 MB, each locked, as to/NAME.locked.00 and so on; how many."""
    whole, i = sha(p), 0
    with open(p, "rb") as f:
        while part := f.read(PIECE):
            open(p + ".plain", "wb").write(part); lock(p + ".plain", os.path.join(to, f"{name}.locked.{i:02}"), f"{name}-{i}-{whole}"); i += 1
    os.remove(p + ".plain"); return i


def whole(read, n, name, right, p):
    """The other way round: the n pieces that `read(i)` gives, unlocked and joined as p; refused if it isn't the file whose sha256 is `right`."""
    with open(p, "wb") as f:
        for i in range(n):
            open(p + ".locked", "wb").write(read(i)); lock(p + ".locked", p + ".plain", f"{name}-{i}-{right}", back=True); f.write(open(p + ".plain", "rb").read())
    [os.remove(p + x) for x in (".locked", ".plain")]
    if sha(p) != right: os.remove(p); raise SystemExit(f"{name} came damaged, or KEY is another one")


# --- the school

def pack(school):
    trained, k, to = os.path.join(W, "trained", school + ".small"), os.path.join(W, "trained", "k-" + school), os.path.join(OUT, "school")
    shutil.rmtree(to, ignore_errors=True); os.makedirs(to); mb, about = {}, {"school": school, "whole": os.path.getsize(trained), "whole_sha256": sha(trained)}
    tool = lambda *x: subprocess.run([os.path.join(BIN(), x[0]), *x[1:]], check=True, stdout=subprocess.DEVNULL)
    base = os.path.join(W, "packing"); shutil.rmtree(base, ignore_errors=True)
    for until in (3, 2, 1):
        d = os.path.join(base, str(until), school); os.makedirs(os.path.join(d, "cards"))
        tool("blueprint", "small", "cut", trained, os.path.join(d, "first.small"), str(until))
        for i, street in enumerate(("flop", "turn", "river"), 1):
            if i < until: shutil.copy(os.path.join(k, street + ".abs"), os.path.join(d, "cards"))
            else: tool("abstraction-build", "name", os.path.join(k, street + ".abs"), os.path.join(d, "cards", street + ".name"))
        mb[until] = sum(os.path.getsize(os.path.join(a, x)) for a, _, y in os.walk(d) for x in y) / 1e6
    for until in (3, 2):       # up to the turn; only if that is too long, up to the flop
        p = os.path.join(base, f"{until}.tar.xz")
        subprocess.run(f"tar -C {os.path.join(base, str(until))} --sort=name --mtime=@0 --owner=0 --group=0 -c {school} | xz -T4 -6 > {p}", shell=True, check=True)
        if os.path.getsize(p) <= MOST or until == 2: break
        about["left out"] = f"up to the turn it is {os.path.getsize(p) / 1e6:.0f} MB packed"
    about |= {"until": until, "MB on the disk, cards too, by cut": mb, "packed": os.path.getsize(p), "sha256": sha(p), "locked with": key()}
    i = pieces(p, to, school)
    about["pieces"] = i; json.dump(about, open(os.path.join(to, "about.json"), "w"), indent=1); shutil.rmtree(base)
    say(f"{school}: up to the {('flop', 'turn')[until - 2]}, {about['packed'] / 1e6:.1f} MB packed in {i} pieces")


# --- the evenings

class Others:
    """What lies on the N branches, read anew at every `look`."""
    def __init__(self): self.has, self.schools, self.failed, self.rows, self.came, self.ref = {}, {}, {}, {}, {}, {}

    def look(self):
        for k, branch in enumerate(BRANCHES, 1):
            try: git("fetch", "-q", REMOTE, f"+refs/heads/{branch}:refs/carried/{k}")
            except subprocess.CalledProcessError: continue
            ref, at = f"refs/carried/{k}", f"{AT}/machine-{k}-of-{N}/"
            names = [x[len(at):] for x in git("ls-tree", "-r", "--name-only", ref, at).splitlines()]
            self.ref[k] = (ref, at)
            if "has.txt" in names: self.has[k] = git("show", f"{ref}:{at}has.txt").split()
            if "school/about.json" in names:
                about = json.loads(git("show", f"{ref}:{at}school/about.json")); self.schools[about["school"]] = (k, about); self.came.setdefault(about["school"], time.time())
            if "failed.txt" in names: self.failed[git("show", f"{ref}:{at}failed.txt").split()[0]] = k
            self.rows[k] = [x[5:-7] for x in names if x.startswith("rows/") and x.endswith(".csv.xz")]
        self.came.setdefault("big", time.time())

    def done(self):
        mine = [x[:-7] for x in os.listdir(os.path.join(OUT, "rows")) if x.endswith(".csv.xz")]
        return {(x.split(".")[0], g) for x in mine + sum(self.rows.values(), []) if x.startswith(WHICH + "-") for g in x.split(".")[1].split("+")}

    def school(self, name):
        """The school's first pages, fetched and unpacked if they aren't here."""
        to = os.path.join(W, "schools", name)
        if os.path.exists(to): return
        (k, about), (ref, at) = self.schools[name], self.ref[self.schools[name][0]]; p = os.path.join(W, name + ".tar.xz")
        if about.get("locked with") != key(): raise SystemExit(f"{name} is locked with another KEY than the one here")
        whole(lambda i: git("show", f"{ref}:{at}school/{name}.locked.{i:02}", text=False), about["pieces"], name, about["sha256"], p)
        new = os.path.join(W, "schools.new"); shutil.rmtree(new, ignore_errors=True); os.makedirs(new)
        subprocess.run(["tar", "-C", new, "--no-same-owner", "-xJf", p], check=True); os.makedirs(os.path.dirname(to), exist_ok=True); os.rename(os.path.join(new, name), to); os.remove(p)


def deal(has, guesses):
    """{(table, guess): machine}. A table is one machine's for all schools: of those with its file the least busy one, the rarest file first. big-tree needs a machine that holds it too."""
    can = lambda t, *more: [k for k in sorted(has) if {"five", "patch", *more} | ({TABLES[t][0]} - {None}) <= set(has[k])]
    load, out = dict.fromkeys(has, 0), {}
    for t in sorted(TABLES, key=lambda t: (len(can(t)), -TABLES[t][1], t)):
        if not can(t): continue
        owner = min(can(t), key=lambda k: (load[k], k)); load[owner] += TABLES[t][1]
        for g in guesses:
            if g != "big": out[t, g] = owner
            elif can(t, "big"): out[t, g] = owner if owner in can(t, "big") else min(can(t, "big"), key=lambda k: (load[k], k))
    return out


def evenings():
    os.makedirs(os.path.join(OUT, "rows"), exist_ok=True); o, end = Others(), time.time() + 60 * int(os.environ.get("MINUTES", 300))
    mine = open(os.path.join(OUT, "has.txt")).read().split(); able = {"five", "patch"} <= set(mine)
    guesses = open(os.path.join(HERE, "picked.txt")).read().split() if WHICH == "counted" else [*SCHOOLS[:N], "big"]
    if WHICH == "counted": guesses = [x.split("-")[0] for x in guesses]
    if not able: return finish(o, f"without {' and '.join(sorted({'five', 'patch'} - set(mine)))} it plays no evenings")
    for word in ("five", "second", "small", "big"):
        if word in mine: cards(word)
    said = None
    while time.time() < end:
        o.look(); done = o.done(); left = [g for g in guesses if g not in o.failed or g in o.schools]
        if len(o.has) == N or time.time() > end - 60 * int(os.environ.get("MINUTES", 300)) + LATE: pairs = deal(o.has, left)
        else: time.sleep(20); continue       # everybody says first which files they hold
        todo = [(t, g) for (t, g) in pairs if (f"{WHICH}-{t}", g) not in done]
        if not todo and all(g in o.schools or g == "big" for g in left): return finish(o, "")
        there = lambda g: g == "big" or g in o.schools
        # Counted: a table's guesses all in one go.
        ready = [(t, g) for t, g in todo if there(g) and (WHICH != "counted" or all(map(there, left)))]
        own = [(t, g) for t, g in ready if pairs[t, g] == K]
        late = [(t, g) for t, g in ready if time.time() - o.came[g] > LATE and {"five", "patch", *({TABLES[t][0]} - {None}), *(["big"] if g == "big" else [])} <= set(mine)]
        now = own or late[K % max(1, len(late)):] + late[:K % max(1, len(late))]
        if not now:
            waits = f"waits for {len(todo)} pairs of table and file, schools there: {' '.join(sorted(o.schools))}"
            if waits != said: say(waits); said = waits
            time.sleep(30); continue
        table = now[0][0]; with_ = sorted({g for t, g in now if t == table}, key=guesses.index)
        for g in with_:
            if g != "big": o.school(g)
        play(table, with_)
    finish(o, "its time is over")


def play(table, guesses):
    tag = "+".join(guesses); rows = os.path.join(W, "playing"); os.makedirs(rows, exist_ok=True); name = f"{WHICH}-{table}.{tag}.csv"; f = lambda x: os.path.join(W, "files", x)
    env = os.environ | {"ROOM": os.path.join(BIN(), "examples", "room"), "OUT": rows, "SCHOOLS": os.path.join(W, "schools"), "CARDS": f("cards"), "FIVE": f("five.bps"), "PATCH": f("big.patch"), "BIG": f("big.bps"),
                        "SECOND": f("second.bps"), "SMALL": f("small.bps"), "OUTSIDE": f("out.plcp"), "OUTSIDE_CARDS": f("cards/buckets-200"), "TABLES": table, "TAG": tag}
    say(f"plays {name}")
    r = subprocess.run(["bash", os.path.join(HERE, "track.sh"), WHICH, *guesses], env=env, capture_output=True, text=True)
    if r.returncode or not os.path.exists(os.path.join(rows, name)): raise SystemExit(f"{name}: {(r.stdout + r.stderr)[-300:]}")
    subprocess.run(f"xz -T4 -6 -c {os.path.join(rows, name)} > {os.path.join(OUT, 'rows', name)}.xz.part && mv {os.path.join(OUT, 'rows', name)}.xz.part {os.path.join(OUT, 'rows', name)}.xz", shell=True, check=True)
    say(f"{name} is there"); push(f"FILES TO CARRY, {'PRACTICE, ' if WHICH == 'try' else ''}MACHINE {K} OF {N}: rows, unread")


def finish(o, why):
    text = " ".join(x for x in (why, f"failed: {' '.join(o.failed)}" if o.failed else "") if x); say("the evenings are whole" if not text else text)
    with open(os.path.join(W, "end.txt"), "w") as f: f.write(text)


def collect(to):
    o = Others(); o.look(); os.makedirs(to, exist_ok=True)
    for k, (ref, at) in o.ref.items():
        for x in o.rows[k]:
            data = subprocess.run(["xz", "-dc"], input=git("show", f"{ref}:{at}rows/{x}.csv.xz", text=False), capture_output=True, check=True).stdout
            open(os.path.join(to, f"{x}.machine-{k}.csv"), "wb").write(data)
    with open(os.path.join(to, "sizes.txt"), "w") as f:
        for name, (k, about) in sorted(o.schools.items()):
            for until, mb in about["MB on the disk, cards too, by cut"].items():
                if int(until) <= about["until"]: f.write(f"{name}-{until} {mb:.1f}\n")
    print(f"has: {o.has}; schools: {sorted(o.schools)}, failed: {o.failed}; rows: {o.rows}")


def check_key():
    if key() != KEY_IS: print("this KEY isn't this job's"); sys.exit(1)


if __name__ == "__main__":
    what = sys.argv[1]; dict(find=find, evenings=evenings, key=check_key).get(what, lambda: {"pack": pack, "collect": collect}[what](sys.argv[2]))()
