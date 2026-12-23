# Real six-player hands (public data) to plain lines for the learner. Reads untrusted text only with regexes.
# out: site file | six player numbers | six stacks (bb) | six shown hands or -- | board or - | actions seat:kind[:to in 1/100 bb]
import re, sys, os, glob, collections
root, out = sys.argv[1], sys.argv[2]
sites = sorted(os.listdir(root)); pid = {}; n = collections.Counter()
num = lambda x: float('inf') if x.strip() == 'inf' else float(x)
lst = lambda s: [x.strip() for x in s.split(',')] if s.strip() else []
card = re.compile(r'^([2-9TJQKA][cdhs]){2}$')
fo = open(out, 'w')
for si, site in enumerate(sites):
    files = sorted(glob.glob(os.path.join(root, site, '*', '*.phhs')))
    for fi, f in enumerate(files):
        for blk in re.split(r'(?m)^\[\d+\]\s*$', open(f, encoding='utf8', errors='replace').read())[1:]:
            d = dict(re.findall(r'(?m)^(\w+) = (.*)$', blk)); n['hands'] += 1
            if d.get('variant') != "'NT'": n['variant'] += 1; continue
            bl = [num(x) for x in lst(d['blinds_or_straddles'][1:-1])]
            if len(bl) != 6: n['not six'] += 1; continue
            an = [num(x) for x in lst(d['antes'][1:-1])]
            if any(an) or bl[2:] != [0, 0, 0, 0] or bl[1] <= 0 or not (0.3 <= bl[0] / bl[1] <= 0.6): n['blinds'] += 1; continue
            bb = bl[1]
            st = [num(x) / bb for x in lst(d['starting_stacks'][1:-1])]
            pl = re.findall(r"'([^']*)'", d.get('players', ''))
            if len(pl) != 6: n['players'] += 1; continue
            acts, board, shown, bad = [], '', ['--'] * 6, False
            for a in re.findall(r"'([^']*)'", d['actions']):
                w = a.split()
                if w[0] == 'd':
                    if w[1] == 'db': board += w[2]
                    elif w[1] == 'dh' and card.match(w[3]): shown[int(w[2][1]) - 1] = w[3]
                    continue
                p = int(w[0][1]) - 1
                if w[1] == 'f': acts.append(f'{p}:f')
                elif w[1] == 'cc': acts.append(f'{p}:c')
                elif w[1] == 'cbr': acts.append(f'{p}:r:{round(float(w[2]) / bb * 100)}')
                elif w[1] == 'sm':
                    if len(w) > 2 and card.match(w[2]): shown[p] = w[2]
                else: bad = True
            if bad or not acts: n['odd'] += 1; continue
            ids = [pid.setdefault((si, x), len(pid)) for x in pl]
            n['kept'] += 1; n[site[:14] + site[24:32]] += 1; n['shown'] += sum(x != '--' for x in shown)
            fo.write(f"{si} {fi}|{' '.join(map(str, ids))}|{' '.join('%.1f' % min(x, 9999) for x in st)}|{' '.join(shown)}|{board or '-'}|{' '.join(acts)}\n")
print(dict(n), 'players', len(pid)); print({i: s for i, s in enumerate(sites)})
