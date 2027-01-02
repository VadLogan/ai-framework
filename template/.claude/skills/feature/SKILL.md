---
name: feature
description: Manage this project's features from the root folder — write a spec (with an optional design), split it into tasks per child repo, dispatch them to agents on feature branches, track status, review and close. Use this whenever the user wants to start, spec out, plan, hand off, check on, review or finish a feature, promote a backlog item, says "/feature list|new|plan|dispatch|status|review", wants to see the features and pick one to work on, or asks what is planned, in progress or done across the repos — even if they don't say the word "feature".
---

# /feature

The root folder is the control plane for the child repos. It holds specs, designs, tasks, bugs, `backlog.md` and `docs/contract.md`; the code lives in the children. Read `docs/orchestration.md` once if you need the full rationale — this skill is the operational version of it.

**Read "Project facts" in the root `CLAUDE.md` first.** It has everything specific to the product: the repos with their tags, paths and tests, the contract and its order, which repos have bugs, what needs a design, how QA tests and what is unsafe on the owner's machine. Below, `<repo>` is a tag and `<repo path>` a path from its table. The child repos are separate git repos. If a section is missing or still says `TODO`, fill it in with the user before going on.

`main` below is the project's main branch: Project facts names it, and it can have another name. PR steps use GitHub's `gh`; if Project facts names another code host, do the same there (GitLab: merge request, `glab`).

If the repo table has a single repo with path `.`, the root is also the code repo: specs, bugs and backlog are still edited on `main` only, and feature and fix branches hold code only. Read "child repo" as that repo everywhere below.

Specs, designs, tasks, bugs and backlog stay on `main`. Only code gets branches.

Every feature has a folder `features/<id>-<slug>/` with:
- `spec.md`: the goal, what it connects to, what the feature should do; the acceptance criteria a review checks against.
- `bugs.md`: every bug found in this feature, open and fixed (format and rules: the `bug` skill). It's history, so it stays out of `spec.md`.
- `tasks.md`: how it was split and dispatched, what the checks said and how the owner tests it (new features only).
- `design.md`: optional. Points at a claude.ai design canvas (artboard paths), or at exported `design/*.png` for other sources.
- `screens/*.png`: pictures of the finished screens, saved when QA passes.

**Complex features** are split into a parent and sub-features, with the sub-features inside the parent's folder: `features/<pid>-<slug>/<id>-<slug>/`. IDs stay global, so a sub-feature is a normal feature one level down (own branch, tasks, design, bugs). The parent's `spec.md` has `Kind: parent`, `Branch: feature/<pid>-<slug>`, the shared Goal, Why and Connects to, and a `## Sub-features` table (ID · Title · Repos · Needs); it has no tasks, design or bugs of its own. **Sub-features never PR to `main`:** each is built on `feature/<id>-<slug>` cut from the parent branch, then lands on the parent branch as **one commit** `<id>: <Title>`. The parent branch stays `main` + one commit per sub-feature (rebase on `main`, never merge) and ships as one PR per repo, merged without squashing. Steps: "Branches and merging" in `docs/orchestration.md`. Sub-feature specs carry `Parent: <pid>-<slug>` and point their Why at the parent. One level only. Full format: "Complex features" in `docs/orchestration.md`. Wherever this skill reads `features/*/spec.md` or `features/*/bugs.md`, read `features/*/*/` too.

**`feature-developer` writes the code**, in whatever language the repo uses. It runs as a separate session in the code repo; the brief in `dispatch` points it to its instructions.

**Three agents check the work** (`.claude/agents/`). None of them changes files; they return a report and this session acts on it.

| Agent | When | Sends back to |
| --- | --- | --- |
| `feature-analyst` | `new`: a draft spec exists | the owner, as questions; nothing is `ready` before it says so |
| `feature-code-reviewer` | `review`: an implementation is done | the implementation session |
| `feature-qa` | `review`: the code review passed | the implementation session |

Start them with the Agent tool, and continue the same one with SendMessage for later rounds. If a type isn't available (the session is older than its file), start a general-purpose agent and tell it to follow `.claude/agents/<name>.md`. Pass their findings on as written: don't soften, drop or answer them yourself.

