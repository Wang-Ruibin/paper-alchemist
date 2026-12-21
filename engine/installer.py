"""Install the portable Agent Skill in a host's discovery directory."""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

_SKILL_ROOTS = {
    "codex": (".agents/skills", ".agents/skills"),
    "claude": (".claude/skills", ".claude/skills"),
    "gemini": (".gemini/skills", ".gemini/skills"),
    "kimi": (".kimi-code/skills", ".kimi-code/skills"),
    "opencode": (".config/opencode/skills", ".opencode/skills"),
}
AGENTS = set(_SKILL_ROOTS)


@dataclass(slots=True)
class InstallResult:
    agent: str
    scope: str
    installed: list[str]
    notes: list[str]
    dry_run: bool


def find_skill_source() -> Path:
    override = os.environ.get("PAPER_ALCHEMIST_SKILL_SOURCE")
    if override:
        candidates = [Path(override).expanduser().resolve()]
    else:
        candidates = [
            Path(__file__).resolve().parents[1] / "skills" / "paper-alchemist",
            Path(sys.prefix) / "share" / "paper-alchemist" / "skills" / "paper-alchemist",
        ]
    for candidate in candidates:
        if (candidate / "SKILL.md").is_file():
            return candidate
    raise FileNotFoundError(
        "Cannot find the Paper Alchemist skill resources. Reinstall it or set "
        "PAPER_ALCHEMIST_SKILL_SOURCE to the packaged skill directory."
    )


def portable_files(source: Path) -> list[tuple[Path, Path]]:
    """Return the canonical skill and the engine files needed by its launcher."""
    files = [(path, path.relative_to(source)) for path in sorted(source.rglob("*"))
             if path.is_file() and "__pycache__" not in path.parts]
    if (source / "runtime/engine/cli.py").is_file():
        if not (source / "runtime/requirements.txt").is_file():
            raise FileNotFoundError("The portable skill is missing its runtime requirements")
        return files

    engine = Path(__file__).resolve().parent
    candidates = (
        engine.parent / "runtime/requirements.txt",
        Path(sys.prefix) / "share/paper-alchemist/runtime/requirements.txt",
    )
    requirements = next((path for path in candidates if path.is_file()), None)
    if requirements is None:
        raise FileNotFoundError("Cannot locate Paper Alchemist runtime requirements")
    files.extend((path, Path("runtime/engine") / path.relative_to(engine))
                 for path in sorted(engine.rglob("*.py")) if "__pycache__" not in path.parts)
    files.append((requirements, Path("runtime/requirements.txt")))
    return files


def install(
    agent: str,
    scope: str,
    project_root: Path,
    home: Path | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> InstallResult:
    if agent not in AGENTS:
        raise ValueError(f"Unknown Agent Skills host: {agent}")
    if scope not in {"user", "project"}:
        raise ValueError("scope must be user or project")
    kimi_home = os.environ.get("KIMI_CODE_HOME") if agent == "kimi" and scope == "user" and home is None else None
    home = (home or Path.home()).expanduser().resolve()
    project_root = project_root.expanduser().resolve()
    source = find_skill_source()
    scope_root = home if scope == "user" else project_root
    user_root, project_root_name = _SKILL_ROOTS[agent]
    target = scope_root / (user_root if scope == "user" else project_root_name) / "paper-alchemist"
    if kimi_home:
        scope_root = Path(kimi_home).expanduser().resolve()
        target = scope_root / "skills" / "paper-alchemist"
    if target.is_symlink():
        raise ValueError("Refusing to replace a symlinked skill destination")
    if not target.resolve().is_relative_to(scope_root):
        raise ValueError("Skill destination escapes the selected installation scope")
    if target.exists() and not force:
        raise FileExistsError(f"Install target already exists: {target}. Pass --force to replace it.")
    if source.is_relative_to(target.resolve()) or target.resolve().is_relative_to(source):
        raise ValueError("Install destination overlaps the source skill")
    if not dry_run:
        files = portable_files(source)
        if target.exists():
            shutil.rmtree(target)
        for path, relative in files:
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
    return InstallResult(
        agent=agent,
        scope=scope,
        installed=[str(target)],
        notes=[
            "Reload the host's skills and select paper-alchemist.",
            "See references/platforms.md for Python setup and verification.",
        ],
        dry_run=dry_run,
    )
