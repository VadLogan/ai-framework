#!/usr/bin/env python3
"""Set up this feature/bug workflow in another project, or update it there.

  new-project.py <folder> --name "My App" --repo app:.                     one repo: the root is the code
  new-project.py <folder> --name "My App" --repo web:my-app-web --repo api:my-app-api
  new-project.py <folder> --update                                         copy the newest process files again
  new-project.py <folder> --check                                          what the project has and lacks; changes nothing

Setup never overwrites a file that exists. --update touches only the process files (not CLAUDE.md), keeps
what this project improved in them, and stops if one of them has uncommitted changes. The /new-project skill runs this and fills in the rest.
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parent
SRC = HOME / "template"
PROCESS = [".claude/agents/feature-analyst.md", ".claude/agents/feature-developer.md",
           ".claude/agents/feature-code-reviewer.md", ".claude/agents/feature-qa.md",
           ".claude/skills/feature/SKILL.md", ".claude/skills/bug/SKILL.md",
           ".claude/skills/env/SKILL.md", ".claude/skills/discover/SKILL.md", "docs/orchestration.md",
           "scripts/docs-site.py", "scripts/docs-site.html", "scripts/docs-map.js",
           "scripts/vendor/marked.min.js",
           "scripts/session-cost.py", "scripts/stage.py", "scripts/virtual-mac.py"]
VERSION = ".claude/workflow-version"  # in a project: the version and the framework commit its files came from
IGNORE = [".DS_Store", ".worktrees/", ".claude/worktrees/", ".prs/", "docs.html"]

BACKLOG = """# Backlog

Ideas and future work. One line per item, in order of priority: the top one comes next. Nothing here is planned yet.
To start an item, run `/feature new` (or `/bug` for a small fix) and tick it here with a link to `features/<id>/`.

Format: - [ ] BL-01 <idea> `[<repo>]` — <source>

## MVP

## Later

## Won't do (for now)

Listed so agents do not propose them again.
"""

BUGS = """# Bugs: inbox

Bugs that don't belong to any feature in `features/`. Bugs that do go in that feature's `bugs.md`.
IDs are global: the next one is one after the highest `B-NNN` in this file and every `features/*/bugs.md`.

Kind: bug (wrong behaviour) · inconsistency (code, UI, docs or contract disagree) · improvement (small change to existing behaviour).

| ID | Kind | Bug | Found | Status | Fix | Test |
|----|------|-----|-------|--------|-----|------|
"""

FACTS = """## Project facts

Everything specific to this product. The skills and agents in `.claude/` hold only the process and read the facts here, so a new fact goes here, not there.

### Product

{name}: TODO one sentence: what it is and for whom

### Repos

| Tag | Path | Owns | Tests |
| --- | --- | --- | --- |
{repos}

The tag is used in `Repos:`, in `tasks.md` and in worktree names.

Main branch: `{main}`{others}. Code host: {host}.

### Documents

The project's own documents. Read one when its last column fits, not all of them.

| Document | Where | Read it when | Group |
| --- | --- | --- | --- |
| Requirements | `docs/requirements.md` | writing or reviewing a spec | Product |
| TODO architecture, API, code style, setup: whatever exists | TODO | TODO | TODO Product, Technical, Running it or How we work |

### Contract

TODO what one repo implements and another depends on, and the order of changes; or "None"

### Bugs

TODO which repos have bugs, and the best way to report one

### Design

TODO what needs a design, and where designs are made

### Stack and review points

TODO language and framework versions and the file that sets them, type check and audit commands, untrusted input, real data sizes

### Safety

TODO what an agent must not run, stop, read or change on the owner's machine

### How QA tests