**The agents learn.** They read shared lessons from `~/.claude/agent-knowledge/` and end their reports with new ones. Add those to its `inbox.md` and nowhere else; `/improve-agents` decides on them with the user. When a feature is `done` and the inbox isn't empty, suggest running it.

**When to start a new session.** Not to save tokens: starting over costs as much as 20 to 50 more steps in a long session. But never go back to a session that has been idle for more than an hour, because its whole context is loaded again at full price. The state is in the files, so a new one can continue.

Specs with `Kind: as-built` (`Branch: —`) were written from existing code. They're `done` and exist so bugs in existing behaviour have a home. Treat them like any other spec.

Pick the subcommand from the user's words: `list`, `new`, `plan`, `dispatch`, `status`, `review`. If they just describe an idea, that's `new`. If they want to pick a feature to work on, or say `/feature` with nothing else, that's `list`.

## list

Goal: the user picks a feature and work on it starts, with its context loaded.

1. Read the header of every `features/*/spec.md` and `features/*/*/spec.md` (title line, `Status:`, `Repos:`, `Kind:`). Order newest first: IDs are given in sequence, so the highest ID is the most recently added. Don't sort by file dates; they change on every edit.
2. Show a numbered table: id · title · status · repos, with each parent's sub-features indented under it. Then ask which one, and stop until the user answers (the id, `10`, or a slug or title fragment all count). If several match, ask again.
3. Load the context for the chosen one: read `spec.md`, `design.md` (and the artboards or `design/*.png` it lists), `tasks.md`, `bugs.md`, whichever exist. If it came from the backlog, read that line. Then give the user a short brief: its goal, what it connects to, its status, what exists, what's missing (open questions in the spec, design not linked or images not exported, no `tasks.md`, open bugs).
4. Start the next step for its status, following that subcommand's section:
   - parent → show its sub-features table (and whether each has landed on the parent branch) with each one's status and ask which sub-feature; continue with that one.
   - `draft` → `new` from step 3: finish the spec with the user, starting from what's missing. If the draft is already complete, go straight to step 9 (analyst review).
   - `ready`, no `tasks.md` → `plan`.
   - `ready`, `tasks.md` exists → `dispatch`.
   - `in-progress` → `status` for this one feature. Tasks without `done` in `tasks.md` and no session working on them → `dispatch` the next one; all done but not checked → `review`.
   - `done` → say it's closed; bugs go through the `bug` skill, new behaviour through `new`. Ask before doing either.

## new

Goal: a `features/<id>-<slug>/spec.md` good enough that an agent with no conversation history can build it.

1. **ID**: next number after the highest folder in `features/` (3 digits). Slug: 2–4 lowercase words. Check the existing specs first, above all their `## Goal` and `## Connects to`: they say what this feature can use and which goals it shares. If the idea changes an existing feature's behaviour in a small way, it may be an `improvement` bug for that feature (`bug` skill) rather than a new feature.
2. If it comes from `backlog.md`, read that line and the section of the requirements it names. `/discover` left the feature's screens, decisions and the questions "For its spec" there: use them, and ask those questions in step 3.
   **Too big for one feature?** If it has parts that can be specced, built and reviewed on their own (each its own PRs), propose a split: a parent plus sub-features. With the user's yes, write the parent `spec.md` (`Kind: parent`, shared Goal/Why/Connects to/What, `## Sub-features` table), then run steps 3–10 for each sub-feature in `features/<pid>-<slug>/<id>-<slug>/`, adding `Parent: <pid>-<slug>` and a one-line Why pointing at the parent. A new part of an existing parent goes into that parent's folder and table.
3. Talk it through with the user, in this order, one question at a time and only what you can't infer:
   - **The goal.** Who can do what after it that they can't do today? Say it back in one sentence and get their yes before any detail. Several goals usually mean several features.
   - **What it connects to.** Propose the three lines from the specs, the requirements and `backlog.md`: what it uses, which other goals it helps, what a later feature can use from it. The user corrects them. Nothing is built for a later feature that isn't planned.
   - **The rest:** the why, what done looks like, what's out of scope.

   Get enough for a first draft; the analyst in step 9 finds the details. Check the requirements ("Documents" in Project facts) and the "Won't do" list in `backlog.md` — if the idea is on that list, say so before going on.
