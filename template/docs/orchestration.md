# Orchestration: how the root manages features and bugs

The root folder is the control plane. It holds product decisions, feature specs, designs, bugs and the backlog, and hands implementation tasks to agents working in the code repos.

This document describes only the process and is the same in every project that uses it. Everything about this product (repos, contract, tests, safety) is in "Project facts" in `CLAUDE.md`. The examples below come from a project with two repos, `app` and `api`.

## Repos

- **Several repos:** the root has no product code. Each child repo is a separate git repo with its own `CLAUDE.md`, ignored by the root repo.
- **One repo:** the root is the code repo (path `.` in Project facts). Specs, bugs and backlog are edited on `main` only; feature and fix branches hold code only.

**The contract** is what one repo implements and another depends on, such as an API or a file format. It is written down in `docs/contract.md`. Any feature that changes it goes in this order: contract → the repo that implements it → the repos that depend on it. A project with one repo may have none.

## Root layout

```
backlog.md                  ideas, not planned yet
bugs/
  bugs.md                   inbox: bugs not related to any feature
  B-<NNN>-<slug>/           attachments of any bug, inbox or feature (screenshots, logs, videos)
docs/                       requirements, implementation plan, contract.md, environment.md, connections.md, this file
docs/how-to/<slug>.md       answers to "how do I…", such as the first iPhone build, one article each
scripts/rebuild-<tag>.sh    rebuilds and opens a native app
scripts/stage.json          how the stage builds and starts each part
features/
  <id>-<slug>/
    spec.md                 goal, what it connects to, acceptance criteria, status
    design.md               optional: design source, screens, states, behaviour
    design/*.png            optional: exported screens, only for non-claude.ai designs
    screens/*.png           pictures of the finished screens, see "Pictures"
    tasks.md                tasks split by repo, in merge order, and how to test the result
    bugs.md                 every bug found in this feature, open and fixed
  <id>-<slug>/              parent of a complex feature (see "Complex features")
    spec.md                 shared why, the split, order between sub-features
    <id>-<slug>/            sub-feature: same files as any feature
.claude/skills/             /discover, /feature, /bug, /env
.claude/agents/             feature-analyst, feature-developer, feature-code-reviewer, feature-qa
CLAUDE.md                   rules, and "Project facts": everything product-specific the skills and agents need
```

All of this lives on `main`. Only code gets branches. In this document `main` is the project's main branch; Project facts gives its real name and the code host.

## Files

### Yours: what a project needs

The framework doesn't replace the project's documentation. It reads it, in the format it already has, through "Project facts" in `CLAUDE.md`. `/new-project` writes the missing ones with you; `new-project.py <folder> --check` shows what is there.

| File | Needed | What it holds |
| --- | --- | --- |
| A git repo with a first commit | before anything | Branches and worktrees are cut from it |
| `CLAUDE.md`, "Project facts" | before the first feature | Product, repos with test commands, main branch, list of documents, stack, safety, how QA tests. No `TODO` left |
| Requirements (`docs/requirements.md` or your own file) | before the first feature | Why, for whom, the first version, what is out of scope, open questions. One page is enough |
| `docs/contract.md` | when one repo depends on another | The API or format between them |
| Design | before a feature with new screens is `ready` | A design canvas, or pictures of the main screens |
| Architecture, API description, code style, decisions | if you have them | Listed under "Documents" in Project facts with when to read each. Agents follow them and correct what a change makes untrue |
| As-built specs | optional, for existing code | What the app does today, so its bugs have a home |

A new project starts with the first three; `/new-project` creates the folders and `/discover` fills them (see "Discovery").

### Produced at setup

| File | Holds | Changed by |
| --- | --- | --- |
| `.claude/agents/feature-*.md` | the four agents | `--update`, or you: an update keeps your improvements, `/cofio share` sends them to all projects |
| `.claude/skills/discover/`, `feature/`, `bug/`, `env/` | the commands | the same |
| `docs/orchestration.md` | this document | the same |
| `scripts/docs-site.py`, `.html`, `scripts/docs-map.js`, `scripts/vendor/marked.min.js` | builds the docs page with the map of the system; `--status` prints every feature by state | `--update` only |
| `scripts/stage.py` | loads finished work next to the stable version, see "Stage" | `--update` only |
| `scripts/virtual-mac.py` | the virtual Mac agents test Mac apps in, see "Where agents test" | `--update` only |
| `.claude/workflow-version` | the framework version this project has | `--update` only |
| `scripts/session-cost.py` | shows the cost per branch | `--update` only |
| `CLAUDE.md` | rules and "Project facts" | you and the agents' reports |
| `backlog.md`, `bugs/bugs.md`, `features/` | empty lists to start with | the commands, or you |
| `.gitignore` | adds the temporary folders below | setup |

Setup never overwrites a file that exists.

### Produced while you work

| File | Written by | When |
| --- | --- | --- |
| Requirements with a numbered section per feature, `backlog.md` in build order | `/discover`, with your answers | at the start, for a new part, or when a design changed |
| `features/<id>-<slug>/spec.md` | `/feature new`, with your answers | first; the status in it changes until `done` |
| `features/<id>-<slug>/design.md`, `design/*.png` | `/feature new` | only if the feature needs a design |
| `features/<id>-<slug>/screens/*.png` | `/feature review`, from QA | when QA passed a feature that adds or changes a screen |
| `features/<id>-<slug>/tasks.md` | `/feature plan`, then `dispatch` and `review` | tasks, where to start reading, check results, how to test it |
| `features/<id>-<slug>/bugs.md` | `/feature new`, `/feature review`, `/bug` | empty at first, then every bug found in the feature |
| `bugs/B-<NNN>-<slug>/` | `/bug` | only if you attach something |
| `docs/environment.md`, `scripts/rebuild-<tag>.sh` | agents, see "Environment guide" | when the first work is ready, or at setup; corrected when a command changes |
| `docs/how-to/<slug>.md` | agents, see "How-to articles" | when the owner asks how to set up or do something, or finished work needs first-time steps; corrected when it was tried |
| `scripts/stage.json` | agents, see "Stage" | when the first work is ready, or at setup; corrected when a part changes |
| `docs/connections.md` | agents, see "Map of the system" | at setup or when the first feature is done; corrected when a part or connection changes |
| Code, tests, corrected documents | the developer, on a branch | reach the main branch with a PR |
| `docs.html`, `.worktrees/`, `.prs/` | scripts and agents | temporary, ignored by git |

