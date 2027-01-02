---
name: bug
description: Report, log and fix bugs in this project's product from the root folder — wrong behaviour, inconsistencies between code, UI, docs or the contract, and small improvements to existing behaviour. Files each one under the feature it belongs to (its bugs.md in features/) or the inbox (bugs/bugs.md), stores attachments in the bug's folder, hands it to an agent on a fix/ branch with a failing-test-first rule, and ticks it off. Use this whenever the user mentions a bug, glitch, crash, something inconsistent or "this is broken / looks wrong / should be slightly different" in any part of the product, shares a recording of a problem, says "/bug", or asks which bugs are open — even if they don't say "bug".
---

# /bug

Bugs get a light path: one row in a bug list, one branch, one PR. No spec, no design, no task split. Full rationale: `docs/orchestration.md`.

**Read "Project facts" in the root `CLAUDE.md` first.** It says which repos have bugs, their paths and tests, what the contract is and what is unsafe on the owner's machine. Below, `<repo>` is the tag and `<repo path>` the path of the repo the bug is in. If the repo table has a single repo with path `.`, the root is also the code repo: specs, bugs and backlog are still edited on `main` only, and feature and fix branches hold code only.

`main` below is the project's main branch: Project facts names it, and it can have another name. PR steps use GitHub's `gh`; if Project facts names another code host, do the same there (GitLab: merge request, `glab`).

**What counts as a bug** (the `Kind` column):
- `bug`: wrong behaviour.
- `inconsistency`: code, UI text, docs, spec or contract disagree with each other.
- `improvement`: a small change to behaviour that already exists.

**Not every repo has bugs.** For one that doesn't, a change is always an improvement and goes to `backlog.md` or `/feature new`, not here. "Bugs" in Project facts says which, and how to tell where the cause is.

## Is it small enough?

It's small when all three hold:
- it touches only one repo, and that repo has bugs,
- it doesn't change the contract (other repos depend on it),
- it needs no new design.

If any fails, say which and offer `/feature new` instead. When unsure, look at the code first.

## Report

1. Get the bug: what happens, what should work instead (its goal), how to reproduce. Ask only for what's missing. If the feature's spec already says what should happen, take it from there.
2. **Use the best report there is**: "Bugs" in Project facts names it. If it isn't available, take a written description.
3. Look at the code in `<repo path>` to confirm it's real and small, and to find where it lives.
4. **Which feature?** Read the `## What` sections of `features/*/spec.md` and `features/*/*/spec.md` (sub-features of a complex feature; parents have no `bugs.md`, so file under the sub-feature); they list each feature's files. Match the files the bug touches and suggest a feature; let the user confirm. If none fits, it goes to the inbox (`bugs/bugs.md` in the root). Don't force a match — the inbox exists for bugs that aren't related to any feature.
5. **ID**: global. One after the highest `B-NNN` in `bugs/bugs.md` and every `features/*/bugs.md` (`grep -rho --include=bugs.md 'B-[0-9]\{3\}' bugs features | sort | tail -1`). Global IDs keep `fix/` branch names unique.
6. Add a row to that `bugs.md` (create it from the header below if the feature has none):

```markdown
| ID | Kind | Bug | Found | Status | Fix | Test |
|----|------|-----|-------|--------|-----|------|
| B-011 | bug | Export button stays disabled after an error. Cancel an export, and the button can't be used until you restart. Goal: after a cancel the button works again at once. | 2026-12-07 · usage | open | | |
```

   The `Bug` cell starts with one short sentence saying what the user sees: the docs page uses it as the title. Then what happens, step by step. Then `Goal:` and one sentence with what the user can do after the fix; no fix starts without it. Anything about the code comes last, after `Cause:`.

7. **Attachments.** Anything the user attaches (screenshots, videos, logs, crash reports) is copied into the bug's own folder in the root, `bugs/B-<NNN>-<slug>/`, whichever list the bug is in (inbox or a feature). Keep the original file names. Link the folder from the `Bug` cell with a path relative to that list (`[…](B-011-export-button/)` from the inbox, `[…](../../bugs/B-011-export-button/)` from a feature) and give its absolute path in the fix brief. No attachments, no folder.

`Found` is the date plus how: `review` (code review in `/feature review`, before merge), `qa` (QA in `/feature review`, before merge), `stage` (the owner while testing, before merge), `usage` (after release), `recording` (reported with a screen recording), `backfill review` (found while reading code).