| What | How |
| --- | --- |
| TODO | TODO |
"""


def git(folder, *args):
    r = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def main_branch(folder):
    """The branch PRs go to: the remote's default, else main or master, else the current one."""
    remote = git(folder, "rev-parse", "--abbrev-ref", "origin/HEAD").removeprefix("origin/")
    if remote and remote != "HEAD":
        return remote
    local = git(folder, "branch", "--format=%(refname:short)").splitlines()
    return next((b for b in ("main", "master") if b in local), git(folder, "branch", "--show-current") or "main")


def at(commit, path):
    """A template file as it was in a commit of the framework, or None."""
    r = subprocess.run(["git", "-C", str(HOME), "show", f"{commit}:template/{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def base_commit(root):
    """The framework commit this project's files came from, or "" if that can't be found."""
    f = root / VERSION
    number, commit = (f.read_text().split() + ["", ""])[:2] if f.exists() else ("", "")
    if commit and git(HOME, "cat-file", "-t", commit) == "commit":
        return commit
    return next((c for c in git(HOME, "rev-list", "HEAD", "--", "template").splitlines()
                 if number and (at(c, VERSION) or b"").decode().strip() == number), "")


def merge(ours, base, theirs):
    """Three-way merge of file contents. Returns (result, had conflicts)."""
    if ours == base or ours == theirs:
        return theirs, False
    if theirs == base:
        return ours, False
    with tempfile.TemporaryDirectory() as d:
        names = [Path(d) / n for n in ("project", "before", "framework")]
        for name, data in zip(names, (ours, base, theirs)):
            name.write_bytes(data)
        r = subprocess.run(["git", "merge-file", "-p", *map(str, names)], capture_output=True)
    return r.stdout, r.returncode != 0


def stamp(root):
    number = (SRC / VERSION).read_text().strip()
    (root / VERSION).write_text(f"{number} {git(HOME, 'rev-parse', 'HEAD')}".strip() + "\n")


def check(root):
    """Print what the framework needs and whether it is there. Returns the number of missing required things."""
    missing = 0

    def line(state, what, note=""):
        nonlocal missing
        missing += state == "MISSING"
        print(f"  {state:8} {what}{': ' + note if note else ''}")

    facts = root / "CLAUDE.md"
    text = facts.read_text(encoding="utf-8") if facts.exists() else ""
    facts_text = text.partition("## Project facts")[2]
    sections = {m[1].strip(): m[2] for m in re.finditer(r"^### (.+?)\n(.*?)(?=^### |\Z)", facts_text, re.M | re.S)}
    named = re.search(r"^Main branch: `([^`]+)`(.*)", facts_text, re.M)
    repos = re.findall(r"^\| `(\w+)` \| `([^`]+)`", next((b for h, b in sections.items() if h.startswith("Repos")), ""), re.M)

    print("Required before the first feature")
    for tag, path in ([] if any(p == "." for _, p in repos) else [("root", ".")]) + repos:
        folder = root / path
        own = (folder / ".git").exists()
        ok = own and git(folder, "rev-parse", "--verify", "HEAD")
        line("ok" if ok else "MISSING", f"git repo `{path}` with a first commit")
        own_main = named and re.search(rf"in `{tag}`: `([^`]+)`", named[2])
        want = own_main[1] if own_main else named[1] if named else main_branch(folder)
        if ok and not (git(folder, "rev-parse", "--verify", want) or git(folder, "rev-parse", "--verify", f"origin/{want}")):
            line("MISSING", f"branch `{want}` in `{path}`", "Project facts names it as the main branch")
        elif ok and not named:
            line("note", f"main branch looks like `{want}`", "goes into Project facts")
    for name in ("Product", "Repos", "Documents", "Contract", "Bugs", "Design", "Stack and review points", "Safety", "How QA tests"):
        body = next((b for h, b in sections.items() if h.startswith(name)), None)
        line("MISSING" if body is None or "TODO" in body else "ok", f"Project facts, {name}", "still has TODO" if body and "TODO" in body else "")
    table = next((b for h, b in sections.items() if h.startswith("Documents")), "")
    listed = re.findall(r"^\|([^|]+)\|\s*`([^`]+)`", table, re.M)
    for name, path in listed:
        line("ok" if path.startswith("http") or (root / path).exists() else "MISSING", f"document{name.rstrip()}", path)
    if not any("requirement" in name.lower() for name, _ in listed):
        line("MISSING", "requirements", "a page on why, for whom, first version, out of scope")
    if len(repos) > 1 and not (root / "docs/contract.md").exists():
        line("check", "docs/contract.md", "needed if one repo depends on another")

    if not (root / "docs/environment.md").exists():
        line("note", "docs/environment.md", "how to load each part; agents write it when the first work is ready")
    if not (root / "scripts/stage.json").exists():
        line("note", "scripts/stage.json", "how to run a finished feature next to the stable version; agents write it when the first work is ready")
    if not (root / "docs/connections.md").exists():
        line("note", "docs/connections.md", "the map of apps, services and databases on the docs page")

    print("Framework files")
    absent = [p for p in PROCESS if not (root / p).exists()]
    old = [p for p in PROCESS if p not in absent and (root / p).read_bytes() != (SRC / p).read_bytes()]
    print("  not set up yet" if len(absent) == len(PROCESS) else f"  {len(PROCESS) - len(absent)} of {len(PROCESS)} there, {len(old)} differ from the newest version")

    skip = {"node_modules", "vendor", "build", "dist", "features", "bugs", ".git", ".claude", ".worktrees", "venv", ".venv", "Pods", "target"}
    known = {(root / p).resolve() for _, p in listed} | {root / p for p in PROCESS} | {facts, root / "backlog.md"}
    found = sorted(p for d in {root, *(root / p for _, p in repos)} for pat in ("*.md", "docs/**/*.md", "doc/**/*.md", "*openapi*", "*swagger*", "docs/**/*openapi*")
                   for p in d.glob(pat) if p.is_file() and not skip & set(p.relative_to(root).parts) and p.resolve() not in known)
    found = list(dict.fromkeys(found))
    print("Documents that Project facts doesn't list" + ("" if found else ": none"))
    for p in found[:30]:
        print("  ", p.relative_to(root))
    if len(found) > 30:
        print(f"   and {len(found) - 30} more")
    print(f"\n{'ready' if not missing else f'{missing} required things are missing'}")
    return missing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--name")
    ap.add_argument("--repo", action="append", default=[], metavar="TAG:PATH")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    root = a.folder.expanduser().resolve()
    if a.check:
        if not root.is_dir():
            sys.exit(f"{root} doesn't exist")
        sys.exit(1 if check(root) else 0)
    if root.is_relative_to(HOME):
        sys.exit("That is the framework itself.")

    if a.update:
        if not (root / ".claude/skills/feature/SKILL.md").exists():
            sys.exit(f"{root} doesn't use this workflow yet. Run without --update.")
        r = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "-uall", "--", *PROCESS, VERSION], capture_output=True, text=True)
        if r.returncode or r.stdout.strip():
            sys.exit("Commit or undo these first, the update would overwrite them:\n" + (r.stdout or r.stderr))
        base, updated, own, conflicts = base_commit(root), [], [], []
        for p in PROCESS:
            new, old = (SRC / p).read_bytes(), (root / p).read_bytes() if (root / p).exists() else None
            before = at(base, p) if base else None
            if base and before is None and old not in (None, new):  # new in the framework, but the project has its own
                conflicts.append(p)
                continue
            result, conflict = (new, False) if old is None or before is None else merge(old, before, new)
            if conflict:
                conflicts.append(p)
                continue
            if result != old:
                (root / p).parent.mkdir(parents=True, exist_ok=True)
                (root / p).write_bytes(result)
                updated.append(p)
            if result != new:
                own.append(p)
        print("updated:", ", ".join(updated) or "nothing")
        if own:
            print("kept this project's own changes in:", ", ".join(own))
        if conflicts:
            sys.exit("not updated, this project and the framework changed the same lines: " + ", ".join(conflicts)
                     + f"\nCompare with {SRC}, combine them by hand, commit, and write the framework's version and commit to {VERSION}.")
        if git(HOME, "rev-parse", f"{base}:template") != git(HOME, "rev-parse", "HEAD:template") or not base:
            stamp(root)  # else nothing new: leave the file alone
        return

    repos = {}
    for spec in a.repo:
        tag, _, path = spec.partition(":")
        inside = path and (root / path).resolve().is_relative_to(root)
        if not re.fullmatch(r"[a-z][a-z0-9_]*", tag) or tag in ("contract", "root") or tag in repos or not inside:
            sys.exit(f"Bad --repo {spec!r}: use a unique TAG:PATH, tag in lowercase letters and digits, path inside the folder")
        repos[tag] = path.rstrip("/")
    if not a.name or not repos:
        sys.exit("--name and at least one --repo are needed")
    if "." in repos.values() and len(repos) > 1:
        sys.exit("Path . means the root is the only repo; it can't be combined with others")

    if (root / ".claude/skills/feature/SKILL.md").exists():
        sys.exit(f"{root} has this workflow already. Use --update for the newest files and --check for what is missing.")
    root.mkdir(parents=True, exist_ok=True)
    kept = [p for p in PROCESS if (root / p).exists()]
    for p in PROCESS:
        if p not in kept:
            copy(p, root)

    if not kept:
        stamp(root)

    rules = (SRC / "CLAUDE.md").read_text(encoding="utf-8")
    rules = re.sub(r"^# .*", lambda _: f"# {a.name}", rules, count=1)
    table = "\n".join(f"| `{t}` | `{p if p == '.' else p + '/'}` | TODO | TODO |" for t, p in repos.items())
    folders = [root / p for p in repos.values()]
    mains = {t: main_branch(root / p) if (root / p / ".git").exists() else "main" for t, p in repos.items()}
    first = next(iter(mains.values()))
    others = "".join(f", in `{t}`: `{m}`" for t, m in mains.items() if m != first)
    remotes = " ".join(git(f, "remote", "get-url", "origin") for f in folders if (f / ".git").exists())
    host = next((h for h in ("GitHub", "GitLab", "Bitbucket") if h.lower() in remotes), "TODO" if remotes.strip() else "GitHub")
    facts = FACTS.format(name=a.name, repos=table, main=first, others=others, host=host)
    for path, text in {"CLAUDE.md": rules + facts, "backlog.md": BACKLOG,
                       "bugs/bugs.md": BUGS, "features/.gitkeep": ""}.items():
        if (root / path).exists():
            kept.append(path)
        else:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text, encoding="utf-8")

    own = root / "CLAUDE.md"
    beside = "CLAUDE.md" in kept and "## Project facts" not in own.read_text(encoding="utf-8")
    if beside:  # never edit the owner's file: leave our part beside it
        (root / "CLAUDE.workflow.md").write_text(rules + facts, encoding="utf-8")

    ignore = root / ".gitignore"
    have = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
    want = IGNORE + [p + "/" for p in repos.values() if p != "."]
    missing = [i for i in want if i not in have.splitlines()]
    if missing:
        ignore.write_text(have + ("\n" if have and not have.endswith("\n") else "") + "\n".join(missing) + "\n", encoding="utf-8")

    for d in {root, *(root / p for p in repos.values())}:
        d.mkdir(parents=True, exist_ok=True)
        if not (d / ".git").exists():
            subprocess.run(["git", "init", "-q", "-b", first, str(d)], check=True)
    print(f"ready: {root}\nkept as they were: {', '.join(kept) or 'none'}\nnext: "
          + ("add CLAUDE.workflow.md to your CLAUDE.md, delete it, and " if beside else "") + "replace every TODO in CLAUDE.md")


def copy(path, root):
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_bytes((SRC / path).read_bytes())


if __name__ == "__main__":
    main()
