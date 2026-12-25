"""A table in a window of our own, where one person plays against our bots with play chips (docs/PLAY_TABLE.md).

It runs in a process of its own (``python -m app.play``) and never beside the app's screen reader: the bots at this
table remember how each player plays, and that must not happen in a program that can read a poker screen (rule 4,
docs/research/README.md). So nothing in this folder may import app.capture, app.recognition, app.vision, app.interact
or app.ui. The engine refuses the table if one of them is loaded, and a test checks it."""
