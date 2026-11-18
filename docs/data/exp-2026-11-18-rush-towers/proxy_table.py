"""One line an arm on the replay proxy, from proxy.sh's csv files (the study's tables.py does the reading: the scripts
changed, the HP to knights on turns 0-49 there, our first release, the dealt damage, the script's end, the first
contacts with one own tower or none, the deaths, and the HP of turns 0-49 over all scripts).

Usage (from the repository root of the worktree):
  python -B -I docs/data/exp-2026-11-18-rush-towers/proxy_table.py OUT.txt PROXY.csv [PROXY.csv ...]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "study-2026-11-17-after-v20"))
import tables as T  # noqa: E402


def main():
    out, paths = sys.argv[1], sys.argv[2:]
    lines = T.proxy(paths)
    lines[0] = ("The experiment's arms on the replay proxy (docs/data/exp-2026-11-18-rush-towers/proxy.sh, proxy_table.py): the Gold scripts of v11-v19, "
                "paired with v20 by script.")
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