4. Ask: **does it need a design?** "Design" in Project facts says what does.
5. Write `spec.md`:

```markdown
# <id> <Title>
Status: draft
Repos: <repo>, <repo>
Branch: feature/<id>-<slug>

## Goal
<one sentence: who can do what after it>
## Why
## Connects to
- Uses: <feature and what it takes from it, or "nothing yet">
- Helps: <features or BL ideas with a goal this one serves too, and why, or "nothing yet">
- Others can use: <what a later feature can take from this one, or "nothing yet">
## What
## Acceptance criteria
1. <checkable statements; these are what review is done against. Their numbers are used in `## Checks`, so add new ones at the end>
## Technical design
<only if needed: data flow, contract changes>
## Out of scope
```

   What belongs in `Goal` and `Connects to`: "`spec.md`" in `docs/orchestration.md`. If a feature under `Uses` has an older spec without them, add them there too, from what it does today.

6. If a design is needed, write `design.md`:

```markdown
# Design: <id> <Title>
Source: <claude.ai design canvas link, or Figma frame>

## Screens
- `project/<Artboard>.dc.html` (01) — <screen>, <state>     (claude.ai canvas)
- design/01-<name>.png — <screen>, <state>                 (Figma or anything else)
## States
default / empty / error / loading — which apply and where
## Behaviour the pictures don't show
hover, keyboard shortcuts, Esc, animations
## Shown but not in this feature
```

   - **claude.ai design canvas** (preferred): no export. List each artboard's source path; agents read it with the Artifact tool (`action: "read"`, the canvas `url`, `path: "project/<Artboard>.dc.html"`) or with `read_file` of the `claude-artifacts` server, which gives exact copy, colours and spacing. This works for agents started from the desktop app on the owner's account, which is how `dispatch` starts them. Anyone else needs the canvas shared from its Share menu.
   - **Figma or other sources**: sub-agents may not be able to open them, so export the key screens as PNGs into `design/` and list those. The feature stays `draft` until the images exist; tell the user which screens to export.
7. If it came from the backlog, tick that line: `- [x] BL-NN ... → features/<id>-<slug>/`.
8. Create an empty `bugs.md` with the table header from the `bug` skill.
9. **Analyst review.** Start `feature-analyst` with the absolute paths of `spec.md` and `design.md` (complex feature: the parent and all its sub-features in one run, so it sees the gaps between them). Then:
   - Ask the user its blocking questions, most important first, with its options and recommendation. Group only questions that don't depend on each other.
   - Show the assumptions as one list to approve or correct, and each improvement as accept / refuse / backlog.
   - Write every answer into `spec.md` or `design.md` right away, as behaviour and acceptance criteria, not as a question-and-answer log. Put accepted improvements in the spec, later ones in `backlog.md` at their place in the order of priority, refused ones under `## Out of scope` when an agent might propose them again.
   - Send the analyst the answers and have it read the files again. Repeat until its verdict is `ready`. A question the user wants to leave open goes under `## Open questions` in `spec.md`, and the feature stays `draft`.
10. Set `Status: ready` only when `Goal` and `Connects to` are filled in, the analyst's verdict is `ready`, the user agrees the spec is complete, and, if a design is needed, it is linked by artboard path or its images are in.

## plan

Goal: `tasks.md` that says who does what, in what order, and where each task starts reading.

1. Read `spec.md` (and `design.md`). A spec without `Goal` or `Connects to` was written before they existed: agree on both with the user first (`new`, step 3).
2. Split into tasks tagged `[contract]` or `[<repo>]`. What a `[contract]` task covers and which repo it runs in: "Contract" in Project facts.
   One task = one reviewable chunk in one repo, with its own commit.
