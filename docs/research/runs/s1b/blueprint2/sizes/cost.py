"""Sizes, memory, iterations and cost for the blueprint-2 designs (DESIGN.md, sections 4 and 5).

Usage: python3 cost.py counts.jsonl (the designs are in designs.json beside this file).
Inputs: bp2_sizes JSON lines (later lines of the same name replace earlier ones). Model
(DESIGN.md section 5):
- slots = sum over streets of actions x buckets; info sets = decisions x buckets.
- dense training memory 12 B a slot + 24 B a decision point (Mark 3: 35.46 GB, the README);
  export peak adds 2 B a slot (file) + 8 B an information set (weights); checkpoint 12 B a slot;
  strategy file 2 B a slot.
- speed: 410,000 it/s central (330,000 slow) at 144 nodes an iteration on 64 vCPUs (PLAN.md,
  Mark 3's calibration without pruning), scaled by 144 / nodes and divided by a memory factor
  m (1.0 up to 40 GB of table, 1.2 to 150 GB, 1.35 above; slow +0.15).
- iterations = r x information sets of the trained game, r = 3 and 12.
- machine: $1.60/h if the export peak is under 110 GB (128 GB machine), else $2.42/h (512 GB).
- leaf tables: two-player turn starts x 200 x 200 x 16 lanes x 4 B (f32); f16 half.
"""
import json, sys

rows = {}
for f in sys.argv[1:]:
    for l in open(f):
        d = json.loads(l)
        rows[d['name']] = d


def S(a, b):
    return sum(x * y for x, y in zip(a, b))


def design(label, name, share, buckets, turn2=None, nodes=None):
    d = rows[name]
    if share == 'exact':
        act, dec = d['actions'], d['decisions']
        t2 = d['start_nodes'][2][0]
    else:
        act, dec = d[share + '_actions'], d[share + '_decisions']
        t2 = turn2
    slots = S(act, buckets)
    sets = S(dec, buckets)
    dp = sum(dec)
    train = 12 * slots + 24 * dp
    export = train + 2 * slots + 8 * sets
    table_gb = train / 1e9
    m = 1.0 if table_gb <= 40 else (1.2 if table_gb <= 150 else 1.35)
    n = nodes or d['nodes_per_iteration_uniform']
    out = dict(label=label, slots=slots, sets=sets, dp=dp, train=train, export=export,
               ckpt=12 * slots, file=2 * slots, nodes=n, t2=t2, pre=act[0] * buckets[0],
               by=[a * b for a, b in zip(act, buckets)])
    price = 1.60 if export < 110e9 else 2.42
    for tag, base, mm in (('c', 410_000, m), ('s', 330_000, m + 0.15)):
        ips = base * 144 / n / mm
        for r in (3, 12):
            it = r * sets
            h = it / ips / 3600
            out[f'{tag}{r}_h'] = h
            out[f'{tag}{r}_usd'] = h * price
            out[f'{tag}{r}_it'] = it
    out['price'] = price
    out['ips'] = 410_000 * 144 / n / m
    return out


def show(o):
    g = 1e9
    print(f"## {o['label']}")
    print(f"  slots {o['slots']/g:.2f}B (pre {o['by'][0]/g:.3f} flop {o['by'][1]/g:.2f} turn {o['by'][2]/g:.2f} river {o['by'][3]/g:.2f}); "
          f"info sets {o['sets']/g:.2f}B; decision points {o['dp']/1e6:.1f}M; nodes/it {o['nodes']:.0f}")
    print(f"  dense {o['train']/g:.0f} GB, export peak {o['export']/g:.0f} GB, checkpoint {o['ckpt']/g:.0f} GB, file {o['file']/g:.1f} GB (u8 {o['file']/2/g:.1f})")
    if o['t2'] is not None:
        print(f"  2p turn starts {o['t2']:,}: leaf f32 {o['t2']*200*200*16*4/g:.0f} GB, f16 {o['t2']*200*200*16*2/g:.0f} GB")
    print(f"  speed {o['ips']:,.0f} it/s; r=3: {o['c3_it']/g:.1f}B it, {o['c3_h']:.1f} h ${o['c3_usd']:.0f} (slow {o['s3_h']:.1f} h ${o['s3_usd']:.0f}); "
          f"r=12: {o['c12_it']/g:.1f}B it, {o['c12_h']:.0f} h ${o['c12_usd']:.0f} (slow {o['s12_h']:.0f} h ${o['s12_usd']:.0f}); ${o['price']}/h")


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    for spec in json.load(open(os.path.join(here, 'designs.json'))):
        if spec['counts'] in rows:
            show(design(spec['label'], spec['counts'], spec['share'], spec['buckets'],
                        spec.get('turn_starts'), spec.get('nodes')))
