"""Do people who are in no fit, and whose style is called solid, really win? And do the others lose?

    python solid.py FIT.pt DATA PEOPLE [--group 2]

What a style wins is learned from the people of the fit. Each unseen person's style comes from the first half of
their hands, their results from the second half. Big blinds a hundred hands before the house takes its part,
errors by person.
"""
import argparse

import numpy as np
import torch

from hands import Hands, nth
from model import Batches, Folk
from people import results
from train import Styles, fit, spread_of


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fit"), p.add_argument("data"), p.add_argument("people")
    p.add_argument("--group", type=int, default=2), p.add_argument("--threads", type=int, default=2)
    a = p.parse_args()
    torch.set_num_threads(a.threads)
    f = torch.load(a.fit, weights_only=False)
    k, hands = f["args"], Hands(a.data, a.people)
    rows = hands.rows_of(k["group"])
    wins = results(hands, rows, np.unique(hands.person[rows], return_inverse=True)[1], f["mean"].numpy().astype(np.float64))
    rows = hands.rows_of(a.group)
    people, place, count = np.unique(hands.person[rows], return_inverse=True, return_counts=True)
    late = nth(hands.person[rows]) >= count[place] / 2
    who = np.zeros(len(hands.person), dtype=np.int64)
    who[rows] = place
    net = Folk(hands.shape["BEFORE"], hands.shape["AFTER"], k["style"], k["wide"], k["traits"], bool(k["moods"]))
    net.load_state_dict(f["net"])
    styles = Styles(len(people), k["style"])
    fit(net, styles, Batches(hands), rows[~late], who, 12, 4096, 0, only="styles", told=lambda *_, **__: None)
    mean, wide = (x.detach().numpy().astype(np.float64) for x in (styles.mean, styles.wide))
    rng = np.random.default_rng(7)
    solid = np.mean([wins[0] + (mean + np.exp(wide) * rng.standard_normal(mean.shape)) @ wins[1:] >= 0 for _ in range(64)], 0)
    won = 100.0 * np.clip(hands.net[rows], -100, 100)
    print("| Chance that their style is solid | people | hands | what they won in the other half |\n| --- | --- | --- | --- |")
    for low, high in ((0.0, 0.2), (0.2, 0.5), (0.5, 0.8), (0.8, 1.01)):
        ok = late & (solid[place] >= low) & (solid[place] < high)
        if len(np.unique(place[ok])) >= 50:  # never a figure of a few people
            print(f"| {low:.1f} to {min(high, 1.0):.1f} | {len(np.unique(place[ok]))} | {ok.sum()} | {'%+.1f ± %.1f' % spread_of(place[ok], won[ok])} |")


if __name__ == "__main__":
    main()