3. **Note where to start reading,** from what you already know after writing the spec: per task the files, the functions that matter, their tests and an example to follow. A few searches by name are fine. Don't start an agent for this and don't read the code here, the developer reads it anyway. Names, not line numbers: lines move. In a project without code, skip this.
4. Write `tasks.md`:

```markdown
# Tasks: <id> <Title>
1. [contract] <what> — <repo>
2. [<repo>] <what> (design/01) — <repo>
3. [<other repo>] <what> — <other repo>
Merge order: 1 → 2 → 3

## Start reading here
<repo> at <commit>. A start, not a limit.
### 2
- `src/export/writer.ts`: `writeRows`, builds the file this task extends
- `test/writer.test.ts`: its tests
- Follow: `src/import/reader.ts`, handles errors the way this should
- Spec: criteria 3–5
```

5. Update `Repos:` in `spec.md` to the repos actually touched.

## dispatch

Goal: one agent per touched child repo, working on the feature branch in its own worktree, ending with a pushed branch that is ready for `review`.

1. Spec must be `ready` and `tasks.md` must exist; otherwise say what's missing. If a Mac app is touched and `python3 scripts/virtual-mac.py status` says there is no answer yet, ask the owner where agents may test it ("Where agents test" in `docs/orchestration.md`).
2. For each repo in `Repos:`, start a separate Claude Code session in that child repo so it loads that repo's own `CLAUDE.md` and git. **Effort: `medium`**, unless the user asks for another one:
   - **In the Claude desktop app**: use the session-start tool with `cwd` = the child repo path, a worktree, and branch name `feature/<id>-<slug>`. The same branch name in every repo is what lets `status` find the work later.
   - **Otherwise**: create the worktree yourself — `git -C <repo path> worktree add <root>/.worktrees/<repo>-<id>-<slug> -b feature/<id>-<slug>` (add `.worktrees/` to the root `.gitignore` if missing) — and give the user the command to start the agent there: `cd .worktrees/<repo>-<id>-<slug> && claude --effort medium "<brief>"`.
   - **Sub-feature**: first make sure the parent branch `feature/<pid>-<slug>` exists in that repo (cut it from `main` in its own worktree and push it if not), then cut the sub-feature branch from the parent branch, not `main`.
3. **A session that stopped before its last task** (idle for more than an hour, or its context was compacted and it lost the thread): note the finished tasks as `done <commit>` in `tasks.md` and start a new session for the rest in the same worktree (`cwd` = the worktree, `use_worktree: false`). Never two at once in one worktree.
4. If a repo depends on a contract change that isn't merged yet, dispatch the repo that implements it now and hold the dependent one until that PR merges — or tell the dependent repo's agent to build against the contract text in `docs/contract.md` and wait to merge. Say which you chose.
5. The brief (the agent starts cold, so make it self-contained):

```
Feature <id> <Title> — repo: <repo>, branch: feature/<id>-<slug>
How to work: read <root>/.claude/agents/feature-developer.md first and follow it.
Project facts: <root>/CLAUDE.md
Spec: <absolute path>/features/<id>-<slug>/spec.md
Design: <absolute path>/features/<id>-<slug>/design.md — read the artboards it lists with the
Artifact tool (action "read", url, path) or read_file of the claude-artifacts server, or the
design/*.png files   (if any)
Your tasks, in this order, one commit or more for each: <only this repo's open lines from tasks.md>
Start reading here: <their lists from tasks.md>
Already on the branch: <one line per finished task with its commit, or "nothing">
Done means: acceptance criteria for your tasks are met, tests pass (<test command from Project facts>),
UI matches the design images (attach a screenshot of what you built), commits on this
branch only, branch pushed, no PR yet. Reply with the commit of each task.
Mac app tests: <virtual | screen | not answered>   (only for a Mac app)
<the "Safety" lines from Project facts that apply to this repo>
Don't edit files outside this repo, or features/, bugs/ and backlog.md in it. If the spec is unclear, ask rather than guess.
```

6. Set `Status: in-progress` in `spec.md`.
7. Add the "Project facts to add or correct" from its report to `CLAUDE.md` after checking them. "First-time steps only the owner can do" become an article ("How-to articles" in `docs/orchestration.md`).
8. When a session reports that it's done, note `done <commit>` at the end of each task's line and go on to `review` without being asked.

