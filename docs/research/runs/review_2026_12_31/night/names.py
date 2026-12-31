#!/usr/bin/env python3
"""The bots of the night kit by their full names. `python3 names.py FILE CARDS MEND` prints them; `python3 names.py check` holds them against the pages where they stand.

next, B, five: our best bots of 31, 30 and 27 December, to the letter (exam/told/FROZEN_NEXT.md, exam/braver/FROZEN_BRAVER.md, exam/thinker/FROZEN_FIVE.md)
on:            who plays on for both after a move that is priced: next's council without its plan, as in the exam
alone:         next's file with next's thinking and no council
file:          the file alone, which neither thinks nor remembers: only the chips' yardstick in a row of prices
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = {'next': 'told/FROZEN_NEXT.md', 'B': 'braver/FROZEN_BRAVER.md', 'five': 'thinker/FROZEN_FIVE.md'}
READ = 'read=never-all-in+near-all-in+tiny-first&map=1'
SEARCH = 'streets=flop+turn+river&live=98/16/s60&live-turn=48/400/s200&stop=0.004&iters=1000/1000/1000&blind=0.2&known=0.01'
KINDS = 'GTDR'
COUNCIL = 'notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat'
BRAVE = 'pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03'
PLAN = '&ahead=12:2&trust=10:0.2'
WORDS = {'next': BRAVE + '&rise=0&door=0.02&fits=10:0.2&shout=1' + PLAN + '&shared=off', 'B': BRAVE + '&rise=0.02', 'five': 'pays=0.06&credit=7.5'}
# Who was made by the same hands as the weak players of a kind (PLAN.md, part 2): the kinds of model that stay in the council without them.
LEFT = {'formula': 'TDR', 'amateur': 'GTD', 'learned': 'GR'}


def names(file, cards, mend, kinds=KINDS):
    base = f'{file}?tables={cards}&{READ}'
    out = {}
    for bot, words in WORDS.items():
        council = f'council:{base}&patch={mend}?from=1.6&kinds={kinds}&{COUNCIL}&{words}'
        own = '&unless=lost' if bot == 'next' else ''
        out[bot] = f'both:{"hands=posterior@river:" if bot == "next" else ""}{council}|over:{SEARCH}{own}@patched:blueprint:{base}|{mend}?from=1.6'
    before, after = out['next'].split('|over:')
    # The exam's third bot: only the council, without its plan, and with no thinking.
    out['on'] = before[len('both:hands=posterior@river:'):].replace(PLAN, '')
    out['alone'] = 'over:' + after
    out['file'] = 'blueprint:' + base
    return out


def check():
    ours = names('FILE', 'DIR', 'MEND')
    for bot, page in PAGES.items():
        text = open(os.path.join(HERE, '../../exam', page)).read()
        said = [x for x in text.split('\n') if x.startswith('both:')][0].strip()
        assert ours[bot] == said, f'{bot} is not the bot of {page}'
    return ours


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        check()
        print('the three bots are those of their pages, to the letter')
    else:
        for k, v in names(*sys.argv[1:]).items():
            print(k, v)
