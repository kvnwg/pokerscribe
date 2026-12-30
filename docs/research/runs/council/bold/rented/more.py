"""For paper.sh: somebody who comes back under a new name after so many hands, so that every name brings a fresh credit, and the two forms that play by the average. ROWS: the folder with the rows."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "safety"))
import paper as Q  # noqa: E402

p = Q.Paper(os.path.join(os.environ["ROWS"], "safety", "pay", "five"))
U, D, A = "strike=0.364/0.085,books=0.092/0.013", "=1.031/0.120", "=1.632/0.218"
FORMS = [Q.form_of(x) for x in (f"today-0.06,pays=0.06,{U}", f"agreed-0.19,pays=0.06,{U},bold=0.19:1,strike2{D},books2=0.120/0.020", f"V2-0.19,pays=0.19,strike{D},books=0.120/0.020,credit=5",
                                f"bold-average,pays=0.06,{U},bold=0.24:2,strike2{A},books2=0.081/0.039", f"average-0.24,pays=0.24,strike{A},books=0.081/0.039")]
print("# new names, five of ours: bb/100 for one who leaves after so many hands and comes back")
for f in FORMS[:3]:
    print(f["name"], *(f"{h}: {t[0, 0]:+.0f} (+{t[:, 0].max():.0f})" for h in (5, 10, 20, 30, 50, 100, 300) for t in [p.best(f, hands=h)]), sep="  ")
print("# the two forms that play by the average, five of ours")
for f in FORMS[3:]:
    print(Q.tell(f, f["credit"], p.worth(f)[0]))