## status

Goal: the owner sees everything that is planned, in progress and done, then where the work in progress stands.

1. Run `python3 scripts/docs-site.py --status` in the root and show its output as it is, in a code block. It has the totals, every feature by state, the backlog ideas without a spec, and the open bugs. Don't count or retype it yourself. If the user only asked what is planned or done, stop here. For one feature, skip this step.
2. Go on with the ones under "In progress" and "Merged, not closed" only; if there are none, you're done. Read their `spec.md`: repos, branch. A parent's repo columns show its own branch and PR; its sub-features go indented under it, and a sub-feature whose commit is on the parent branch shows `landed` (check with `git log feature/<pid>-<slug> --grep '^<id>:'`). The parent stays `draft` until every sub-feature is ready, and becomes `done` when its PRs merge.
3. Look in each touched repo: does the branch exist (`git -C <repo path> branch -a --list '*feature/<id>-*'`), and is there a PR (`gh pr list --repo <owner/repo> --head feature/<id>-<slug> --state all`, owner/repo from `git remote`)? If `gh` isn't available or signed in, show branches only and say so.
4. Read `## Checks` in `tasks.md` (format in `review`). A pass on a commit that is no longer the branch tip is out of date: the branch needs `review` again.
5. Count their bug rows in `bugs.md`: open and fixed.
6. Show a table of them: id · title · one column per repo · bugs, where the repo columns say `—`, `building (2 of 4 tasks)`, `in code review`, `in QA`, `sent back (round n)`, `checked`, `PR open #n`, `merged`, and bugs says e.g. `3 fixed / 1 open`. For one that is merged but not closed, offer to close it (`review`, step 5).

## review

Goal: a branch that has passed code review and QA on the same commit, then a decision by the owner.

```
implementation ──► 1. code review ──► 2. QA ──► 3. owner ──► merge
      ▲                  │              │
      └──── findings ────┴──── bugs ────┘        every fix starts again at 1
```

Run it per repo, contract order first. It starts when an implementation session reports it's done, or when the user asks. Record each result in `tasks.md`, so another session can pick it up:

```markdown
## Checks
- <repo>: code review passed a1b2c3d (round 2) · QA sent back a1b2c3d (round 1)
- criteria: 1-6 passed · 7, 8 owner · 9 failed

## How to test
### Before you start
- <where to click, why, once or every time; or "Nothing to set up">
### Steps
1. <one action>. → <what the owner should see>.
2. <one action>. → <what they should see>. Only you: <why the agents couldn't>.
### Put it back
- <how to undo what was changed; leave it out if nothing was>
```

Keep one line per repo and one `criteria` line, with the latest result of every criterion by its number: `passed`, `failed`, `not tested`, or `owner` for what only the owner can try. `## How to test` is QA's section of the same name, written when it passes and again after a later fix; the rules are under "The test guide" in `docs/orchestration.md`. The docs page shows both, so write only what an agent reported.