Outside the project, shared by all of them: `~/.claude/skills/` (`/new-project`, `/improve-agents`, `/cofio`) and `~/.claude/agent-knowledge/`.

## Discovery

`/discover [design link, files, notes]` is the first step: of a project, of a new part of it, or after a design changed.

```
design + documents + code ──► analyst ──► questions ⇄ owner ──► requirements, Project facts ──► feature list ──► /feature new
                                 ▲                                         │
                                 └──────────── checks the answers ─────────┘
```

1. The **analyst** reads everything with the knowledge pack `discovery.md` and reports contradictions, ranked questions, assumptions and a proposed feature list. It changes nothing.
2. The session asks the owner **one decision at a time** and saves each answer at once in the document it belongs to. Stopping loses nothing: the rest stays under "Open questions", and the next `/discover` goes on there.
3. The analyst checks what the answers opened up, until no blocking question is left.
4. The owner approves the **feature list**. Each line in `backlog.md` names its section in the requirements (`requirements 4.2`), which holds the feature's screens, decisions and the questions for its spec.

It asks only what changes which features exist, their order, the first version, or something several features share. Details of one feature wait for `/feature new`.

## Backlog

`backlog.md`: one line per idea, tagged with a repo (`[app]`), `[contract]` or `[root]`, with its source (requirements doc or `proposal`). It also keeps a "Won't do (for now)" list so agents do not propose those items again.

The order of the lines is the priority: the top one comes next. Put a new idea where it belongs, not simply last, and move a line when the owner changes the order. The docs page numbers the ideas in this order. It also shows the part of the document the source names, so write the section: `requirements 3.2`.

To start an item: `/feature new` (or `/bug` for a small fix), then tick the backlog line with a link to the feature folder.

## Features

### `spec.md`

```markdown
# 012 Export report
Status: draft | ready | in-progress | done
Repos: app, api
Branch: feature/012-export-report

## Goal
A shop owner sends a report to their accountant without copying numbers.
## Why
## Connects to
- Uses: 008 Reports, the finished table
- Helps: 015 Monthly email, the same goal: less work at the end of the month
- Others can use: the export file, the progress window
## What
## Acceptance criteria
## Technical design      (only if needed: data flow, contract changes)
## Out of scope
```

**Goal:** one sentence that says who can do what after it. Not how it is built, and not the title again. `Why` keeps the reason. At least one acceptance criterion proves that the goal is reached.

**Connects to:** how the feature fits the rest of the app, so the next one starts from what is there. Always the three lines, with `nothing yet` where that is the answer. Name a feature by its number and an idea by its `BL` number.

- `Uses`: what it takes from features that exist or have to come first.
- `Helps`: other features and ideas that serve the same goal, or that become easier after this one, and why.
- `Others can use`: what a later feature can take from this one (a screen, a function, a file, data, an API), in words the owner understands. Only what this feature makes anyway: the line adds no work for something nobody planned.

Every new feature starts by reading these two sections in the specs that exist. A feature isn't `ready` without them, and when it is `done` they are corrected to what was really built. An older spec gets them when a new feature uses it.

### Design (optional)

Used when a feature changes UI. What counts is in Project facts.

- `design.md`: link to the source (Figma frame or claude.ai artifact), one line per screen and state (default, empty, error, loading), behaviour the picture cannot show (hover, shortcuts, Esc), and what the design shows but this feature does not build.
- claude.ai design canvas (preferred): no export. `design.md` lists each artboard's source path (`project/<Artboard>.dc.html`) and agents read it with the Artifact tool, or `read_file` of the `claude-artifacts` server. This works for agents dispatched from the desktop app on the owner's account.
- `design/*.png`: exported key screens, only for sources a sub-agent can't open (Figma and others). The link stays the source of truth.
- A feature that needs a design stays `draft` until its artboards are listed or its images are in.
- Text output (a command, a skill) goes in `design.md` as a text example.

### Pictures

`features/<id>-<slug>/screens/` shows what was really built. The docs page puts these pictures on the feature and on its app, so the owner sees how the product looks without starting it.

- One picture per screen that the feature adds or changes, in its usual state, as QA saw it on the commit that passed. Not one per state: those are in the design.
- Name: `<repo>-<screen>.png`, such as `app-report-list.png`. The same screen keeps its name in every feature: the app then shows only the newest one.
- Only invented data: no real names, messages, accounts or keys. "Safety" in Project facts also counts for taking them.
- `/feature review` copies them from QA's report when QA passes. A feature without a screen has no folder.
- The owner asks for pictures of a feature or an app that has none: start it with sample data as "How QA tests" in Project facts says, take them from what is on `main`, and put them in the newest finished feature that changed the screen.

### `tasks.md`

```markdown
1. [contract] Add `GET /reports/{id}/export`    — api repo
2. [api] Build the export file                  — api repo
3. [app] Export button and progress (design/01) — app repo
Merge order: 1 → 2 → 3

## Checks
- api: code review passed a1b2c3d (round 1) · QA passed a1b2c3d (round 1)
- app: code review passed d4e5f6a (round 2) · QA passed d4e5f6a (round 1)
- criteria: 1-6 passed · 7 owner

## How to test
### Before you start
- System Settings → Privacy & Security → Accessibility: switch My App on. Once. Without it the app can't read the selected text.
### Steps
1. Open Reports and click Export. → A progress window opens.
2. Click Cancel. → The Export button is active again.
3. Export a report from your own account. → The file opens in Excel. Only you: the agents have no account with real data.
### Put it back
- Delete the exported file.
```

