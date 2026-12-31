"""takes.py PAY: README.md, step 3, rule 1: what the cheat takes with the third answer (B3) and with the rise (B), worked out anew. PAY as in ../alone/told_cheat.py, whose paper and strikes these are.
Only one thing differs from there: the quiet hands before the gate opens are the ones counted in results/cheat.txt (300 hands less the share that ours were open), and not 10 for every name."""
import os, runpy, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bold", "safety"))
from paper import Paper

pay = sys.argv[1]
told = runpy.run_path(os.path.join(HERE, "..", "alone", "told_cheat.py"))      # its own table comes first
weak = Paper(",".join(os.path.join(pay, k) for k in ("formula", "amateur", "learned")))
papers = {1: weak, 5: Paper(os.path.join(pay, "five"))}
QUIET = {"small:1": (98.7, 98.7), "gives:6": (98.6, 98.6), "limps:3": (85.8, 88.1)}
print("\nAn evening of 300 hands, bb/100 from all of ours together; in brackets the end of the strike's error")
print("way       quiet hands, B and B3   five of ours, untold: B, B3        one of ours, told: B, B3")
for way, shares in QUIET.items():
    quiet = [round(3 * (100 - x)) for x in shares]
    cells = [told["worth"](papers, "B", ours, thought, wait=w) for ours, thought in ((5, 5), (1, 1)) for w in quiet]
    print(f"{way:9} {quiet[0]:3} and {quiet[1]:3}             {cells[0]:16} {cells[1]:16} {cells[2]:16} {cells[3]:16}")
