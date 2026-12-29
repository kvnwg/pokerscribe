"""What the direct test says in words, for ../../../exam/after/prepare.py --job: what each doubling brought at full size. The figure for each candidate needs the lab too (figure.py, ../DIRECT.md)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("direct_figure", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figure.py"))
F = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(F)                     # type: ignore[union-attr]

READERS = {"early": lambda folder: [F.early(F.load(folder)), "The word on the two candidates comes from `figure.py figure`, with the lab's rows."]}