`/feature review` writes the last two. The numbers under `criteria` are the acceptance criteria in the order of the spec. How to write the steps: "The test guide" under "Stage". Older files have a list `## For the owner` instead, which the docs page still shows.

### Complex features

A feature is complex when it has parts that can be specced, built and reviewed on their own, each ending in its own PRs (payments: API, checkout, receipts, refunds). Split it into a **parent** and **sub-features**, and keep the sub-features in the parent's folder:

```
features/022-payments/
  spec.md                   parent
  023-payments-api/         sub-feature
  024-checkout/
  ...
```

- **IDs stay global.** The parent and each sub-feature take the next free ID, so `feature/<id>-<slug>` and `fix/` names stay unique. A sub-feature is a normal feature one level down, except for how it merges (below).
- **The parent has no tasks of its own.** Its `spec.md` has `Kind: parent` and `Branch: feature/<pid>-<slug>` (the branch its sub-features land on), but no `tasks.md`, no `bugs.md`, no design of its own. It holds what the sub-features share, written once:

```markdown
# 022 Payments
Kind: parent
Status: in-progress          (draft until every sub-feature is ready; done when its PRs merge)
Branch: feature/022-payments

## Goal
## Why
## Connects to
## What
## Sub-features
| ID | Title | Repos | Needs |
| 023 | Payments API | api | — |
| 024 | Checkout | app | 023 |
## Out of scope
```

- **Sub-feature specs** add `Parent: <id>-<slug>` under the title and replace the shared `## Why` with one line pointing at the parent. Their `Goal` is their own part of the parent's goal, and their `Connects to` names their sister parts too. Everything else (`What`, acceptance criteria, `tasks.md`, `design.md`, `bugs.md`) is per sub-feature.
- **Order between sub-features** lives in the parent's `Needs` column; order inside one lives in its `tasks.md`.
- Bugs go to the sub-feature whose files they touch.
- A sub-feature is not split again: one level only.

#### Branches and merging

Sub-features never go to `main` on their own. They land on the parent's branch, one commit each, and the parent ships as one PR per repo.

```
main ── 023: Payments API ── 024: Checkout … ── 026: Refunds    feature/022-payments
```

1. **Parent branch.** `feature/<pid>-<slug>`, cut from `main` in each repo any sub-feature touches, in its own worktree. It is created at the first dispatch.
2. **Sub-feature branch.** `feature/<id>-<slug>`, cut from the parent branch (not `main`), in its own worktree. The agent commits as usual and ends by pushing the branch. It opens **no PR**.
3. **Review** the sub-feature branch with code review and QA (`/feature review`), as for any feature.
4. **Land it: one commit per sub-feature.** Squash the sub-feature onto the tip of the parent branch as a single commit, `<id>: <Title>`, whose body lists the original commit subjects. Land in the parent's `Needs` order. If it conflicts with sub-features landed earlier, resolve it in this commit.
5. **Fixes later** (review comments, a test broken by a later sub-feature) go into that sub-feature's commit (`git commit --fixup` + `rebase --autosquash`), not as extra commits. A change that belongs to no sub-feature means the split is wrong: add a sub-feature.
6. **Keep up with `main` by rebasing, never by merging,** so the branch stays `main` + one commit per sub-feature. Push with `--force-with-lease`, then rebase any sub-feature branches still in progress onto the new parent tip.
7. **Run the repo's tests** on the parent branch after every landing and every rebase.
8. **One PR per repo** from the parent branch to `main`, opened when the last sub-feature in that repo lands (or earlier as a draft). Merge it so the sub-feature commits stay (rebase, or a merge commit), never squashed. Contract order still applies between repos.
9. **Clean up.** After landing, delete the sub-feature branch and worktree. Its spec says `Branch: feature/<id>-<slug> → feature/<pid>-<slug>`.
10. **Done.** Sub-features and the parent all become `done` when the parent's PRs merge.

### Workflow

1. **`/feature new`**: agree on the goal and what it connects to, talk the feature through, write a draft `spec.md`. Ask whether it needs a design; if yes, create `design.md`. Then the **analyst** reviews both, the owner answers its questions, and this repeats until nothing is open. Only then is the status `ready`.
2. **`/feature plan`**: split into `[contract]` and `[<repo>]` tasks with the contract first, decide which repos are touched, and note where each task starts reading.
3. **`/feature dispatch`**: for each touched repo, create the feature branch as a worktree and start a separate Claude Code session there with a short brief: link to the spec (and design), its tasks, where to start reading, what done means. Set status `in-progress`.
4. **`/feature review`**: starts when an implementation session is done. The **code reviewer** checks the branch, then **QA** tests it. Whatever they find goes back to implementation, and the fix goes through both again. When both pass on the same commit, the PR opens (see "Checks by separate agents").
5. **Merge** PRs in the order from `tasks.md` once the owner says so, delete the branches, set status `done`.
6. **`/feature status`**: lists every feature and backlog idea by state (`scripts/docs-site.py --status`), then checks branches and PRs in the child repos for the ones in progress.

The skills live in `.claude/skills/feature/` and `.claude/skills/bug/`.

### The developer agent

`feature-developer` builds features and fixes bugs in any language. Its instructions hold only the way of working; the language, version, conventions and commands come from "Project facts" and the repo's own files. It runs as a separate session in the code repo, and its brief points to its file.

### Keeping cost down

