#!/usr/bin/env python3
"""Check that nothing in the framework is left off the list that makes it reach a project. Run: python3 tests/test_registered.py"""
import importlib.util
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("new_project", HOME / "new-project.py")
np = importlib.util.module_from_spec(spec)
spec.loader.exec_module(np)

template = HOME / "template"
commands = {str(p.relative_to(template)) for pattern in ("agents/*.md", "skills/*/SKILL.md") for p in (template / ".claude").glob(pattern)}
assert {".claude/skills/feature/SKILL.md", ".claude/skills/discover/SKILL.md"} <= commands, commands
assert commands <= set(np.PROCESS), f"setup and update don't copy: {commands - set(np.PROCESS)}"
scripts = {str(p.relative_to(template)) for p in (template / "scripts").glob("*.py")}
assert scripts <= set(np.PROCESS), f"setup and update don't copy: {scripts - set(np.PROCESS)}"
assert all((template / p).is_file() for p in np.PROCESS), [p for p in np.PROCESS if not (template / p).is_file()]

index = (HOME / "knowledge/README.md").read_text(encoding="utf-8")
packs = {str(p.relative_to(HOME / "knowledge")) for p in (HOME / "knowledge").rglob("*.md")} - {"README.md", "inbox.md"}
assert "discovery.md" in packs, packs
assert all(f"| `{p}` |" in index for p in packs), f"agents never read: {[p for p in packs if f'| `{p}` |' not in index]}"
print("ok")
