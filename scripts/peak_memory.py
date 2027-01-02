"""Run a command and print its peak memory beside the machine's limit (gen#1575).

    python scripts/peak_memory.py python -m synthetic_ecommerce_data.load_release ...

The load release builds whole catalogues on runners of 6 GB, and a build that passes the limit is
killed with no word of why. This prints ``peak memory <n> MiB of <limit> MiB`` when the command
ends, killed or not, and adds the line to the job's summary. The peak is the largest resident size
of any one process of the command; the limit is the container's, or else the machine's memory. The
exit code is the command's own, 128 plus the signal for a killed one, as a shell gives it.
"""

from __future__ import annotations

import os
import resource
import subprocess
import sys
from pathlib import Path

#: The container's memory limit in bytes, or ``max`` for none (cgroup v2).
CGROUP_LIMIT = Path("/sys/fs/cgroup/memory.max")


def limit_mib() -> int:
    """The container's memory limit, or the machine's memory when it has none, in MiB."""
    machine = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    try:
        held = CGROUP_LIMIT.read_text("ascii").strip()
    except OSError:
        held = "max"
    return (machine if held == "max" else min(machine, int(held))) >> 20


def peak_mib(peak: int, platform: str) -> int:
    """``ru_maxrss`` in MiB: macOS gives it in bytes, Linux in KiB."""
    return peak >> (20 if platform == "darwin" else 10)


def main(argv: list[str]) -> int:
    if not argv:
        print("usage: peak_memory.py <command> [<argument> ...]", file=sys.stderr)
        return 2
    code = subprocess.run(argv, check=False).returncode
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    ended = f", killed by signal {-code}" if code < 0 else ""
    line = f"peak memory {peak_mib(peak, sys.platform):,} MiB of {limit_mib():,} MiB{ended}"
    print(line)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as out:
            out.write(f"`{' '.join(argv[:3])}`: {line}\n\n")
    return 128 - code if code < 0 else code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