The root stays on `main`; bug lists are not on a branch.

## Fix

Branch: `fix/B-<NNN>-<slug>` in `<repo path>`, in its own worktree, so the main checkout stays on `main`.

**Default — dispatch to an agent.** Start a separate Claude Code session in `<repo path>`, at `medium` effort. If its fix turns out wrong, start a new session at `high` in the same worktree with what went wrong:
- In the Claude desktop app: the session-start tool with `cwd` = `<repo path>`, a worktree, branch name `fix/B-<NNN>-<slug>`.
- Otherwise: `git -C <repo path> worktree add <root>/.worktrees/<repo>-B-<NNN> -b fix/B-<NNN>-<slug>` (add `.worktrees/` to the root `.gitignore` if missing), and give the user `cd .worktrees/<repo>-B-<NNN> && claude --effort medium "<brief>"`.

Set the row's `Fix` to the branch name. For a Mac app, `python3 scripts/virtual-mac.py status` shows where agents may test it; without an answer, ask the owner first ("Where agents test" in `docs/orchestration.md`). Brief (the agent starts cold):

```
Bug B-<NNN> (<kind>): <title> — repo: <repo path>, branch: fix/B-<NNN>-<slug>
How to work: read <root>/.claude/agents/feature-developer.md first and follow it.
Project facts: <root>/CLAUDE.md
Feature: <absolute path to the feature's spec.md>   (or "none")
What happens: ...   Goal: <what works after the fix>   Repro: ...
Start reading here: <files you found, with the functions that matter and their tests>   Attachments: <absolute path to the bug's folder, if any>
1. Write a test that fails because of this bug.
2. Fix it; the test now passes.
3. Run the tests for what you touched: <test commands from Project facts>
   <the "Safety" lines from Project facts that apply>
4. For UI bugs, attach a screenshot before and after.
   Mac app tests: <virtual | screen | not answered>   (only for a Mac app)
5. Commit on this branch only and open a PR to main with "B-<NNN>" in the title.
   Name the regression test in the PR description, and add "How to test" as "The test guide" in <root>/docs/orchestration.md says.
6. Follow "When it is ready" in <root>/docs/orchestration.md: load the stage with `python3 <root>/scripts/stage.py up B-<NNN>` and start your reply with its "Ready to test" block and the test guide.
If the fix turns out to need a contract or design change, stop and say so.
```

The failing test comes first because it proves the bug is understood and keeps it from coming back. Where a test really isn't possible (pure layout, OS crash), the PR says why and shows the before/after screenshot instead.

**Tiny fix — do it here.** For a typo, a constant or a one-line change, the user may say "fix it here". Still use a `fix/` worktree in `<repo path>`, follow its rules, run its tests, and commit there, never on `main`. Ask before pushing or opening the PR. Then follow "When it is ready" in `docs/orchestration.md`.

**The owner tests it and it isn't right:** the PR stays open. Add what they saw and the step of the test guide to the row, have it fixed on the same branch (a new session at `high`, as above), and load the stage again. Don't merge before they say it's good.

## Close

When the PR is merged (merging is the user's call):
1. Update the row: `Status` → `fixed`, `Fix` → PR or commit, `Cause: <one sentence>` at the end of the `Bug` cell, `Test` → the regression test name (or `—` with the reason).
2. **If the bug shows the spec was missing something, update the spec.** Add the missing acceptance criterion to the feature's `spec.md`, so the spec describes the feature as it really is and the next review catches a regression. Inconsistencies often end here.
3. A fixed bug never reopens a `done` feature: the feature stays `done`.
4. If the bug shows something that holds in other projects too, or an agent should have caught it, add a proposed lesson to `~/.claude/agent-knowledge/inbox.md`.
5. Correct `docs/environment.md` if the fix changed how a part is loaded, and the article in `docs/how-to/` if it changed how something is set up.
6. Follow "After the merge" in `docs/orchestration.md`: close the stage, update the stable version, load the next finished one. Then remove the worktree.

## Open bugs

If the user asks what's open: list rows with `Status` `open` from `bugs/bugs.md` and every `bugs.md` under `features/` (sub-features included), grouped by feature (inbox last), and for each check for a `fix/B-<NNN>-*` branch and PR in its repo (`gh pr list --head <branch> --state all`).
