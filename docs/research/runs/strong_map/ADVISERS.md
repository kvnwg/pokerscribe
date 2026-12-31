# The panel's advisers: four files that only give a second opinion

**Status, 31 December 2026, 22:27 UTC: made, checked, played by the panel ([panel/RESULTS.md](panel/RESULTS.md)), and in tonight's exam.** Since 21:17 UTC locked copies of all four small forms lie in the owner's private storage (his yes, 21:16 UTC), each under a pass of its own that stands in no file. $0, one container of four cores. They never play a hand by themselves; the bot asks them after its own thinking, and only their agreement can change a move ([README.md](README.md), [kit/RESULTS.md](kit/RESULTS.md)).

**Like you're five:** before our bot makes a doubtful move it asks four friends. They only help if they don't all make the same mistake. So each friend learned to sort the cards in its own way, and two of them learned with other bet sizes.

| Name | Tree (`../shared_tree/trees.txt`) | Card groups, their seed | Practice, its seed | Rounds | Small form, bytes | sha256 of the small form |
| --- | --- | --- | --- | ---: | ---: | --- |
| `near` | `five` | 60, 1,321,880 | 60 min, 1,321,881 | 30.5 million | 229,778,839 | 6553e8b360dfb674a0fe019c60f9fe3634ec10a98ce3d149fbf0e708b14c7cb3 |
| `elder` | `mwi-s` | 60, 1,322,183 | 35 min, 1,322,184 | 21.1 million | 179,703,088 | 83112ee50b1b970311e49048d2976e182406d04ba4098a1490696bb9e4d39c3a |
| `other` | `third` | 40, 1,322,185 | 30 min, 1,322,186 | 29.8 million | 42,390,208 | c6b5b8c682fc57dd1550cd9119ddf3fc95cde37bfeaac6141751d6f6f732432b |
| `coarse` | `five` | 12, 1,322,181 | 60 min, 1,322,182 | 27.0 million | 120,760,688 | 2b9a8acfe312dd856d0a15c2550d8666623b7ccfb82a164a6f2558e04411344c |

- `elder` and `other` are made by the recipes of the lab's strangers A and B, with card groups and practice of their own. `coarse` was added because `small`, a coarse player, is where two fine files of ours were wrong together.
- None of them is at a table of the exam: the strangers there are other files.
- Every small form says the same as the big file it was made from (`blueprint small check`: no number different).
- [advisers.sh](advisers.sh) makes all four on any machine in about 3 hours and 20 minutes. Four threads practise together, so the files are of the same kind but never the same to the byte. **An exam needs these very files,** by their sha256.
