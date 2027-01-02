---
name: new-project
description: Set up the owner's feature and bug workflow (/discover, /feature, /bug, analyst, code review and QA agents, specs, backlog, docs site) in a new or existing project, or update it there to the newest version. Use when the user starts an app or project from scratch, says "/new-project", "new project", "set up orchestration here", "use my project workflow in this app", or wants to update that workflow in a project that has it.
---

# /new-project

`<source>` below is `{{SOURCE}}`, the framework's own folder. If that path is gone, ask where it moved, then run `install.py` there again.

Goal: from an idea, or an app that exists, to a project where `/feature` works, with the user answering only what they alone know. The process is the same for every language and kind of app; everything specific goes into "Project facts" and the project's own documents. "Files" in `<source>/template/docs/orchestration.md` lists what a project needs and what the framework produces.

## 0. If the folder has something in it, look first

Change nothing yet.

```bash
python3 <source>/new-project.py <folder> --check
```

It lists what is missing and the documents it found. Read those documents, the manifests, CI and the test setup, then tell the user in three short lists:

- **Found:** what the files say, with the file.
- **Assumed:** what you conclude from the code, to confirm in one go.
- **Unknown:** only these become questions. For each missing document say whether it blocks the first feature ("Needed" in the table).

Where documents and code disagree, show both and ask which is right. The user's documents stay as and where they are: list them under "Documents" in Project facts with when to read each. Never rewrite them into another format.

## 1. Interview

Ask one question at a time, and skip what the user already said or what an existing codebase answers:

1. What is it and for whom, in a sentence or two? Is there a design, a document or notes? Keep the links and files for step 4.
2. Where: the folder (suggest `~/<slug>`).
3. The stack. If they have no preference, recommend one with a reason.

The first version, the limits and the features wait for step 4, which asks about them after the design and documents were read.

Decide the rest yourself and say it in one line each: **one repo** (`app:.`) unless parts are released separately or depend on each other through an API or format; then one child repo per part.

Show a short summary (name, folder, repos, stack) and get a yes before creating anything.

## 2. Set up

```bash
python3 <source>/new-project.py <folder> --name "<Name>" --repo <tag>:<path> [--repo …]
```

It creates the folders, skills, agents, `CLAUDE.md`, backlog and bug list, runs `git init`, and never overwrites an existing file. If the project has its own `CLAUDE.md`, the script writes the rules and "Project facts" to `CLAUDE.workflow.md` instead. Show the user what you would add and what contradicts their rules, merge it into `CLAUDE.md` after their yes, and delete `CLAUDE.workflow.md`.

## 3. Fill in

- **`CLAUDE.md`, Project facts:** replace every `TODO`. `<source>/example-project-facts.md` shows the level of detail. Write only commands that exist, and run each test command once. Under "Documents" list every document an agent may need, and delete the example row. `Group` is its shelf on the docs page: Product, Technical, Running it or How we work. Correct the main branch and the code host if the script guessed wrong. For a project without code, write `After 001: <planned command>` under tests and QA. With several repos, also write the contract in `docs/contract.md`.
- **Requirements:** if the project has none, write `docs/requirements.md` in the form `.claude/skills/discover/SKILL.md` gives, with what you know so far. For an existing app, also what it does today. Step 4 completes it and fills `backlog.md`.
- **`docs/environment.md`:** if the project already has something to launch, write it and the rebuild scripts as "Environment guide" in its `docs/orchestration.md` says, and list it under "Documents". Write `scripts/stage.json` too, as "Stage" there says. Otherwise skip both: agents write it when the first work is ready. `/env` shows it. Steps done once (an account, signing, a first build on a phone), also when they stand in a README, become articles in `docs/how-to/`, as "How-to articles" there says.
- **Where agents test,** only if the product has a Mac app: run `python3 scripts/virtual-mac.py status` in the new folder. If there is no answer yet, ask the question in "Where agents test" in `docs/orchestration.md`, with the numbers from `status`, and keep the answer as it says there. Nothing is downloaded before a yes.
- **`docs/connections.md`:** if there is code, write which apps, services and databases it has and what talks to what, as "Map of the system" in `docs/orchestration.md` says. Otherwise skip it: it is written when the first feature is done.

Check: `new-project.py <folder> --check` ends with `ready`, and `python3 scripts/docs-site.py` runs in the new folder. Then commit in the root: `process: feature and bug workflow`.

Worktrees need a first commit in each repo. In an empty child repo, commit a `README.md` and a `CLAUDE.md` with its build and test commands. Creating GitHub repos and pushing need the user's yes; without a remote, features stop before the PR.

**Existing code:** offer as-built specs (`Kind: as-built`, `Status: done`) for what is there, so bugs have a home. Don't write them unasked.

## 4. Discover

Follow the new project's `.claude/skills/discover/SKILL.md` with everything the user gave. It questions them, completes the requirements and Project facts, offers the missing knowledge packs, and ends with an approved feature list in `backlog.md`. In a project that already has code and only needs the workflow, offer it instead: they may prefer to go on with one feature.

## 5. Start feature 001

For a project from scratch, 001 is the thinnest version that runs end to end: project skeleton, one real screen or command, a test command, and a way for QA to see the result. Its acceptance criteria include replacing every `After 001` in Project facts with the real command.

Follow the new project's `.claude/skills/feature/SKILL.md` (`new`) for it, starting from the interview. The analyst, dispatch, code review and QA steps then run as that skill says. The user decides three things: the answers to the analyst, that the spec is ready, and merging.

If this session was started in another folder, the new project's commands and agents aren't loaded in it. Steps 4 and 5 work by following the files; tell the user to open a session in the new folder before `dispatch`.

## Update a project

```bash
python3 <source>/new-project.py <folder> --update
```

It brings in the newest process files, keeps what this project improved in them, and leaves `CLAUDE.md` alone. If both changed the same lines, it names the files: combine them with the user. Improvements it kept can go to all projects with `/cofio share`. Show `git diff --stat`, compare the rules above "Project facts" with `<source>/template/CLAUDE.md` and offer the differences. Run `--check`: a project set up long ago may lack parts of Project facts; fill them in as in step 3. Without `docs/connections.md`, offer to write it. Without `docs/how-to/`, look for first-time steps that are already written (the environment guide, a README, also on an open feature branch) and offer to make them articles. Commit when the user agrees, only the framework's files and `CLAUDE.md`, not their other work.
