"""python3 -I bold_page.py FOLDER BASE FILE...    puts the table of `read_weak.py bold` into ../BOLDER.md, in place of the old one."""
import pathlib, subprocess, sys

here = pathlib.Path(__file__).resolve().parent
page = here.parent / "BOLDER.md"
table = subprocess.run([sys.executable, "-I", here / "read_weak.py", "bold", *sys.argv[1:]], check=True, capture_output=True, text=True).stdout
lines = page.read_text().split("\n")
first = next(i for i, l in enumerate(lines) if l.startswith("| Minus "))
last = next(i for i in range(first, len(lines)) if not lines[i].startswith("|"))
page.write_text("\n".join(lines[:first] + table.rstrip("\n").split("\n") + lines[last:]))
