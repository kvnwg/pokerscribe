"""The dry run's job: tools/full_size/finer_job.py with one allowance. The job kills a trainer whose memory at the start isn't the tree's to a hundredth. The trainer writes only
whole big pages first and leaves out 46 to 63 MB at any size: a thousandth of the real run's 66 GB, but 1.8% of this small tree's 2.5 GB. So 32 MB are added here before the
job looks. The real check passed at real size on 26 December, and at 7.4 GB in the dry run before it."""
import sys

from tools.full_size import finer_job
from tools.full_size.finer_job import check_config, python_sources  # noqa: F401 (the rehearsal takes them from here)


class Job(finer_job.Job):
    def heard(self, x: dict) -> None:
        w = x.get("written_first")
        super().heard({**x, "written_first": {**w, "bytes": w["bytes"] + 32_000_000}} if w else x)


if __name__ == "__main__":
    finer_job.Job = Job
    sys.exit(finer_job.main())
