"""The chosen files as our bot carries them (README.md, "What the next exam takes").
  carry.py make SET SCHOOLS     after the choice, once: cuts each file at its street, writes its first pages in pieces under 45 MB into chosen/ here, and chosen/chosen.json with every sha256. SET: guesses
                                joined by +, such as schoolA-1+schoolC-1. SCHOOLS: the folder with each school's first pages (kit.py: $W/schools). BIN: the programs; BIG and BIG_CARDS, if big-tree is in it
  carry.py fetch TO             on any machine: puts the pieces together, checks every sha256, unpacks into TO (which goes on if it is there) and prints the words for a council's name:
                                `stranger=...&stranger=...`. Nothing but Python and tar with xz; only big-tree's first pages, which are in no repository, are cut from BIG with BIN
Both need SCHOOL_KEY, inline only: the repository is public and these files are pieces of our bot, so they lie here locked (openssl, AES-256).
The program that plays them needs commit a620055d8 (cut files, and tables that are only a name)."""
import hashlib, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); AT, RULES, PIECE = os.path.join(HERE, "chosen"), "never-all-in+near-all-in", 44_000_000
tool = lambda *x: subprocess.run([os.path.join(os.environ["BIN"], x[0]), *x[1:]], check=True, stdout=subprocess.DEVNULL)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while part := f.read(1 << 22): h.update(part)
    return h.hexdigest()


def lock(old, new, back=False): subprocess.run(["openssl", "enc", *(["-d"] if back else ["-salt"]), "-aes-256-ctr", "-pbkdf2", "-iter", "200000", "-pass", "env:SCHOOL_KEY", "-in", old, "-out", new], check=True)


def cut(old, cards, until, d):
    """A guess's folder: first.small up to its street, the tables that it needs, and the names of the others."""
    os.makedirs(os.path.join(d, "cards")); tool("blueprint", "small", "cut", old, os.path.join(d, "first.small"), str(until))
    for i, street in enumerate(("flop", "turn", "river"), 1):
        table, name = (os.path.join(cards, street + x) for x in (".abs", ".name"))
        if i < until: shutil.copy(table, os.path.join(d, "cards"))
        elif os.path.exists(name): shutil.copy(name, os.path.join(d, "cards"))
        else: tool("abstraction-build", "name", table, os.path.join(d, "cards", street + ".name"))


def files(d): return {os.path.relpath(p, d): [os.path.getsize(p), sha(p)] for a, _, names in sorted(os.walk(d)) for x in sorted(names) for p in [os.path.join(a, x)]}


def big(until, d): cut(os.environ["BIG"], os.environ["BIG_CARDS"], until, d)


def make(set_, schools):
    if os.path.exists(AT): sys.exit(f"{AT} is there already")
    os.makedirs(AT); out = {}
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(schools))) as work:
        for guess in set_.split("+"):
            name, until = guess.rsplit("-", 1); until = int(until); d = os.path.join(work, name); assert until in (1, 2, 3)
            if name in ("second", "small", "out"): sys.exit(f"{name} judges our exams and is never carried")
            big(until, d) if name == "big" else cut(os.path.join(schools, name, "first.small"), os.path.join(schools, name, "cards"), until, d)
            out[name] = {"until": until, "street": {1: "only before the flop", 2: "up to the flop", 3: "up to the turn"}[until], "bytes": sum(x[0] for x in files(d).values()), "files": files(d)}
            if name == "big": continue
            p = os.path.join(work, name + ".tar.xz"); subprocess.run(f"tar -C {work} --sort=name --mtime=@0 --owner=0 --group=0 -c {name} | xz -T4 -6 > {p}", shell=True, check=True)
            out[name] |= {"packed": os.path.getsize(p), "sha256": sha(p), "pieces": 0}; lock(p, p + ".locked")
            with open(p + ".locked", "rb") as f:
                while part := f.read(PIECE): open(os.path.join(AT, f"{name}.locked.{out[name]['pieces']:02}"), "wb").write(part); out[name]["pieces"] += 1
    json.dump(out, open(os.path.join(AT, "chosen.json"), "w"), indent=1)
    for name, x in out.items(): print(f"{name}, {x['street']}: {x['bytes'] / 1e6:.1f} MB on the disk, {x.get('packed', 0) / 1e6:.1f} MB packed, first.small sha256 {x['files']['first.small'][1]}")


def fetch(to):
    to = os.path.abspath(to); os.makedirs(to, exist_ok=True); words = []
    for name, x in json.load(open(os.path.join(AT, "chosen.json"))).items():
        d = os.path.join(to, name)
        if not os.path.exists(d) or files(d) != x["files"]:
            shutil.rmtree(d, ignore_errors=True)
            if name == "big": big(x["until"], d)
            else:
                p = d + ".tar.xz"
                with open(p + ".locked", "wb") as f: [f.write(open(os.path.join(AT, f"{name}.locked.{i:02}"), "rb").read()) for i in range(x["pieces"])]
                lock(p + ".locked", p, back=True); os.remove(p + ".locked")
                if sha(p) != x["sha256"]: sys.exit(f"{name} came damaged, or the key is another one")
                subprocess.run(["tar", "-C", to, "--no-same-owner", "-xJf", p], check=True); os.remove(p)
            if files(d) != x["files"]: sys.exit(f"{name} isn't the file that was chosen")
        words.append(f"stranger={d}/first.small@{d}/cards@{RULES}")
    print("&".join(words))


{"make": make, "fetch": fetch}[sys.argv[1]](*sys.argv[2:])