Every step of a session sends the whole conversation again, at a low cached price, and each file or command output that was read stays in it. In 64 coding sessions measured in December 2026, that re-sending was 37% of the cost, newly read content 25%, written output 20%, loading a lost context again 13%, and the shared instructions and lessons under 2%.

- **Medium effort first, high for what is sent back.** Code review and QA are the signal that medium wasn't enough. Anthropic's published tests show about a quarter less cost per task for medium. Effort is chosen when a session starts, because changing it later loads the whole context again.
- **Don't go back to a session after more than an hour.** Its context is loaded again at full price; a new session continues from the files.
- **Small outputs.** Search, then read those lines; long command output goes to a file, and only the result and the failures are read.
- **Not worth it:** a new session for every task. Calculated on the same 64 sessions it would have cost 25 to 38% more, because every start reads the instructions and the code again. An agent that only searches for the files to read didn't pay off either: in a trial on one past bug it added $0.67 to a $1.18 fix, and the developer read just as much.

`python3 scripts/session-cost.py` shows sessions, longest context and cost per branch.

### How the agents get better

There is one agent per role, not one per language. What is specific to a language or platform is in shared knowledge packs, `~/.claude/agent-knowledge/`, which all projects use.

```
agent reads the packs → works → proposes lessons → inbox → /improve-agents → owner approves → packs
```

Agents never change the packs themselves: a wrong lesson would mislead every agent in every project. `/improve-agents <name>` builds or refreshes a pack for a language, platform or framework from its official documentation, and `/improve-agents <link>` learns from an article, checked against that documentation. The folder's `README.md` has the index and says where a lesson goes.

### Checks by separate agents

Whoever wrote a spec or the code can't see what they took for granted, so three agents with their own context do it. They live in `.claude/agents/`, run as subagents of the root session, and only report: the root session passes the findings on.

| Agent | Reads | Checks | Result |
| --- | --- | --- | --- |
| `feature-analyst` | spec, design, contract, requirements, related specs, current code; in `/discover` the whole product | the goal and what the feature connects to; what an implementer would have to guess: flow, states, contradictions, limits, criteria nobody can check; proposes improvements | questions with options and a recommendation, for the owner |
| `feature-code-reviewer` | spec, design, the diff and the code around it | architecture, structure, correctness, security and vulnerabilities, current language and frameworks, algorithms, view quality, tests | `PASS`, or findings for the implementation session |
| `feature-qa` | spec and design first, code only to drive the app; never the implementer's report or the code review | every acceptance criterion and design state, in its own worktree, with its own tests | `PASS`, or bugs with steps for the implementation session |

```
new ──► analyst ⇄ owner ──► ready ──► plan ──► dispatch ──► implementation ──► code review ──► QA ──► PR ──► owner merges
                                                                 ▲                  │           │
                                                                 └──── findings ────┴── bugs ───┘
```

- A fix is new code: after any send-back the branch starts again at code review. A pass counts only for the commit it was given on; `## Checks` in `tasks.md` records it.
- Notes and matters of taste never send a branch back. After the third send-back of a repo the owner decides how to go on.
- The developer and QA open nothing on the owner's screen, unless the owner chose that ("Where agents test"). QA writes the test guide for the owner and marks the steps nobody could check.
- Bugs (`fix/` branches) keep their light path: failing test first, no analyst, code review or QA agent.
- What passed is loaded on the stage, next to the stable version, and the owner is told what to try ("Stage"). A problem they find is fixed in the same PR.

## Branches

- Every feature gets its own branch **`feature/<id>-<slug>`**, with **the same name in every child repo it touches**.
- Each branch is a git worktree, so the main checkout stays on `main` and features can run in parallel. In the Claude desktop app the session creates it; otherwise it goes in `.worktrees/` in the root (gitignored).
- Agents commit only to their branch and push it. A feature's PR to `main` opens after code review and QA; a sub-feature gets no PR and lands on the parent's branch as one commit (see "Complex features").
- PRs merge in contract order (the repo that implements the contract first).
- Bugs use `fix/B-<NNN>-<slug>`.
- Specs, designs, tasks, bugs and backlog stay on `main`.

## Bugs

Which repos have bugs is in Project facts. In the others every change is an improvement and goes through the backlog or a feature.

Kinds: `bug` (wrong behaviour), `inconsistency` (code, UI, docs, spec or contract disagree), `improvement` (small change to existing behaviour).

A bug is "small" when it touches only one repo, does not change the contract and needs no new design. Otherwise `/bug` suggests turning it into a feature.

**Where bugs live:** in the feature they belong to, `features/<id>-<slug>/bugs.md`. Bugs not related to any feature go to the inbox, `bugs/bugs.md` in the root. Anything attached to a bug is stored in its own folder in the root, `bugs/B-NNN-<slug>/`, whichever list the bug is in, and linked from the row. IDs are global (`B-NNN` across all lists), so `fix/` branch names stay unique.

```markdown
| ID    | Kind  | Bug                                | Found              | Status | Fix                | Test                          |
|-------|-------|------------------------------------|--------------------|--------|--------------------|-------------------------------|
| B-014 | bug   | Total is wrong with two discounts  | 2026-12-10 · review| fixed  | app PR #41         | CartTests.twoDiscounts        |
| B-017 | bug   | Export button stays disabled. Cancel an export. Goal: it works again right after a cancel | 2026-12-15 · usage | open   | fix/B-017-export   |                               |
```

`Bug`: first one short sentence with what the user sees, then what happens, then `Goal: …` with what works after the fix, then `Cause: …` once it is known. Older rows have no goal; they stay valid.

`Found`: date plus `review` (code review, before merge), `qa` (QA, before merge), `stage` (the owner, before merge), `usage` (after release), `recording` (reported with a screen recording) or `backfill review` (found while reading code).

