# <Project name>

Control plane for the product described in "Project facts". This folder holds requirements, feature specs, designs, bugs, the backlog and the contract between repos, and hands implementation to agents working in the repos listed there. Full design: `docs/orchestration.md`.

## Rules

- Specs, designs, tasks, bugs, backlog and docs stay on `main` (the main branch named in "Project facts"); only code gets branches. Child repos are gitignored here: commit their changes in their own repo, never in the root.
- Start of the project, a new part of it, or a changed design: use `/discover`. It reads the design and documents, questions the owner and prepares the requirements and the feature list.
- Features: use `/feature` (list, new, plan, dispatch, status, review). Specs go in `features/<id>-<slug>/`. A complex feature is a parent folder holding its sub-features: `features/<pid>-<slug>/<id>-<slug>/` (see "Complex features" in `docs/orchestration.md`).
- Code is written by `feature-developer` (`.claude/agents/`), which learns the language from the repo it works in. Three other agents check every feature: `feature-analyst` before a spec is `ready`, then `feature-code-reviewer` and `feature-qa` on the finished branch. Findings go back to the implementation session, and the PR opens only after both pass on the same commit. Steps: the `feature` skill.
- Every feature has `spec.md` and `bugs.md`. When an idea, a feature or a bug comes up, in a command or in plain talk, first agree on its goal: one sentence with who can do what after it. Then what it connects to: what it uses, which other goals it helps, what later features can use from it. Details come after that, and nothing is built without both (a bug needs only its `Goal:`).
- Every finished feature and fix comes with a test guide for the owner: what to set up first, each step with what they should see, how to put things back ("The test guide" in `docs/orchestration.md`).
- Bugs (wrong behaviour, inconsistencies, small improvements): use `/bug`. They go in the feature's `bugs.md`, or the inbox `bugs/bugs.md` if no feature fits. Attachments of any bug go in `bugs/B-<NNN>-<slug>/` in the root. IDs are global `B-NNN`. Which repos have bugs: "Project facts".
- Ideas go in `backlog.md`. Don't propose anything on its "Won't do (for now)" list.
- Code: every feature gets `feature/<id>-<slug>` (the same name in each repo it touches), every bug gets `fix/B-<NNN>-<slug>`, each in its own worktree, each ending in a PR to `main` (features: after code review and QA).
- Contract changes go first, in the order given in "Project facts".
- Finished work is loaded on the stage, a second copy next to the stable version, and the owner is told what to try, without asking: "Stage" in `docs/orchestration.md`. It stays in its PR until the owner has tested it; a problem they find is fixed on the same branch. `docs/environment.md` says how to load each part (`/env` shows it). Never run its staging or production commands; the owner does.
- Nothing agents test opens on the owner's screen, the stage aside. Browsers and simulators run without a window; a Mac app runs where the owner chose, in a virtual Mac or on their screen: "Where agents test" in `docs/orchestration.md`. Look there too when they want to change that or remove the virtual Mac.
- The owner never has to ask the same "how do I…" twice. They ask how to set up, install, connect or release something, such as a first iPhone build: look in `docs/how-to/` and `docs/environment.md` first. Nothing there: work it out, and in the same turn save the answer as an article in `docs/how-to/`, link it in `docs/environment.md`, and put the question with the article's path in your memory ("How-to articles" in `docs/orchestration.md`).
- Merging PRs is the owner's call. Don't merge without being asked.

## Docs site

- `python3 scripts/docs-site.py && open docs.html`: one page with what waits for the owner, what each app is and how the apps work together, features, bugs, ideas, documents and the map of the system. Rerun after docs change; `docs.html` is gitignored.
- `python3 scripts/docs-site.py --status`: every feature and idea by state (planned, in progress, done), as text.
- `docs/connections.md` is the map: which apps, services and databases there are and what talks to what. A change that adds, removes or reconnects one updates it ("Map of the system" in `docs/orchestration.md`).

