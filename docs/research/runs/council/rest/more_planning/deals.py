import csv,sys
N="B 12:2/1x|B 4x|B 4x other|12:2|12:2 other|2x 12:2|2x other|4x 12:2|4x other".split("|")
rows=[(int(r[2]),r[3:12],[float(x) for x in r[12:21]]) for f in sys.argv[1:] for r in csv.reader(open(f))]
n=len(rows); d=lambda a,b: "%.1f"%(100*sum(r[1][a]!=r[1][b] for r in rows)/n)
print(n,"open decisions; with other dice: B 4x",d(1,2),"| 12:2",d(3,4),"| deals=2",d(5,6),"| deals=4",d(7,8),"; beside 12:2: deals=2",d(5,3),"deals=4",d(7,3))
print("ms",*("%.0f"%(sum(r[2][k] for r in rows)/n) for k in range(9)))
