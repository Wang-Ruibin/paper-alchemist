#!/usr/bin/env python3
"""Run the engine supplied with the Skill, native plugin, or Python package."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> int:
    skill_root = Path(__file__).resolve().parents[1]
    portable_runtime = skill_root / "runtime"
    repo_root = skill_root.parent.parent
    if (portable_runtime / "engine" / "cli.py").is_file():
        sys.path.insert(0, str(portable_runtime))
        os.environ["PAPER_ALCHEMIST_SKILL_SOURCE"] = str(skill_root)
        from engine.cli import main as cli_main
    elif (repo_root / "engine" / "cli.py").is_file():
        # A native plugin must execute its own version, even when an older
        # standalone package is installed in this interpreter.
        sys.path.insert(0, str(repo_root))
        from engine.cli import main as cli_main
    else:
        try:
            from paper_alchemist.cli import main as cli_main
        except ImportError:
            print(
                "Paper Alchemist Python package is missing. Clone the repository and run "
                "`python -m pip install -e .` before using this skill.",
                file=sys.stderr,
            )
            return 2
    return cli_main()


if __name__ == "__main__":
    raise SystemExit(main())
