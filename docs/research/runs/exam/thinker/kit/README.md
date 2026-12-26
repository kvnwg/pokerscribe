# The kit: the exam of a bot that thinks, on free machines

**Status, 26 December 2026: NOT READY.** The programs run and their rule is tested. Still missing: a dry run on `big-tree` itself, the final sizes, two strangers' files on free machines, the review's last page, and the owner's yes. **No judging seed is registered or played.**

In plain words: this folder lets ten small free computers sit one exam together. Each takes a few parts, plays them, and sends back its rows without looking at them. When every part is there, one program reads them all and writes the page: passed or not, and why.

| File | What |
| --- | --- |
| `settings.json` | The bot, the tables, the sizes, the limits, every file's sha256. The seeds are empty until the owner's yes |
| `kit.sh` | One machine's work: `PART="formula-1 formula-2" bash docs/research/runs/exam/thinker/kit/kit.sh` |
| `kit.py` | Plays, packs, tells the times, and reads. `python3 kit.py plan` names the parts |
| `../../../../../../tools/exam/tests/test_thinker_kit.py` | The rule on made-up rows |

- **The bot:** `big-tree` with today's council and search under it. **Against:** the same bot without search, on the same cards.
- **The parts:** each table twice (`-1` and `-2`, on cards of their own), each strong file alone among five of the bot (`alone-...`), the two attackers, and three checks of the exam itself.
- **A stop costs one piece,** about ten minutes. The same command goes on. `kit.py pack` packs what is there at any time, so that it can be committed.
- **Nobody reads early.** `kit.py times` shows hours and never a result. `kit.py read` gives no figure until every session of every part is there, made with the same settings and the same engine.
- **It says nothing if its own checks fail:** the file under a second name must read exactly 0, a bot asked about all its hands must say the same for its own, a bot that is bad for certain must be refused, and a quick bot's changed moves must agree with its plain chips.