Rules:
- Bugs found during `/feature review` and on the stage are logged too, so the list shows all rework, not only bugs after release.
- A bug that shows the spec was missing something adds that acceptance criterion to the spec.
- A fixed bug never reopens a `done` feature; it has its own `fix/` branch and PR.
- `/feature status` shows the open bugs per feature, and the fixed ones too for work in progress.

**As-built features.** A project that existed before this workflow gets specs written from its code (`Kind: as-built`), so bugs in what was built earlier have a home.

`/bug` flow:

1. **Report** in a sentence or two, or in the way Project facts calls the best report.
2. **File** it under its feature (matched by the files it touches) or the inbox.
3. **Dispatch** to a session in the bug's repo on `fix/B-<NNN>-<slug>` with a short brief.
4. The agent **writes a failing test that reproduces the bug first**, then fixes it, then runs the tests (commands: "Project facts" in `CLAUDE.md`). For UI bugs, a screenshot before and after.
5. PR in that repo; the root marks the row `fixed` with the PR and the regression test.

A one-line fix (typo, constant) can be done directly from the root session, still on a `fix/` branch in the bug's repo and following that repo's `CLAUDE.md`.

## Environment guide

`docs/environment.md` tells the owner how to load and reload each part of the product, with exact commands. `/env` shows it. It lives on `main` like the specs, with the rebuild scripts, and is listed under "Documents" in Project facts.

**Agents create it, nobody has to ask:** `/new-project` when there is something to launch, otherwise the first time work is ready (below).

### Writing it

Take the commands from the project's own files: manifests, build and deploy config, CI, scripts, readme. Ask the owner only what those don't say. Never invent a command, a host or a name; if something is unknown, write what is missing. One section per part and environment (`local`, `staging`, `production`), and none for an environment the project doesn't have:

````markdown
## Backend: production

> Live users see this at once.

**Load a new version**, in `my-app-api/`:

```bash
<command>
```

Why: <one line per command: what it does and why it is needed>

**Reload the same version**, in <folder>:

```bash
<command>
```

Why: <one line>

**Check it worked:** <a command and its expected answer, or what to look at>

**Undo:** <command, or "No way back: ...">

Not tried yet
````

- The heading is always `## <Part>: <environment>`, because `/env` looks for it.
- Steps that are done once, such as an account or signing, are not in the section. They are a how-to article, and the section starts with a link to it: `**First time:** [<title>](how-to/<slug>.md)`.
- An extension has its own sections and says whether it is loaded with its app or separately.
- An app store release: the build and upload steps, and that review comes between upload and live.
- Production always has the warning and "Undo".
- Secrets appear by name, with where to find the value. Never the value.
- `Not tried yet` stays until the owner says it worked, or an agent ran a local command and saw it work. Then it becomes `Worked on <date>`.

**Agents never run a staging or production command,** also not to test the guide. The owner runs them.

### Rebuild script for a native app

For each part that is installed on a computer, phone, simulator or emulator, write `scripts/rebuild-<tag>.sh` in the root, with the project's real scheme, app ID and paths. The guide's `local` section uses it. macOS, as an example:

```bash
#!/bin/bash
# Rebuilds My App, replaces the installed one and opens it. Local only.
# scripts/rebuild-app.sh            from the main checkout
# scripts/rebuild-app.sh <folder>   from another checkout, such as a feature's worktree
set -euo pipefail
cd "$(dirname "$0")/.."
src="${1:-my-app}"
name="My App"; id="com.example.myapp"; target="/Applications/$name.app"
step=""; trap 'echo "Stopped at: $step" >&2' ERR

step="build"  # first, so a failed build leaves the running app alone
xcodebuild -project "$src/MyApp.xcodeproj" -scheme MyApp -configuration Release \
  -derivedDataPath "$src/build" -quiet build
built="$src/build/Build/Products/Release/$name.app"

step="copy"  # beside the old one, so the swap below is quick
rm -rf "$target.new"
ditto "$built" "$target.new"

step="quit the running app"  # asks it to quit, so it can save; never kills it
if pgrep -xq "$name"; then
  osascript -e "quit app id \"$id\""
  for _ in {1..20}; do pgrep -xq "$name" || break; sleep 0.5; done
  if pgrep -xq "$name"; then echo "$name is still open, perhaps with a question on screen" >&2; false; fi
fi

step="replace"
rm -rf "$target"
mv "$target.new" "$target"

step="open"
open "$target"
echo "Ready: $target, built from $src"
```

- Same order on every platform: build, quit, replace, open. Stop at the first error and name the step.
- An extension inside the app is rebuilt with it. Add a step to register it again only if this project needs one.
- It never deletes the app's data, never uploads, and never touches staging or production.
- Check it with `bash -n`, then by the first run below.

### How-to articles

The owner asks a question like "how do I put it on my iPhone?" once. The answer becomes an article, `docs/how-to/<slug>.md` in the root, and every later session finds it there.

**Look first.** Before you work out such an answer, search `docs/how-to/` and `docs/environment.md`, also for other words with the same meaning. There is an article: answer from it, name its path, and correct it if something changed.

**Write one,** in the same turn as the answer and without asking, when:

- the owner asks how to set up, install, connect, release or use something of this project or a tool it needs, in a command or in plain talk, and nothing written answers it
- finished work needs steps that only the owner can do the first time: an account, signing, a permission, a device, a key. Write it before you say "ready"

Not for questions about the code, and not for what one section of the environment guide already answers.

````markdown
# Put the app on your iPhone for the first time

After this, My App runs on your own iPhone, and new versions need only step 5.

Asked as: first iOS build, run it on my iPhone, signing in Xcode, "Untrusted Developer"

## Before you start
- An iPhone with its cable, and an Apple account. With a free one the app stops after 7 days: then do step 5 again

