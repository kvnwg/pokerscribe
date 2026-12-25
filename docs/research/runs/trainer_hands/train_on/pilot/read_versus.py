"""python3 -I read_versus.py FOLDER NAME... : each file's edge over the stranger, and every file against the first, deal by deal.
edge = half of (the file alone among strangers minus one stranger among five of the file), bb/100 with one standard error."""
import array, glob, math, sys

def deals(folder, name):
    out = {}
    for path in glob.glob(f"{folder}/{name}-{name}-*.f32"):
        start = int(path.rsplit("-", 1)[1][:-4])
        x = array.array("f", open(path, "rb").read())
        for i in range(len(x) // 2):
            out[start + i] = (100 * x[2 * i], 100 * x[2 * i + 1])
    return out

def mean(v):
    m = math.fsum(v) / len(v)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))

if __name__ == "__main__":
    folder, first = sys.argv[1], None
    for name in sys.argv[2:]:
        d = deals(folder, name)
        if not d:
            print(name, "no deals"); continue
        alone, other = mean([v[0] for v in d.values()]), mean([v[1] for v in d.values()])
        edge = {k: (v[0] - v[1]) / 2 for k, v in d.items()}
        e = mean(list(edge.values()))
        line = f"{name:14} edge {e[0]:+6.2f} ± {e[1]:.2f}   alone {alone[0]:+6.2f} ± {alone[1]:.2f}   the stranger alone {other[0]:+6.2f} ± {other[1]:.2f}   {len(d):,} deals"
        if first:
            both = [edge[k] - first[1][k] for k in edge if k in first[1]]
            p = mean(both)
            line += f"   minus {first[0]}: {p[0]:+.2f} ± {p[1]:.2f} (z {p[0] / p[1]:+.1f})"
        else:
            first = (name, edge)
        print(line)