1. **Code review.** Start `feature-code-reviewer` with: repo, worktree, branch, base (`main`, or the parent branch for a sub-feature), commit, absolute paths of the spec and design, the "Start reading here" lists, round. `BACK TO IMPLEMENTATION` → send back. `PASS` → QA.
2. **QA.** Start `feature-qa` with: the root path, repo, branch, commit, absolute paths of the spec and design, the "Start reading here" lists pasted in (not the path of `tasks.md`, it holds the check results), round, and for a Mac app `Mac app tests: virtual`, `screen` or `not answered`. Give it nothing from the implementer or the code review: it has to reach its own result. Without an answer yet, ask the owner first ("Where agents test" in `docs/orchestration.md`). With `screen`, tell them in one line before QA starts. If the repo needs unmerged work from another one, add the path of that worktree. `BACK TO IMPLEMENTATION` → send back. `PASS` → copy the files under "Pictures" in its report to `features/<id>-<slug>/screens/` with the names given there, after looking at each one: nothing real may be on it ("Pictures" in `docs/orchestration.md`). Then step 3.
   **Spec gaps** QA reports are questions for the owner: get the answer, put it in the spec, and send it back only if the code has to change.
   **Send back** (from either check):
   - Log wrong behaviour, with what should happen as its `Goal:` (code review findings marked `Wrong behaviour: yes`, and all QA bugs) in the feature's `bugs.md` before it's fixed, with `Found: <date> · review` or `<date> · qa` and `Fix` = the branch. It shows how much rework the feature needed. Structure and style findings get no row, and neither do findings in a repo that has no bugs (Project facts): they are only sent back.
   - Send the findings as written; don't fix them here. They go to **a new session at `high` effort** in the same worktree, with the `dispatch` brief, all findings of this round and: "Fix each finding on this branch (wrong behaviour: a failing test first), or say with evidence why it's wrong. Reply with the new commit and what you did per finding." Medium effort didn't get it right, and changing the effort of a running session loads its whole context again.
   - Exception: every finding is small and names its fix, and the session that wrote the code reported less than an hour ago. Then send them to that session as it is.
   - When it replies with a new commit, start again at 1, also after a QA bug: the fix is new code. Set the fixed rows to `fixed`, with the test, once QA has passed.
   - If it rejects a finding, give its reason to the agent that raised it. If they still disagree, the owner decides.
   - After the third time a repo is sent back, stop and show the owner what is still open. Going on is their call.
3. **PR, stage and report.** Both checks passed on the branch tip: open the PR to `main` with the feature id in the title and the goal and QA's "How to test" in the body (a sub-feature gets no PR: it lands in step 4 and is loaded with the parent's id after that). Then follow "When it is ready" in `docs/orchestration.md` without being asked, so the owner finds the feature running next to the stable version and only has to test it. The report starts with its "Ready to test" block and the test guide. Then QA's table of acceptance criteria, and what was found and fixed. Without `gh`, write the body to `.prs/<id>-<slug>-<repo>.md` and give the owner the compare link `https://github.com/<owner>/<repo>/compare/main...feature/<id>-<slug>`. Check the CI status once the PR is open; a red CI goes back like a finding.
   **The owner found a problem while testing** → log it with `Found: <date> · stage` and send it back like a QA bug. The PR stays open. Once both checks passed again, load the stage again and tell them ("The owner found a problem" in `docs/orchestration.md`).
4. Merging is the owner's decision. Merge only when the user says so, in the merge order from `tasks.md`, and never while a problem they found on the stage is open: name it instead.
   **Sub-feature that passed review** → land it (no need to wait for a merge go-ahead; nothing reaches `main`): in the parent's worktree, rebase the parent branch on `main` if `main` moved, squash the sub-feature onto it as one commit `<id>: <Title>` with the original commit subjects in the body, resolve conflicts with earlier sub-features in that commit, run the repo's tests, push (`--force-with-lease` after a rebase), then rebase still-open sibling branches onto the new tip. Later fixes go into that sub-feature's commit with `--fixup` + `rebase --autosquash`. Delete the sub-feature branch and worktree, and set its `Branch:` to `feature/<id>-<slug> → feature/<pid>-<slug>`. When the last sub-feature in a repo has landed, open the parent's PR from `feature/<pid>-<slug>` to `main` (title `<pid>: <Title>`, body lists the sub-feature commits); the owner merges it by rebase or merge commit, never squash.
5. When all PRs are merged: follow "After the merge" in `docs/orchestration.md` (close the stage, update the stable version, load the next finished one), set `Status: done` (for a parent: on it and every sub-feature), correct `Connects to` to what was really built, in this spec and in the ones it names, delete the feature branches (remote and worktrees), tick related lines in `backlog.md`, and update the root documents in Project facts that this feature made untrue, `docs/environment.md` included, and `docs/connections.md` if it added, removed or reconnected an app, service, database or outside service ("Map of the system" in `docs/orchestration.md`; create it if it is missing).
6. Bugs found after that go to this feature's `bugs.md` through the `bug` skill; they get their own `fix/` branches and never reopen the feature.