## Steps
1. In Xcode, open Settings → Accounts and add your Apple account. → It is listed with a team.
2. Open `my-app-ios/MyApp.xcodeproj`, choose the app under Targets, then Signing & Capabilities, and pick your team. → No red line is left.
3. Connect the iPhone and tap Trust on it. → Its name can be chosen at the top of Xcode.
4. On the iPhone, open Settings → Privacy & Security → Developer Mode, switch it on and restart. → It asks you once more after the restart.
5. Press Run in Xcode. → My App opens. The first time the iPhone may say "Untrusted Developer" instead: do step 6.
6. On the iPhone, open Settings → General → VPN & Device Management, choose your account and trust it. Then step 5 again. → My App opens.

## If it doesn't work
- Developer Mode is missing: it appears after the iPhone was connected to Xcode once

## From now on
Steps 1 to 4 and 6 are done once per Mac and iPhone. A new version: `/env iphone local`

Not tried yet
````

- The title is what the owner wants to do. Below it one sentence with what they have afterwards, then `Asked as:` with the words they used and others that mean the same: the search finds them.
- Steps as in "The test guide": one action each, words as on the screen, then `→` and what they should see. Take them from the project's files and the official documentation for the versions in use. Never invent one; say what is unknown.
- Secrets appear by name, with where to find the value. Never the value.
- `Not tried yet` stays until it worked. Then it becomes `Worked on <date>`, and nobody sends the owner through the one-time steps again. Something was different: correct the step, or add it under "If it doesn't work".

**The answer is in one place, and two others point to it:**

1. **The environment guide.** The section of that part gets the line `**First time:** [Put the app on your iPhone for the first time](how-to/first-iphone-build.md)`. `/env` shows the article with the section.
2. **Claude's memory** for this project, if the session has one: the question in the owner's words, the path of the article, and the date when it worked. Not the steps, they would go out of date there.

It stays in the root on `main`, never only in the chat or in a README on a feature's branch. An agent in another repo reports such steps, and the root session writes the article. The docs page shows all of them under "How to".

## Where agents test

While agents build and check something, they open, click and quit it again and again. None of that appears on the owner's screen unless they agreed to it. The stage is different: it is for the owner's own test, so it does open there.

| What is tested | Where |
| --- | --- |
| Web page, extension | A test browser without a window |
| Phone app | The simulator or emulator, without opening its window |
| Server | In the background, with its own port and data |
| Mac app, and anything it works together with | Where the owner chose: in a virtual Mac or on their screen |

### The question

Only a project with a Mac app needs it, and only once per Mac: the answer counts for every project. `python3 scripts/virtual-mac.py status` shows the answer and the space. `/new-project` asks. In a project that exists, the root session asks before the first `dispatch`, `review` or fix of a Mac app. Use the numbers from `status`, and leave out the clearing if there is enough space:

> **Agents have to open My App to test it. Where should they do that?**
>
> **In a virtual Mac (recommended).** A second Mac that runs hidden inside this one. You don't see the tests, and the app under test can't reach your files, clipboard or accounts. It takes about 45 GB of your disk. You have 20 GB free, so about 35 GB has to be cleared first. It is downloaded once (34 GB), and you type your password once, in the Terminal. You can remove it at any time and get the space back.
>
> **On this Mac, on your screen.** Takes no extra space. You will see the agent test: windows open and close, the app starts and quits, a browser may open, and the cursor can jump away while you type. That can be pretty annoying while you work. The app also runs as your user, next to your real data.

| They say | Do |
| --- | --- |
| Virtual Mac | `virtual-mac.py answer virtual`, then `setup` in the background. If it stops, it names the step: space to clear, or the command with the password, which only the owner runs |
| On my screen | `virtual-mac.py answer screen` |
| Nothing yet | Open nothing on their screen. Do everything that needs no window, and mark the rest `Only you:` in the test guide |
| "Remove the virtual Mac" | `virtual-mac.py remove`. It also forgets the answer |

- **Too little space:** say how much is missing and show what takes the most. Delete nothing yourself. The answer is kept, and `setup` goes on when there is room.
- **On their screen:** tell them in one line before it starts. It counts for the developer and QA, so nobody asks for every run. "Safety" in Project facts still wins.
- **A Mac that can't have one** (`status` says so): ask only whether the tests may run on their screen.
- **A test command that starts the app opens it too:** UI tests, and unit tests that run inside the app, which Xcode sets up for a Mac app by default. Run those only with `screen`. Otherwise leave them out, say so under Checks, and mark them `Only you:` in the test guide. Unit tests that need no app, such as those of a Swift package, always run on the Mac itself.
- Every brief carries the answer: `Mac app tests: virtual`, `screen` or `not answered`.

### Testing in the virtual Mac

Build on the Mac as always, then copy the built app in:

```bash
python3 <root>/scripts/virtual-mac.py start 012      # a fresh copy, about half a minute. Prints its name, here 012-7f3a
python3 <root>/scripts/virtual-mac.py push 012-7f3a "build/My App.app"       # lands in ~/Apps
python3 <root>/scripts/virtual-mac.py run 012-7f3a "open ~/Apps/'My App.app'"
python3 <root>/scripts/virtual-mac.py shot 012-7f3a "$pictures/start.png"    # look at it
python3 <root>/scripts/virtual-mac.py click 012-7f3a 150 350                 # in pixels of that picture
python3 <root>/scripts/virtual-mac.py type 012-7f3a "some text"
python3 <root>/scripts/virtual-mac.py stop 012-7f3a                          # always, also after a failure
```

- **One test at a time, for all projects on this Mac.** If `start` says it is in use, wait and try again. The message names the project and since when. Only if that session has surely ended, `stop <that name>` frees it; if you can't tell, ask the root session.
- **It didn't start or broke off:** report it. Never go on on the owner's screen instead.
- **Only invented data.** No sign-in, key, settings file with secrets or real document of the owner goes in, and no staging or production address.
- It reaches the internet, but not the owner's Mac or home network: a server the app needs runs inside too.
- Talking to "System Events" hangs there. Use `click` and `type`.

**How separate it is,** if the owner asks: the app under test can't reach their files, clipboard, accounts or network at home. Agents still edit, build and run tests that don't open the app on the Mac itself. The virtual Mac is made by the developers of Tart, not by Apple, with two protections of macOS turned off (Gatekeeper and System Integrity Protection), so it can't show how macOS treats a downloaded app.

## Stage

The stage is a second copy of the product on the owner's machine, for testing a finished feature or fix before it is merged: the changed part from its branch, everything else from `main`. The stable version and its data stay as they are. It is not staging, which is online and only the owner's.

`scripts/stage.py` does all of it, and agents run it:

| Command | What it does |
| --- | --- |
| `python3 scripts/stage.py up <id>` | Gets the code (`012`, or `B-014` for a fix), builds every part, starts them and checks that they answer |
| `python3 scripts/stage.py down` | Stops what it started and reopens the stable app if it had closed it |
| `python3 scripts/stage.py status` | Says what is on the stage, from which branch and commit, and if it answers |

It works in `.worktrees/`: one checkout per repo (`stage-<tag>`), a log per part, and the stage's own data (`stage-data/`), which stays between features, sign-ins included. It never touches the folder somebody works in, and stops only what it started. Builds can be long, so run `up` in the background.

### Writing `scripts/stage.json`

Agents write it the first time work is ready, from the project's own files, like the environment guide. Parts are started in this order:

```json
{
  "env": { "STAGE_PORT": "47900" },
  "parts": [
    { "name": "API", "repo": "api",
      "copy": [".env.development"],
      "build": "npm ci",
      "start": "PORT=$STAGE_PORT npm run dev",
      "check": "curl -fsS http://127.0.0.1:$STAGE_PORT/health" },
    { "name": "Mac app", "repo": "app",
      "build": "make build",
      "app": "build/My App.app",
      "args": "-data \"$STAGE_DATA/app\" -api http://127.0.0.1:$STAGE_PORT",
      "replaces": "My App" },
    { "name": "Extension", "repo": "ext",
      "build": "npm ci && API_PORT=$STAGE_PORT npm run build",
      "extension": "dist",
      "open": "https://example.com" }
  ]
}
```

| Key | Meaning |
| --- | --- |
| `env` | Variables for every command, next to `$STAGE_DATA` (the stage's data folder) and `$STAGE_ID` |
| `name`, `repo` | What the owner calls the part, and its tag in Project facts |
| `copy` | Files git ignores that the build needs, taken from the main checkout |
| `build` | Runs in the stage's checkout of that repo |
| `app`, `args` | A Mac app to open, and what to start it with |
| `extension`, `open` | The folder of a built extension and the page to open. It runs in a separate test browser with its own profile, so nobody has to load it |
| `start` | For everything else: a command that keeps running, or one that hands over, such as for a simulator |
| `check` | Succeeds once the part answers. Give every part with a port one |
| `stop` | Only if quitting the app or ending the `start` command isn't enough |
| `replaces` | A stable app to close during the test. Only when two copies would react to the same key or text field. The stage's copy can then keep its ID and certificate, and macOS keeps its permissions |

- **Its own data and port, always.** Look in the code where the app keeps its data, settings and sign-in, and which ports it uses. If a second copy would open the stable version's data, don't start it: propose a small change that lets the folder and port be set at start, as its own `fix/` branch, and until it is merged load the work as "Without a stage" says.
- Connect the parts to each other through `env`, a pairing code included, so the owner has nothing to enter.
- No staging or production command, address or settings file.
- **Once per project** the owner has to do what nobody can do for them: type a password in the stage, answer a macOS permission question for an app with a new ID, allow a browser download. Ask for these together, the first time. If Claude Code asks before it runs the script, tell them that "always allow" settles it. Never change its permissions for them.

### When it is ready

Work is ready when a feature has passed code review and QA (a sub-feature: when it has landed on the parent branch), or a bug fix has passed its tests. Its PR is open and stays open until the owner has tested it. Whoever finished the work then does this without being asked: the root session for a feature, the session that fixed it for a bug.

1. **Guide, script and `stage.json`.** Create them if missing. Correct the rebuild script and `stage.json` if the change made them wrong. Corrections to staging and production sections wait until the merge, because until then the old commands are the right ones. Steps the owner has to do once get their article now ("How-to articles").
2. **Load the stage:** `python3 scripts/stage.py up <id>` in the root (a sub-feature: the parent's id). If it stops, it names the step: correct `stage.json` and run it again. If the product itself is wrong, it is a finding and goes back like one.
   **Another feature is on the stage:** leave it, the owner may be testing it. Say that this one is finished and waits. It is loaded after that merge, or when the owner says "show 013" (`down`, then `up 013`).
   "Safety" in Project facts wins: if it forbids the run, give the command instead.
3. **Tell the owner,** at the top of the report, with the test guide under it:

```
Ready to test: 012 Export report (app PR #41, not merged)
Goal:   A shop owner sends a report to their accountant without copying numbers
Where:  My App is open on this Mac. The extension is in the separate browser window
From:   Mac app from feature/012-export-report, API and extension from main
Stable: closed while you test, opens again by itself. Its data isn't used
Live:   /env app production

Before you start
- System Settings → Privacy & Security → Accessibility: switch My App on. Once. Without it the app can't read the selected text
Steps
1. Open Reports and click Export. → A progress window opens
2. Click Cancel. → The Export button is active again
3. Export a report from your own account. → The file opens in Excel. Only you: the agents have no account with real data
Put it back
- Delete the exported file

Then: say "merge 012", or the number of the step and what you saw instead
```

Say "ready" only after `up` ended well and you saw the change run. If it didn't, say which step failed, with the error.

### The test guide

It lets the owner check that the goal is reached, without knowing the code. QA writes it for a feature, the agent that made the fix for a bug. A feature's guide is kept in its `tasks.md`, and every guide goes into the PR. A parent has no `tasks.md`: join the steps of its sub-features in the report and the PR.

- **Before you start:** everything the owner has to do in the system or an account before step 1: a permission, a setting, a restart, a sign-in, test data. For each, the exact path to click, why it is needed, and if it is once or every time. What a how-to article explains gets one line with its path, or nothing if it says `Worked on`. What an agent or the stage can do, it does, and it isn't listed. Nothing to do: "Nothing to set up".
- **Steps:** one action each, then `→` and what they should see. Words as they stand on the screen, no file names, functions or test names. First the goal from start to end, then the ways out that matter (cancel, wrong input, doing it twice). About ten at most; the criteria hold the rest. A bug: the steps that used to show it, and what happens now.
- **`Only you:`** and the reason, at the end of the line of each step that no agent could check in any way. The docs page counts these.
- **A command** only if there is no other way: where to run it, the exact line, and the answer to expect.
- **Put it back:** how to undo what "Before you start" changed and what the steps left behind. Leave it out if there is nothing.
- After `up`, compare it with what is open: add a system question that appeared, and remove what the stage already settled.
- After a fix, write it again for the new version. Never a password or key in it.

**Without a stage** (the project isn't ready for it, or the part can't run twice, as on a phone): load the branch in place of the stable version, a native app with `scripts/rebuild-<tag>.sh <worktree>`, another part with its `local` section. If a port is taken, use a free one; stop only what you started. **Ask first** if the change converts or deletes stored data, because the owner's real data would be opened by unmerged code. Say under `Stable:` that it was replaced and how to get it back: `scripts/rebuild-<tag>.sh`.

### The owner found a problem

It is fixed on the same branch, in the same PR. Nothing is merged while it is open.

1. Log it in the feature's `bugs.md` with `Found: <date> · stage` and the branch as `Fix`. If they only name a step of the test guide, its `→` says what should have happened. For a fix, add it to that bug's row.
2. Send it back like a QA bug (the `feature` skill, `review`), or to the bug's branch (the `bug` skill). The fix is new code, so a feature starts again at code review.
3. When it has passed, run `up <id>` again and tell the owner it is ready, as above. They ask for nothing.

If the owner says "merge" while such a row is open, name it and don't merge. They can decide to leave it for later: then it gets its own bug or backlog line first.

### After the merge

1. `python3 scripts/stage.py down`.
2. **Update the stable version:** in each changed repo's main checkout `git pull --ff-only`, if it is on `main` without changes of its own; otherwise leave it and say so. Then the rebuild script, or the `local` section. Ask first if the new version converts or deletes stored data.
3. Load the next finished one that waits, if there is one.

## Map of the system

`docs/connections.md` says which apps, services and databases the product has and what talks to what. The docs page draws it as a map ("How it connects") that can be clicked. It lives on `main`, and agents write it: `/new-project` when there is code, otherwise when the first feature is done.

```markdown
# How it connects

## Places
| Place | Where |
| --- | --- |
| On your computer | this machine |
| AWS, Frankfurt | cloud |

## Parts
| Part | Kind | Product | Place | Code | What it does |
| --- | --- | --- | --- | --- | --- |
| Shop website | website | React | On your computer | app | Where people look around and order |
| Shop API | service | Amazon ECS | AWS, Frankfurt | api | Knows the products and the orders |
| Orders | database | Amazon RDS | AWS, Frankfurt | api | Keeps every order |
| Payments | payments | Stripe | | | Takes the money |

## Connections
| From | To | What goes over it | How |
| --- | --- | --- | --- |
| Shop website | Shop API | products and orders | HTTPS |
| Shop API | Orders | saves and reads orders | SQL |
| Shop API | Payments | the amount to pay | HTTPS |

## What happens
### Place an order
1. The website sends the order. (Shop website → Shop API)
2. The API takes the money, then saves the order. (Shop API → Payments, Shop API → Orders)
```

- Take every line from code, deploy config or the contract. Leave out what you can't find; never guess a service.
- A part is something that runs or keeps data on its own, not a folder or a class. Up to about 15 parts stay readable.
- `Place`: where it runs. Empty means somebody else runs it, such as a payment provider.
- `Product` is its real name ("Amazon SQS", "SQLite"), `Code` the repo tag or folder.
- The Features page explains each app from this file and from `Owns` in Project facts: `Owns` is the whole job of the repo, `What it does` is what works today. A repo with one part that runs gets the name of that part, others keep their tag.
- `From` is the side that starts the conversation.
- `What happens`: the two to five things a user does most, with the connections each step uses.
- `Kind`: website, extension, desktop app, phone app, command line, chat bot, entry point, service, function, timer, AI model, database, cache, search, files, queue, sign-in, payments, messages, other.
- Afterwards build the docs page: it names every row it couldn't use.

## Dispatching to agents

| Way | When |
| --- | --- |
| Separate Claude Code session in the child repo, own worktree (default) | Features and bugs: the agent loads that repo's `CLAUDE.md` and ends with a pushed branch (feature) or a PR (bug) |
| Subagent from `.claude/agents/` | The analyst, code review and QA (see "Checks by separate agents") |
| GitHub issue + Claude GitHub Action | Later, once CI and the contract are pushed |

Every brief names: the repo, the branch, the spec (and design) path, the tasks, and what done means (tests pass, acceptance criteria met).

## Open decisions

- Can the root merge an agent's PR once tests pass, or does every PR wait for review by the owner? (Proposal: small bug fixes need one-click approval; feature PRs are always reviewed.)
