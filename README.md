# Cofio

### 📖 [Open the guide](https://vadlogan.github.io/Cofio/guide.html)

The same guide as a web page, with search, the framework's own files, and a 3D scene that takes a task through its steps. Jump to: [Start here](https://vadlogan.github.io/Cofio/guide.html#start) · [Workflows](https://vadlogan.github.io/Cofio/guide.html#workflows) · [Install](https://vadlogan.github.io/Cofio/guide.html#installation) · [Set up a project](https://vadlogan.github.io/Cofio/guide.html#setup) · [Build a feature](https://vadlogan.github.io/Cofio/guide.html#features) · [Fix a bug](https://vadlogan.github.io/Cofio/guide.html#bugs) · [Docs and progress](https://vadlogan.github.io/Cofio/guide.html#docs) · [Agents](https://vadlogan.github.io/Cofio/guide.html#agents) · [Languages](https://vadlogan.github.io/Cofio/guide.html#languages) · [Teach the agents](https://vadlogan.github.io/Cofio/guide.html#teach) · [Problems and fixes](https://vadlogan.github.io/Cofio/guide.html#problems)

**Any agent, one complete process.** Cofio takes a task through its steps in Claude Code. An agent does each one in the language of your code, asks you what it can't know, and writes the documentation on the way. An analyst questions it, a developer builds it, a reviewer checks the code and QA tests the result. You answer questions, say when the spec is ready, and merge.

| Step | What happens | What you do | What you get |
| --- | --- | --- | --- |
| [Idea](#feature-new-write-the-spec) | Claude agrees on the goal with you and shows what it connects to in your app. Then it asks what done looks like and writes a draft spec. | Type `/feature new` and answer one question at a time. | `spec.md` with status draft |
| [Analyst](#analyst) | It looks for everything a developer would have to guess: missing states, limits, contradictions, clashes with other features. | Answer its questions, approve its assumptions and say when the spec is complete. | A spec with status ready |
| [Plan](#feature-plan-split-the-work) | Each task belongs to one repo. A change that others depend on goes first. | Read the list once and move out what can wait. | `tasks.md` with the merge order |
| [Developer](#developer) | It works on its own branch, in the language and style of the repo, and writes tests with the code. | Nothing, unless it asks about the spec. | A pushed branch with passing tests |
| [Code review](#code-reviewer) | Architecture, security, correctness, algorithms, screens and tests. Real problems go back to the developer. | Nothing. After the third send-back you decide how to go on. | PASS, or findings with file and line |
| [QA](#qa-engineer) | It plans its tests before it sees the code and tries what users really do. Bugs go back, and the fix is reviewed again. | For a Mac app, say once [where agents may test it](#where-agents-test). | A result with evidence for each criterion |
| [Merge](#merge-and-finish) | The pull request opens once code review and QA have passed on the same commit. | Follow the test guide step by step, then say "merge it". | The feature on main, status done |

Problems found by code review or QA go back to the developer and are checked again.

## Contents

- [Start here](#start-here): [Your first time](#your-first-time) · [What do you want to do?](#what-do-you-want-to-do)
- [Workflows](#workflows): [The processes you can run now](#the-processes-you-can-run-now) · [Use any agent in a workflow](#use-any-agent-in-a-workflow) · [What a step is made of](#what-a-step-is-made-of) · [A workflow made for one task](#a-workflow-made-for-one-task) · [Several languages in one workflow](#several-languages-in-one-workflow)
- [Install](#install): [What you need first](#what-you-need-first) · [Install the framework](#install-the-framework) · [Check that it worked](#check-that-it-worked) · [Install on another computer](#install-on-another-computer) · [See the version and update](#see-the-version-and-update) · [Remove it](#remove-it)
- [How it works](#how-it-works): [A framework for any app](#a-framework-for-any-app) · [What only you decide](#what-only-you-decide) · [Where everything lives](#where-everything-lives) · [Three places for information](#three-places-for-information)
- [Files it needs and makes](#files-it-needs-and-makes): [What a project needs before the start](#what-a-project-needs-before-the-start) · [Check if a project is ready](#check-if-a-project-is-ready) · [What setup creates](#what-setup-creates) · [What appears while you work](#what-appears-while-you-work)
- [Set up a project](#set-up-a-project): [A new project from scratch](#a-new-project-from-scratch) · [A project that already has code](#a-project-that-already-has-code) · [`/discover`: prepare the documents and features](#discover-prepare-the-documents-and-features) · [When documents are missing](#when-documents-are-missing) · [One repo or several](#one-repo-or-several) · [Fill in Project facts well](#fill-in-project-facts-well) · [Bring a project up to date](#bring-a-project-up-to-date)
- [Build a feature](#build-a-feature): [`/feature`: pick a feature](#feature-pick-a-feature) · [`/feature new`: write the spec](#feature-new-write-the-spec) · [The goal, and what it connects to](#the-goal-and-what-it-connects-to) · [Write criteria QA can check](#write-criteria-qa-can-check) · [Add a design](#add-a-design) · [`/feature plan`: split the work](#feature-plan-split-the-work) · [`/feature dispatch`: start coding](#feature-dispatch-start-coding) · [`/feature review`: code review, then QA](#feature-review-code-review-then-qa) · [When it doesn't pass](#when-it-doesnt-pass) · [Merge and finish](#merge-and-finish) · [`/feature status`: see the board](#feature-status-see-the-board) · [Spend fewer tokens](#spend-fewer-tokens) · [Big features](#big-features) · [Keep ideas in the backlog](#keep-ideas-in-the-backlog) · [Example: one feature from start to finish](#example-one-feature-from-start-to-finish)
- [Fix a bug](#fix-a-bug): [Bug or feature?](#bug-or-feature) · [Report a bug](#report-a-bug) · [Fix it](#fix-it) · [After the merge](#after-the-merge) · [See open bugs](#see-open-bugs)
- [Docs and progress](#docs-and-progress): [A conversation becomes documentation](#a-conversation-becomes-documentation) · [What gets written, and when](#what-gets-written-and-when) · [See where the project stands](#see-where-the-project-stands) · [Load and reload the app](#load-and-reload-the-app) · [Ask once how to set something up](#ask-once-how-to-set-something-up) · [The test guide](#the-test-guide)
- [Agents](#agents): [Analyst](#analyst) · [Developer](#developer) · [Code reviewer](#code-reviewer) · [QA engineer](#qa-engineer) · [Where agents test](#where-agents-test) · [Use one agent on its own](#use-one-agent-on-its-own) · [Change how an agent works](#change-how-an-agent-works) · [Use an improved agent in all projects](#use-an-improved-agent-in-all-projects)
- [Languages](#languages): [What is supported now](#what-is-supported-now) · [How an agent learns your stack](#how-an-agent-learns-your-stack) · [Add a language](#add-a-language)
- [Teach the agents](#teach-the-agents): [From an article or best practices](#from-an-article-or-best-practices) · [A whole topic, such as Node.js](#a-whole-topic-such-as-nodejs) · [One rule you already know](#one-rule-you-already-know) · [From your own work](#from-your-own-work) · [Where a lesson belongs](#where-a-lesson-belongs) · [What makes a good lesson](#what-makes-a-good-lesson) · [Correct or remove a lesson](#correct-or-remove-a-lesson) · [Back up the packs](#back-up-the-packs)
- [Reference](#reference): [Names and numbers](#names-and-numbers) · [The setup script](#the-setup-script) · [Problems and fixes](#problems-and-fixes) · [What hasn't been proven yet](#what-hasnt-been-proven-yet)
- [What is where](#what-is-where)

## Start here

You type to Claude in plain words or with a command. Blocks in this guide go in Claude's message box, unless the line above says **Terminal**.

| Command | What it's for | Where it works |
| --- | --- | --- |
| `/new-project` | Set up this workflow in an app, new or existing | Any folder |
| `/discover` | Turn a design, documents and your answers into requirements and a feature list | A project that has the workflow |
| `/feature` | Plan, build, check and finish a feature | A project that has the workflow |
| `/bug` | Log a problem and get it fixed | A project that has the workflow |
| `/env` | Show how to load or reload each part of the app: here, on staging, on production | A project that has the workflow |
| `/improve-agents` | Teach the agents something new | Any folder |
| `/cofio` | Show the framework's version, update it, or share an improved agent or process | Any folder |

### Your first time

1. **Open Claude Code in the project's root folder.** The `/feature` and `/bug` commands load from there, so they are missing if you open a subfolder.
2. **Look at what exists.** Type `/feature`. You get a numbered list of features, newest first.
3. **Pick a number or describe an idea.** Claude loads that feature and starts its next step, or starts a new spec.

No project has the workflow yet? Begin with [a new project](#a-new-project-from-scratch) or [a project that already has code](#a-project-that-already-has-code).

### What do you want to do?

You don't have to remember exact commands. Saying the same thing in your own words works too.

| I want to | Type this to Claude | Details |
| --- | --- | --- |
| **Projects** |  |  |
| Install the framework | In Terminal: `python3 ~/cofio/install.py` | [Install](#install-the-framework) |
| Start an app from scratch | `/new-project` | [New project](#a-new-project-from-scratch) |
| Add the workflow to an app I already have | `/new-project ~/my-app` | [Existing project](#a-project-that-already-has-code) |
| Prepare a project from a design and my notes | `/discover https://claude.ai/artifact/…` | [Discover](#discover-prepare-the-documents-and-features) |
| Get the newest agents and commands in another app | `/new-project update ~/my-app` | [Update](#bring-a-project-up-to-date) |
| **Features** |  |  |
| Start a new feature | `/feature new export reports to CSV` | [Write the spec](#feature-new-write-the-spec) |
| Continue a feature | `/feature 012` | [Pick a feature](#feature-pick-a-feature) |
| See what is planned, in progress and done | `/feature status` | [Status board](#feature-status-see-the-board) |
| Start coding a ready spec | `/feature plan 012, then dispatch it` | [Dispatch](#feature-dispatch-start-coding) |
| Check finished code | `/feature review 012` | [Review](#feature-review-code-review-then-qa) |
| Save an idea for later | `Add to the backlog: dark mode for reports` | [Backlog](#keep-ideas-in-the-backlog) |
| **Bugs** |  |  |
| Report a bug | `/bug the export button stays disabled after an error` | [Report a bug](#report-a-bug) |
| See open bugs | `/bug which bugs are open?` | [Open bugs](#see-open-bugs) |
| Fix a typo quickly | `/bug typo in the header, fix it here` | [Fix a bug](#fix-it) |
| **Launch and deploy** |  |  |
| Test a finished feature next to the stable version | Nothing, it loads by itself. Later: `Show 013` | [Load the app](#load-and-reload-the-app) |
| Keep agents' tests of a Mac app off my screen | `Use the virtual Mac` | [Where agents test](#where-agents-test) |
| See how to load the app on staging or production | `/env staging` | [Load the app](#load-and-reload-the-app) |
| Set something up for the first time | `How do I put the app on my iPhone?` | [Ask once](#ask-once-how-to-set-something-up) |
| **Languages and knowledge** |  |  |
| Teach the agents an article | `/improve-agents https://example.com/article` | [From an article](#from-an-article-or-best-practices) |
| Add a language, or refresh what agents know about it | `/improve-agents node` | [Add a language](#add-a-language) |
| Add one rule I know | `/improve-agents node: always set a timeout on fetch` | [One rule](#one-rule-you-already-know) |
| Decide on what the agents learned | `/improve-agents` | [From your work](#from-your-own-work) |
| **More** |  |  |
| See the whole project on one page | `Build the docs page and open it` | [Docs page](#see-where-the-project-stands) |
| Get a workflow made for one task (soon) | `Put together a workflow for this task: replace our date library` | [One task](#a-workflow-made-for-one-task) |
| Use an agent of my own (soon) | `Add a security check after QA, done by a new agent` | [Any agent](#use-any-agent-in-a-workflow) |

## Workflows

A workflow is a process: which steps, in which order, who does each one, and what must be true before the next one starts. Use a ready one, or have one made for a single task. Any agent and any language can plug into the steps.

### The processes you can run now

**[Build a feature](#build-a-feature)**

`/feature` From an idea to a pull request you merge. Every fix starts again at the review.

**Idea** (You) → **Spec** (Claude and the analyst) → **Plan** (Claude) → **Build** (Developer) → **Review** (Code reviewer) → **Test** (QA) → **Merge** (You)

**[Fix a bug](#fix-a-bug)**

`/bug` A shorter route. A test that fails because of the bug comes before the fix.

**Report** (You) → **Find** (Claude) → **Reproduce** (Developer) → **Fix** (Developer) → **Merge** (You) → **Close** (Claude)

**[Set up a project](#set-up-a-project)**

`/new-project` Once per project, for a new idea or code that already exists.

**Start** (You) → **Look** (Claude) → **Confirm** (You) → **Set up** (Claude) → **Discover** (You and the analyst)

**[Prepare the features](#discover-prepare-the-documents-and-features)**

`/discover` The first step of a project, of a new part of it, or after a design changed.

**Design and notes** (You) → **Read** (Analyst) → **Answer** (You) → **Check** (Analyst) → **Feature list** (You)

**[Teach the agents](#teach-the-agents)**

`/improve-agents` From an article, a topic, or what went wrong in your own work.

**Source** (You) → **Read** (Claude) → **Check** (Claude) → **Choose** (You) → **Save** (Claude)

### Use any agent in a workflow

> **Soon.** Your own agent as a step has no built-in support yet, and nobody has tried it on a real task. You can already ask Claude for it in plain words.

The process isn't tied to a fixed set of agents. An agent is a text file, so you can write one for every job your app needs and give it a step. That is how a workflow grows into the complete process of your app, from the first idea to what happens after the release.

| Idea for an agent | Its one job | A good place |
| --- | --- | --- |
| Design | Draws the screens before they are built | After the spec |
| Security | Looks for holes in one change | After QA |
| SEO | Makes sure people find the new page | After QA |
| Accessibility | Uses the app without a mouse or a screen | After QA |
| Translator | Brings the texts into every language | After QA |
| DevOps | Releases what was merged and checks that it runs | After the merge |
| Support | Turns what users report into bugs | After the release |

These are ideas for agents of your own, none of them is included. Any other job works the same way. Ask Claude to write one:

```text
Add a security check to /feature after QA, done by a new agent.
Show me the agent and the changed process before you save anything.
```

1. **Describe the step** with [the four questions](#what-a-step-is-made-of): who does it, what it reads, what it hands over, and what must be true before the next step starts.
2. **Write the agent** in `.claude/agents/security.md`: its one job, its report, and what needs your yes. Leave out product and language. Those come from Project facts and the packs. [The QA agent](template/.claude/agents/feature-qa.md) is a good example to copy.
3. **Put the step into the process.** `.claude/skills/feature/SKILL.md` says when it starts, what it gets and where problems go.
4. **Open a new session** and try it on a small feature.
5. **Want it in every project?** Copy both files into `~/cofio/template/` and add the agent's path to the `PROCESS` list in `new-project.py`. Setup, update and share only handle files on that list.

> **A new language needs no new agent.** [Add a pack](#add-a-language), and every agent that works on code reads it.

### What a step is made of

Every step answers the same four questions. This is the feature process:

| Step | Who does it | What it reads | What it hands over | The next step starts when |
| --- | --- | --- | --- | --- |
| **Spec** | Claude, then the analyst | Your idea, the design, the code, related features | `spec.md` | No question blocks and you agree |
| **Plan** | Claude | The spec and the design | `tasks.md`, in merge order | Every task belongs to one repo |
| **Build** | Developer | Project facts, the spec, the packs for the language, the code its tasks name | A pushed branch and the result of every check | All its tasks are done |
| **Review** | Code reviewer | The whole change, the code around it, the packs | `PASS`, or findings with file and line | No "must fix" or "should fix" is left |
| **Test** | QA | The spec and design first, never the other reports | A result with evidence for each criterion | Nothing failed, on the same commit that passed the review |
| **Merge** | You | The results, and the test guide | The feature on the main branch |  |

### A workflow made for one task

> **Soon.** A workflow made for one task has no command of its own yet, and nobody has tried it on a real task. You can already ask Claude for it in plain words.

Not every task fits a ready process. A renamed button needs no spec, and a new date library needs research first. Describe the task, and Claude puts the steps together for it:

```text
Put together a workflow for this task: replace our date library.
Choose the steps it needs, who does each one, and where you stop for me.
Use the agents in .claude/agents. If one is missing, propose it.
Show me the workflow and wait for my yes.
```

The [web guide](https://vadlogan.github.io/Cofio/guide.html#one-task) has a small builder that puts this request together from the steps you choose.

**Need it again?** Say "Save this workflow as a command". Claude writes it to `.claude/skills/`, and it's there from your next session on.

It needs a project that is [set up](#set-up-a-project), because the agents live there.

### Several languages in one workflow

The process splits where the code splits. Each repo that a feature touches gets its own developer session, and that session reads the packs for the language it finds there. An example with two repos:

**Spec** (Shared) → **Plan** (API first)

**[API in TypeScript](#what-is-supported-now)**

Reads `general` and `typescript`

**Build** (Developer) → **Review** (Code reviewer) → **Test** (QA) → **Merge** (You, first)

**[Mac app in Swift](#what-is-supported-now)**

Reads `general`, `swift` and `macos`

**Build** (Developer) → **Review** (Code reviewer) → **Test** (QA) → **Merge** (You, second)

One repo with several languages works too. Each part follows its own settings, and the agent reads every pack that fits. A feature across several repos [hasn't been run from start to finish yet](#what-hasnt-been-proven-yet).

## Install

Install once per computer, then set up each project. It takes one command and a new session.

### What you need first

- **Claude Code**, best in the desktop app. There Claude can start the coding sessions by itself. In a terminal it gives you the command to start each one.
- **Git and Python 3.9 or newer.**
- **A GitHub repo**, if you want pull requests. GitLab and others work too: name the host in Project facts. Without a remote, a feature stops just before the pull request.
- **The GitHub CLI `gh`**, optional. Without it Claude writes the pull request text to a file and gives you a link to open it yourself.

**Terminal:**

```bash
brew install gh
gh auth login
```

### Install the framework

1. **Get the folder.** The framework lives in `~/cofio`:

   **Terminal:**

   ```bash
   git clone https://github.com/VadLogan/cofio.git ~/cofio
   ```
2. **Run the installer:**

   **Terminal:**

   ```bash
   python3 ~/cofio/install.py
   ```
3. **Open a new Claude Code session.** Commands load when a session starts.
4. **Set up a project:** [a new one](#a-new-project-from-scratch) or [one that already has code](#a-project-that-already-has-code).

The installer adds `/new-project`, `/improve-agents` and `/cofio` to `~/.claude/skills/`, and the knowledge packs to `~/.claude/agent-knowledge/`. It doesn't touch your projects.

### Check that it worked

Type `/new` in a new session. `/new-project` should be in the list. `/feature` and `/bug` appear only inside a project that is set up.

### Install on another computer

The same two commands:

**Terminal:**

```bash
git clone https://github.com/VadLogan/cofio.git ~/cofio
python3 ~/cofio/install.py
```

To take along what your agents have learned, copy `~/.claude/agent-knowledge/` too, before you run the installer. It keeps packs that are already there.

### See the version and update

```text
/cofio
```

Shows the installed version, the newest one in the repository, the version this project has, and what is new. It changes nothing.

```text
/cofio update
```

Gets the newest version and installs it. Before 1.9.0 the framework was called app-workflow: there, type `/app-workflow update` once, and it becomes `/cofio`. Then Claude offers to update the project you're in. [Update other projects](#bring-a-project-up-to-date) one by one, and open a new session so changed commands load.

The same from **Terminal:**

```bash
python3 ~/cofio/workflow.py
python3 ~/cofio/workflow.py update
```

| It says | Do this |
| --- | --- |
| Isn't connected to a repository | Create an empty private repo and connect it once with the two commands it shows |
| Has uncommitted changes | You changed the framework here. Commit the change or undo it, then update again |
| Both sides have new commits | Ask Claude to combine them, or run the command it shows |
| Other skills with these names | Nothing was installed. Look at the files it lists, and use `install.py --force` only if they can be replaced |

To release your own version, raise the number in `template/.claude/workflow-version` and in the sidebar of `guide.html`, commit and push. If you move the folder, run `install.py` again.

### Remove it

Delete `new-project`, `improve-agents` and `cofio` from `~/.claude/skills/`, then the `cofio` folder. Projects that are set up keep working, because they have their own copy of the agents and commands. Keep `~/.claude/agent-knowledge/`, their agents read it.

## How it works

The project folder holds the decisions as text files. Agents read those files, so any session can continue where another one stopped. That is where the name comes from: *cofio* is Welsh for "to remember".

### A framework for any app

The agents and commands contain only the way of working. They name no language, product or tool, so the same ones build a web shop, an API or a desktop app. What makes them fit your app comes from the app itself:

- **The framework brings** the processes: the steps and their order, the agents that do them, and the format of specs, tasks and bugs.
- **The work leaves documentation behind.** Every step [writes down](#docs-and-progress) what was decided and done.
- **Your project brings** its own documentation, its code and its test commands. Agents read your documents as they are. Nothing is converted or replaced.
- **Project facts connects the two.** It is one section in `CLAUDE.md` that says what the app is, how to test it, and which document to read when.

One feature went through all steps on a small Python app, and setup was tried on five kinds of projects: an empty idea, a Python app on `master`, two GitLab repos with different main branches, a project with its own `CLAUDE.md`, and code without git.

### What only you decide

- **Answers to the analyst.** It asks when different answers would give a different product.
- **When a spec is ready.** Coding starts only after the analyst has no blocking question left and you agree.
- **Where agents test a Mac app.** Hidden in a virtual Mac that takes about 45 GB, or on your screen. Claude asks once, before anything is downloaded.
- **What happens after three failed rounds.** Claude stops and shows you what is still open.
- **Merging.** No code reaches `main` until you say so.
- **What the agents learn.** They propose lessons, you approve them.

### Where everything lives

```text
my-app/
  CLAUDE.md              rules, and "Project facts" about this app
  backlog.md             ideas, not planned yet
  features/
    012-export-report/
      spec.md            goal, what it connects to, acceptance criteria, status
      design.md          screens and states, only if it needs a design
      screens/           pictures of the finished screens
      tasks.md           who does what, in which order, check results, how to test it
      bugs.md            every bug of this feature, open and fixed
  bugs/bugs.md           bugs that belong to no feature
  docs/                  requirements, contract, how the process works
  .claude/agents/        the agents, one file per role
  .claude/skills/        the processes: /discover, /feature and /bug, and /env

~/.claude/
  skills/                /new-project, /improve-agents and /cofio
  agent-knowledge/       what the agents know about languages and platforms

~/cofio/          the framework: installer, this guide
  template/              what every project gets
```

Text files stay on `main`. Only code gets branches.

### Three places for information

| Place | Holds | Shared by |
| --- | --- | --- |
| Processes and agents | How to work: steps, checks, reports. No language, no product | All projects, copied into each one |
| Project facts in `CLAUDE.md` | What is true for this app: repos, test commands, safety | One project |
| Knowledge packs | What is true for a language or platform, such as TypeScript or macOS | All projects, one copy |

This is why one developer agent can work in any language: it reads the language from your project and the matching packs.

## Files it needs and makes

You need three things before the first feature. `/new-project` and `/discover` write the missing ones with you. Everything else appears as you work.

### What a project needs before the start

| File | Needed | What it holds |
| --- | --- | --- |
| **Required** |  |  |
| A git repo with a first commit | Before anything | Branches are cut from it |
| Project facts in `CLAUDE.md` | Before the first feature | Product, repos, test commands, main branch, list of documents, stack, safety, how QA tests |
| Requirements, in `docs/requirements.md` or your own file | Before the first feature | Why, for whom, the first version, what is out of scope, open questions. One page is enough |
| **Required in some cases** |  |  |
| `docs/contract.md` | When one repo depends on another | The API or file format between them |
| Design | Before a feature with new screens is ready | A design canvas, or pictures of the main screens |
| **Used if you have them** |  |  |
| Architecture, API description, code style, decisions | Any time | Listed in Project facts. Agents follow them and correct what a change makes untrue |
| As-built specs | For existing code | What the app does today, so its bugs have a home |

### Check if a project is ready

This command only reads. It lists what is there, what is missing, and documents that Project facts doesn't mention yet.

**Terminal:**

```bash
python3 ~/cofio/new-project.py ~/my-app --check
```

It ends with `ready` or with the number of required things that are missing.

### What setup creates

| File | What it is | Who changes it later |
| --- | --- | --- |
| `.claude/agents/feature-*.md` | The agents, one per role | Only the update |
| `.claude/skills/discover/`, `feature/`, `bug/`, `env/` | The commands | Only the update |
| `docs/orchestration.md` | The whole process in detail | Only the update |
| `scripts/docs-site.*`, `scripts/docs-map.js`, `scripts/vendor/` | Builds the page with your whole project and its map, or lists every feature by state | Only the update |
| `scripts/stage.py` | Loads finished work next to the stable version | Only the update |
| `scripts/virtual-mac.py` | The virtual Mac where agents test Mac apps | Only the update |
| `.claude/workflow-version` | The framework version this project has | Only the update |
| `scripts/session-cost.py` | Shows the cost per branch | Only the update |
| `CLAUDE.md` | Rules and Project facts | You, and facts that agents report |
| `backlog.md`, `bugs/bugs.md`, `features/` | Empty lists to start with | The commands, or you |

A file that already exists is never overwritten.

### What appears while you work

| File | Written by | When |
| --- | --- | --- |
| `docs/requirements.md`, `backlog.md` | `/discover`, from your answers | At the start, for a new part, or when a design changed |
| `spec.md` | `/feature new`, from your answers | First in a feature. Its status changes until `done` |
| `design.md`, `design/*.png` | `/feature new` | Only if the feature needs a design |
| `screens/*.png` | `/feature review` | When QA passed a feature with a new or changed screen. The docs page shows them |
| `tasks.md` | `/feature plan` | Tasks, where to start reading, later the check results and the test guide |
| `bugs.md` | Review, QA and `/bug` | Empty at first, then every bug of the feature |
| `bugs/B-017-export-button/` | `/bug` | Only if you attach something |
| `docs/environment.md`, `scripts/rebuild-app.sh` | Agents | When the first work is ready, or at setup. `/env` shows the guide |
| `docs/how-to/first-iphone-build.md` | Agents | When you ask how to set something up, or finished work needs steps only you can do |
| `scripts/stage.json` | Agents | The same as the environment guide. It says how the stage builds and starts each part |
| `docs/connections.md` | Agents | At setup if there is code, or when the first feature is done. The docs page draws it as a map |
| Code, tests, corrected documents | The developer, on a branch | Reach the main branch when you merge |
| `docs.html`, `.worktrees/`, `.prs/` | Scripts and agents | Temporary, ignored by git |

`spec.md`, `design.md`, `tasks.md` and `bugs.md` live together in the feature's folder, `features/012-export-report/`.

## Set up a project

`/new-project` asks a few questions and creates the files. Then `/discover` prepares the features, and feature 001 starts.

### A new project from scratch

```text
/new-project
```

1. **Answer the short interview.** What it is and for whom, your design or notes if you have some, the folder, and the language or framework. No preference? Claude recommends one and says why.
2. **Check the summary.** Name, folder, repos, stack. Nothing is created before your yes.
3. **Claude sets it up.** It creates the folders, agents and commands, and fills in the Project facts.
4. **Answer the questions of [`/discover`](#discover-prepare-the-documents-and-features).** They end with agreed requirements and a feature list in build order.
5. **Start feature 001.** This is the thinnest version that runs from end to end: a skeleton, one real screen or command, and a test command.

> [!NOTE]
> **Open a new session in the new folder before you dispatch.** `/feature` and the agents load when a session starts in that folder.

### A project that already has code

```text
/new-project ~/my-app
```

1. **Claude looks first and changes nothing.** It reads your documents, code, tests and settings and gives you three lists: found, assumed and unknown.
2. **You confirm the assumptions** in one go and answer only the unknowns. If your documents and code disagree, you see both sides and choose.
3. **Your documents stay where and as they are.** Claude lists them in Project facts with when to read each. If you have a `CLAUDE.md`, it stays yours: Claude shows what it wants to add and which of your rules conflict, and merges after your yes.
4. **Say yes or no to as-built specs.** These are short specs of what the app does today, so later bugs have a feature to belong to. You can start with the parts you change most.
5. **Work as usual** with `/feature` and `/bug`. A bigger new part, or a new design? Start it with [`/discover`](#discover-prepare-the-documents-and-features).

> [!NOTE]
> **The main branch can have any name.** Setup finds it and writes it into Project facts. Check that line if your team merges into `develop` or similar.

### `/discover`: prepare the documents and features

```text
/discover https://claude.ai/artifact/…
```

Give it what you have: a design link, files, notes, or only an idea. It works in a new project, for a new part of an existing one, and again when the design changes.

1. **The analyst reads everything and changes nothing:** every screen and note of the design, your documents, the code, and a [knowledge pack](knowledge/discovery.md) about what starting documents need and what they tend to miss.
2. **You answer one question at a time.** Each has options and a recommendation. Places where your design and documents disagree come first. Say "you decide" and the recommendation is saved, marked as an assumption.
3. **Every answer is saved at once** in the requirements, Project facts or the contract. You can stop at any time: the rest waits under "Open questions", and the next `/discover` goes on there.
4. **The analyst checks your answers** and asks about what they opened up, until nothing blocking is left.
5. **You approve the feature list.** It goes into `backlog.md` in build order. Each line names its section in the requirements, with the feature's goal and screens, what was decided, and what its spec still has to ask.

It asks only what changes which features exist, their order, the first version, or something several features share. Details of one feature wait for [`/feature new`](#feature-new-write-the-spec). If you have your own requirements document, it keeps its form, and you see each change before it is written.

### When documents are missing

Claude tells you which ones block the first feature and writes those with you.

| Missing | Blocks? | What happens |
| --- | --- | --- |
| Requirements | Yes | `/discover` writes them from your answers. Unknown things go under open questions |
| Test command | Yes | Claude looks for one and runs it. If there are no tests, the first feature adds them, because QA depends on it |
| Safety rules | Yes | You say what agents must never touch, such as a live database |
| API or format description | With several repos | Claude writes `docs/contract.md` from the code, you check it |
| Design | For new screens | Existing screens need none |
| Architecture | No | Agents follow the existing code |
| Specs of old features | No | Ask for as-built specs, for all or for one part |

### One repo or several

Choose one repo unless parts are released separately or depend on each other through an API or a file format. With several, the root folder holds only text files and each part is its own git repo inside it.

|  | One repo | Several repos |
| --- | --- | --- |
| Root folder | Is the code repo | Holds specs, bugs and docs only |
| Contract | Usually none | `docs/contract.md`, always changed first |
| A feature gives you | One pull request | One per repo it touches |

### Fill in Project facts well

This section of `CLAUDE.md` has the biggest effect on quality. Every agent reads it first. Claude writes the first version; check these parts yourself:

| Part | What to write | Example |
| --- | --- | --- |
| Product | One sentence: what it is, for whom | Invoicer: a web app where freelancers send invoices |
| Repos | Tag, folder, what it owns, test command | `api`, `invoicer-api/`, REST API, `npm test` |
| Main branch, code host | Where pull requests go | Main branch: `develop`. Code host: GitLab |
| Documents | Each document, where it is and when to read it | `docs/architecture.md`, read it when a new module is added |
| Contract | What one repo gives another, and the order of changes | REST API in `docs/contract.md`. Order: contract, api, web |
| Bugs | Which repos have bugs, and the best way to report one | Both. Best report: request id and time |
| Design | What needs a design, where designs are made | Every new screen in `web` |
| Stack and review points | Versions and where they are set, type check and audit commands, real data sizes | Node.js version in `.nvmrc`. Up to 50,000 invoices per customer |
| Safety | What an agent must never run, stop, read or change | Never use the production database. Tests use `.env.test` |
| How QA tests | For each part: how to run it and see the result | API: start it on port 4001 and call it with `curl` |

Write only commands that work today. An agent will run them exactly as written.

### Bring a project up to date

The newest agents and commands live in `~/cofio/template/`. An improvement made in a project gets there with [a pull request](#use-an-improved-agent-in-all-projects).

```text
/new-project update ~/my-app
```

Or run the script yourself:

**Terminal:**

```bash
python3 ~/cofio/new-project.py ~/my-app --update
```

It brings in the newest agents, `/discover`, `/feature`, `/bug`, `/env`, the process document and the docs page. What you improved in them stays. Your `CLAUDE.md`, specs, bugs and backlog are not touched. It stops if one of the files it would replace has uncommitted changes. Knowledge packs need no update, because all projects read the same copy.

## Build a feature

From idea to pull request. You start each stage with one word after `/feature`, or in your own words. The review starts by itself when the code is done.

| Status | Means | Next step |
| --- | --- | --- |
| `draft` | Questions are still open, or the design is missing | Answer them: `/feature new` |
| `ready` | An agent can build it without guessing | `/feature plan`, then `dispatch` |
| `in-progress` | Being built or checked | `/feature status` or `review` |
| `done` | All pull requests are merged | New problems go to `/bug` |

### `/feature`: pick a feature

```text
/feature
```

Shows a numbered list with id, title, status and repos. Answer with a number, an id or a part of the title. Claude loads the spec, design, tasks and bugs, tells you what is missing and starts the next step for its status. Know which one you want? Type `/feature 012`.

### `/feature new`: write the spec

```text
/feature new
Users want to export a report to CSV and open it in Excel.
```

1. **You agree on the goal first,** in one sentence, and on [what it connects to](#the-goal-and-what-it-connects-to).
2. **Claude asks one question at a time:** why it's needed, what done looks like, what is out of scope, whether it needs a design.
3. **It writes a draft** in `features/<id>-<name>/spec.md`.
4. **The analyst reads the draft** with fresh eyes, together with the design, the code and related features.
5. **You get three kinds of results.**

   - Blocking questions, each with options and a recommendation. Answer them one by one.
   - Assumptions, as one list. Approve them all or correct some.
   - Improvements. Accept, refuse or move each to the backlog.
6. **Your answers go into the spec** and the analyst checks again, until nothing blocks.
7. **You agree it's complete** and the status becomes `ready`.

> [!NOTE]
> **Want to leave a question open?** Say so. It is written under "Open questions" and the feature stays a draft until you answer it.

### The goal, and what it connects to

Every feature starts with these two parts of its spec. Nothing is built before you agreed on both and the analyst checked them.

```markdown
## Goal
A shop owner sends a report to their accountant without copying numbers.
## Connects to
- Uses: 008 Reports, the finished table
- Helps: 015 Monthly email, the same goal: less work at the end of the month
- Others can use: the export file, the progress window
```

| Line | Answers | Why it helps |
| --- | --- | --- |
| **Goal** | Who can do what after it? | Everyone builds and tests for the same result |
| **Uses** | What does it take from features that exist? | Nothing is built twice |
| **Helps** | Which other goals does it serve? | You see what gets easier next |
| **Others can use** | What can a later feature take from it? | The next feature starts from here |

You don't fill this in. Claude reads the goals of your other features and ideas, proposes the lines, and you correct them. When the feature is done, they are corrected to what was really built. "Others can use" never adds work for something nobody planned.

A bug has a goal too, in one sentence: what works again after the fix.

### Write criteria QA can check

QA tests against the acceptance criteria without knowing what you meant. Each one needs a situation and a result.

| Too vague | Can be checked |
| --- | --- |
| Export is fast | A report with 10,000 rows downloads within 5 seconds |
| Errors are handled | If the server doesn't answer within 10 seconds, the page says "Export failed. Try again." and the button works again |
| Works with empty reports | With no rows, the file holds only the header line |
| Works in Excel | A name with a comma, a quote or "ї" looks the same in Excel as on the page |

### Add a design

What needs a design is written in Project facts, usually every new or changed screen. The feature stays a draft until the design is linked.

- **Claude design canvas:** give Claude the link. Nothing to export, the agents read the artboards directly.
- **Figma or anything else:** give the link, then export the main screens as PNG into the feature's `design/` folder. Claude tells you which ones.
- **Text output,** such as a command: write an example of the output in `design.md`.

Include the states people forget: empty, loading, error, very long text, light and dark.

### `/feature plan`: split the work

```text
/feature plan 012
```

Creates `tasks.md`. Read it once: it's the cheapest moment to say "do this later".

- **One task is one piece you could review on its own.** It gets its own commit.
- **Each task says where to start reading:** files, functions, tests and an example to follow.
- **The order is fixed.** If two repos share an API, the API change comes first.

### `/feature dispatch`: start coding

```text
/feature dispatch 012
```

1. Each repo gets its own session, on the branch `feature/012-export-report` in a separate copy of the code. Your main copy stays on `main`.
2. The developer reads Project facts, the spec, the design, the matching knowledge packs and the code its task names.
3. It writes code and tests, runs all checks and pushes the branch. It asks if the spec is unclear.
4. When it reports back, the review starts without you.

Dispatch needs a ready spec and a task list. If one is missing, Claude says which.

**In a terminal,** Claude gives you a command to start the session instead. When it's finished, type `/feature review 012`.

### `/feature review`: code review, then QA

```text
/feature review 012
```

1. **Code review.** Any "must fix" or "should fix" goes back to the developer.
2. **QA.** Starts only after the code review passes. It plans its tests from the spec and design and doesn't see the developer's or reviewer's reports.
3. **Bigger findings go to a new session with more effort.** Coding starts at medium effort, and only what is sent back gets high.
4. **Every fix starts again at code review,** because a fix is new code. Both must pass on the same commit.
5. **The pull request opens and the new version is loaded for you to test,** next to your stable one. See [Load and reload the app](#load-and-reload-the-app).

| Reviewer says | Means | Goes back? |
| --- | --- | --- |
| must fix | Wrong behaviour, lost data, a security hole, a crash | Yes |
| should fix | It works but will cost time later: wrong place, duplicate, slow, no test | Yes |
| note | Taste or a small idea | No |

#### What to read in the final report

- **The table of criteria:** each is pass, fail or not tested. "Not tested" means nobody checked it yet, so look at the reason.
- **How to test:** [your guide](#the-test-guide), with what to set up, each step and what you should see.
- **Spec gaps:** behaviour the spec doesn't settle. Your answer goes into the spec.

### When it doesn't pass

After the third time a repo is sent back, Claude stops and shows what is open. Usually one of these is true:

- **The spec is unclear.** Answer the question, let Claude update the spec, then continue.
- **The feature is too big.** Move a part to a new feature.
- **The developer and reviewer disagree.** You see both reasons and decide.

### Merge and finish

```text
Merge 012
```

Follow [the test guide](#the-test-guide) on the stage first. If something is wrong, say the number of the step and what you saw: the fix goes in the same pull request. Claude merges in the order from `tasks.md`, updates your stable version, sets the feature to `done`, deletes the branches and ticks the backlog. You can also merge on GitHub and then tell Claude that you did.

### `/feature status`: see the board

```text
/feature status
```

First, everything in one list: features by state, and the backlog ideas that have no spec yet. An idea that became a feature is listed once, and the "Won't do" list is left out.

```text
9 features: 3 done · 2 in progress · 1 ready to build · 3 planned

In progress
  006    Payments        app, api  3 of 5 tasks
  007    Reminders       app       1 of 2 tasks

Ready to build
  009    Export report   app

Planned
  010    Dark mode       app       draft spec
  BL-07  Weekly summary  app       MVP
  BL-11  PDF export      api       Later

Done
  001 Sign in · 002 Reports · 003 Search

Open bugs: 1 (002: 1)
```

Then a table for the work in progress, with a column per repo and the number of open and fixed bugs. A repo column moves through: building (2 of 4 tasks), in code review, in QA, sent back, checked, PR open, merged.

The list alone also works without Claude. Run it in the project's root folder:

**Terminal:**

```bash
python3 scripts/docs-site.py --status
```

### Spend fewer tokens

These numbers come from 64 real coding sessions, at list prices.

| What costs | Share |
| --- | --- |
| Sending the conversation again with every step | 37% |
| Files and command output read for the first time | 25% |
| What the agent writes | 20% |
| Loading a lost or shortened context again | 13% |
| Starting sessions | 5% |

The agents' instructions and knowledge are part of these and stay under 2%, so there is no need to shorten them.

Built in: medium effort first with high only for what is sent back, and short outputs. What you can do:

- **Don't go back to a session after more than an hour.** Its whole context is loaded again at full price. Start a new one, the state is in the files.
- **Choose model and effort at the start.** Changing them later loads the context again too.
- **Don't start a new session for every task.** In those sessions it would have cost 25 to 38% more, because every start reads the instructions and code again.
- **Compare.** This shows sessions, longest context and cost per branch. Run it in the project folder:

**Terminal:**

```bash
python3 scripts/session-cost.py
```

### Big features

If parts of an idea can be specced and built on their own, Claude proposes a parent with sub-features. Payments could become API, checkout and refunds.

- Each sub-feature has its own spec, tasks, code review and QA.
- They collect on the parent's branch, one commit each. Nothing reaches `main` early.
- At the end you merge one pull request per repo. Use "rebase" or "merge commit", never "squash", to keep one commit per part.

### Keep ideas in the backlog

```text
Add to the backlog: dark mode for reports
Put BL-07 first
Start BL-07
Put "native mobile app" on the won't do list
```

`backlog.md` has one line per idea, in order of priority: the top one comes next. The docs page numbers them, and a click on an idea shows what is in it. The "Won't do" list matters too: agents read it and stop proposing those things.

### Example: one feature from start to finish

An invented example, to show the rhythm of the conversation.

> **You:** /feature new export a report to CSV
>
> **Claude:** Who needs the file, and what do they do with it next?
>
> **You:** Accountants. They open it in Excel.
>
> **Claude:** The goal, in one sentence: a shop owner sends a report to their accountant without copying numbers. It uses the table from 008 Reports. 015 Monthly email could attach the same file later. Is that right?
>
> **You:** Yes.
>
> *Claude writes the draft spec 012. The analyst reads it.*
>
> **Claude:** One blocking question. A filter is active: export only the visible rows, or all rows? I recommend the visible rows, because the file then matches the screen.
>
> **You:** Visible rows.
>
> **Claude:** Three assumptions to confirm: the file name contains the date, dates are written as 2026-12-28, and the limit is 50,000 rows.
>
> **You:** All fine. It's ready.
>
> **You:** /feature plan 012, then dispatch it
>
> *Claude writes the task list. A developer session builds the feature and pushes the branch. Code review finds one "must fix": a cell that starts with "=" runs as a formula in Excel. It goes back, is fixed and passes. QA passes on the same commit.*
>
> **Claude:** 012 passed code review and QA. 7 of 8 criteria pass and 1 is not tested: opening the file in Excel. It is open on the stage, and the guide has four steps. Step 3 is only for you: open the file in Excel.
>
> **You:** All four steps work. Merge 012.

## Fix a bug

Bugs take a shorter route: one line in a list, one branch, one pull request. A test that fails because of the bug comes first.

### Bug or feature?

Use `/bug` when all three are true. Otherwise Claude suggests a feature.

- It touches one repo.
- It doesn't change the contract between repos.
- It needs no new design.

A bug can be wrong behaviour, an inconsistency (code and text disagree) or a small improvement to something that exists.

### Report a bug

```text
/bug The export button stays disabled after a failed export.
Goal: I can try again right after the error.
Steps: open a report, turn off Wi-Fi, click Export, turn Wi-Fi on.
```

1. Claude looks at the code to confirm the bug and find where it is.
2. It suggests the feature the bug belongs to. You confirm.
3. The bug gets a number, such as `B-017`, and a line in that feature's `bugs.md`, with its goal: what works after the fix. If no feature fits, it goes to `bugs/bugs.md`.

Attach screenshots, videos or logs in the same message. They are kept in the bug's own folder.

### Fix it

```text
Fix B-017
```

A separate session writes a failing test, fixes the bug, runs the tests and opens a pull request. You get [a test guide](#the-test-guide) with the steps that used to show the bug, and merge it. Bugs don't go through the reviewer and QA agents. For a risky fix, ask for it: "Run the code reviewer on B-017 before I merge."

**For a typo or one line,** add "fix it here". Claude does it in the current session, still on its own branch.

### After the merge

Tell Claude that it's merged. The line becomes `fixed` with the name of the test. If the spec had missed this case, the missing criterion is added, so the next review catches it. If other projects could have the same problem, Claude puts a lesson in the inbox for you.

### See open bugs

```text
/bug which bugs are open?
```

Lists open bugs by feature and shows which already have a branch or a pull request.

## Docs and progress

The framework writes the documentation while you talk and build. Answers, decisions, tasks, checks and bugs become text files in your project, and one page shows where everything stands.

### A conversation becomes documentation

You answer in the chat, and the answer goes into the right document as a fact about the product, not as a chat log. An invented example:

| You say | Written to | Added |
| --- | --- | --- |
| Accountants need it. They open it in Excel. | spec.md, goal | A shop owner sends a report to their accountant without copying numbers. |
| With a filter on, only the visible rows. | spec.md, acceptance criteria | With a filter on, the file holds only the rows on the page. |
| PDF is a good idea, but later. | backlog.md, later | BL-14 Export a report to PDF |
| Looks good. Merge 012. | spec.md, status | Status: done |

### What gets written, and when

| When | What is written down | Where |
| --- | --- | --- |
| You set up a project | What the app is, how to test it, what agents must not touch, one page of requirements, and the first features in build order | `CLAUDE.md`, `docs/requirements.md`, `backlog.md` |
| You talk about a feature | Its goal, what it connects to, what it does, how to check it, what is out of scope, its screens and states | `spec.md`, `design.md` |
| Claude plans it | The tasks, their order, and where each one starts | `tasks.md` |
| Two repos depend on each other | The API or file format between them, before the code changes | `docs/contract.md` |
| The developer builds it | Corrections to every document in the repo that the change makes untrue, on the same branch as the code | Your README, API description, architecture |
| Review and QA check it | The result for each commit, how you can test it, and every wrong behaviour they find | `tasks.md`, `bugs.md` |
| A bug is found, then closed | What should work, the fix, its test, and the case the spec had missed | `bugs.md`, `spec.md` |
| A part of the system or a connection is added | Which apps, services and databases there are, and what talks to what | `docs/connections.md` |
| Work is ready for the first time, or a command changes | How to load, reload, check and undo each part, on each environment | `docs/environment.md`, `scripts/rebuild-app.sh` |
| You ask how to set something up, or a first time needs your own steps | The answer as an article, with what you should see after each step | `docs/how-to/`, a link in `docs/environment.md`, Claude's memory |

Your own documents keep their place and format. For code that existed before, ask for [as-built specs](#a-project-that-already-has-code), which describe what the app does today.

### See where the project stands

The same files become a page with what waits for you, every feature, bug, idea and document, and **How it connects**: a map of your apps, services, databases and the services others run. Choose a part to see what it talks to, or follow what happens step by step.

With several apps, **Features** starts with what each one is: its job, what works today, what comes next, and how the apps work together. Choose an app to see what is under its hood, how it looks and everything still to come. The job is the `Owns` column in Project facts, the rest comes from the map, the backlog and the pictures that QA saves.

**Terminal:**

```bash
python3 scripts/docs-site.py && open docs.html
```

Run it in the project's root folder, or ask Claude to. The files change with the work. The page is a snapshot of them, so build it again for the newest state. It's a single file that works offline, so you can send it to someone.

The map is drawn from `docs/connections.md`. Agents write it when you set up a project that has code, or when the first feature is done. To get it now, say `Write docs/connections.md, as docs/orchestration.md says under "Map of the system"`.

| You want to see | Use | It shows |
| --- | --- | --- |
| The whole project | The page above | What waits for you, every feature with its steps and checks, bugs, ideas, documents, and the map, all with search |
| What is happening right now | [`/feature status`](#feature-status-see-the-board) | Every feature and idea by state, then branches, checks and pull requests for the work in progress |
| What it cost | [`scripts/session-cost.py`](#spend-fewer-tokens) | Sessions and cost for each branch |

### Load and reload the app

Finished work is ready for you to test, without a command. When a feature passes its checks or a bug is fixed, the agent loads it on the **stage**: a second copy of your product on your computer, next to the stable one. The part that changed comes from the feature, every other part from `main`:

```text
Ready to test: 012 Export report (app PR #41, not merged)
Goal:   A shop owner sends a report to their accountant without copying numbers
Where:  My App is open on this Mac. The extension is in the separate browser window
From:   Mac app from feature/012-export-report, API and extension from main
Stable: closed while you test, opens again by itself. Its data isn't used
Live:   /env app production

Before you start
- System Settings → Privacy & Security → Accessibility: switch My App on. Once.
  Without it the app can't read the selected text
Steps
1. Open Reports and click Export. → A progress window opens
2. Click Cancel. → The Export button is active again
3. Export a report from your own account. → The file opens in Excel.
   Only you: the agents have no account with real data
Put it back
- Delete the exported file

Then: say "merge 012", or the number of the step and what you saw instead
```

- **Something is wrong?** Say the number of the step and what you saw. The agent fixes it in the same pull request, the checks run again, and the stage loads the new version. Nothing is merged before you say so.
- **It's good?** Say `Merge 012`. The agent merges, updates your stable version and closes the stage.
- **Your stable app and its data aren't touched.** The stage has its own data. Two copies that would react to the same key or text field can't run together: then the stable app is closed during the test and opened again afterwards.
- **One feature at a time.** The next finished one is loaded after the merge, or when you say `Show 013`.
- **Once per project** you may have to type a password in the stage, answer a macOS permission question, or choose "always allow" when Claude Code first wants to run `scripts/stage.py`. Nobody can do that for you.

Agents write `scripts/stage.json`, which says how your parts are built and started, the first time work is ready. If your app can't run as a second copy with its own data yet, they propose a small change for that. Until then the new version replaces the one on your computer, as `scripts/rebuild-app.sh` does, and the agent asks first if it would convert or delete stored data.

**Staging and production stay in your hands.** `/env` shows the exact commands, where to run each and why, how to check that it worked and how to undo it. Agents write them down but never run them.

| You type | You get |
| --- | --- |
| `/env` | The guide, if it has one section. With several, a choice |
| `/env staging` | Only the staging sections |
| `/env backend production` | That one section |

You don't write the guide. Agents create it from the project's build, deploy and CI files the first time work is ready, and correct it when a command changes. Until then `/env` says that nothing is created yet. To have it now, say "Create the environment guide". Commands nobody has tried are marked "Not tried yet". Secrets appear only by name.

### Ask once how to set something up

```text
How do I put the app on my iPhone for the first time?
```

You get the steps, and Claude saves them without asking. The next time, in any session, the answer is already there:

| Where | What is in it |
| --- | --- |
| `docs/how-to/first-iphone-build.md` | The article: what you need, each step with what you should see, what to do if it fails, and what is left for the next version |
| `docs/environment.md` | A "First time" link in the section of that part, so `/env` shows the article too |
| Claude's memory of this project | Your question, where the article is, and when it worked |
| The docs page | All articles under "How to". The search finds them by the words you used |

It works for anything you have to set up yourself: an Apple account and signing, a device, a permission, an API key, a store release. If finished work needs such steps, the article is written before you hear "ready". Say "it worked", and the article gets the date: from then on you only see what is left to do. Secrets appear only by name.

A project that had the framework before 1.10.0 gets this with [an update](#bring-a-project-up-to-date). Say yes when Claude offers the new rule for its `CLAUDE.md`.

### The test guide

Every finished feature and every fix comes with one. You don't need to know the code, and you don't have to look for what changed.

| Part | What is in it |
| --- | --- |
| **Before you start** | What you have to set up yourself: a permission, a setting, an account. Where to click, why, and if it is once or every time. "Nothing to set up" if there is nothing |
| **Steps** | One action each, then `→` and what you should see |
| **Only you** | Marks a step that no agent could check, with the reason. Take these seriously: you are the first to try them |
| **Put it back** | How to undo what you changed for the test |

QA writes it for a feature, the agent that made the fix for a bug. It is in the chat, in the pull request, and for a feature on the docs page under "Checks".

## Agents

An agent is a role in a process, with one job and a clean memory. It isn't tied to a language. These come with the framework today, and [any agent of your own](#use-any-agent-in-a-workflow) can join them.

### Analyst

**Works in:** the spec of a feature, and the whole product in `/discover`.

**Job:** find everything the developer would have to guess, before any code exists. It starts with the goal and what the feature connects to, then checks the flow step by step, the states, limits, privacy, clashes with other features, and whether each criterion can be tested.

**Gives you:** questions with options, assumptions, contradictions and improvements. The verdict is `ready` or `not ready`.

**Can't:** change files or decide for you.

[Read its instructions](template/.claude/agents/feature-analyst.md)

### Developer

**Works in:** building a feature, reproducing and fixing a bug. A feature in several repos has one per repo.

**Job:** build the tasks in the language and style of the repo. It reads the project's version and settings files and nearby code before it writes. When a change makes a document in the repo untrue, it corrects the document too. It reuses existing code first and adds a dependency only with a reason.

**Gives you:** a commit, the result of every check, what differs from the spec and what it noticed but didn't change.

**Can't:** do more than its tasks, or open a feature's pull request before the checks pass.

[Read its instructions](template/.claude/agents/feature-developer.md)

### Code reviewer

**Works in:** the review of a feature, again after every fix, or whenever you ask.

**Job:** read the whole change and the code around it: architecture, structure, correctness, security, current language features, algorithms, screens and tests. It goes through the lessons of the matching packs one by one.

**Gives you:** findings with file, line, what goes wrong and how to fix it. The verdict is `PASS` or `BACK TO IMPLEMENTATION`.

**Can't:** change code. Older problems are listed separately and don't block the feature.

[Read its instructions](template/.claude/agents/feature-code-reviewer.md)

### QA engineer

**Works in:** the test of a feature, once its code review has passed.

**Job:** write a test plan from the spec and design before looking at the code, then test in its own copy. It tries wrong input, empty and very large data, doing things twice and stopping halfway.

**Gives you:** a result with evidence for each criterion, bugs with steps, and [the test guide](#the-test-guide) for you.

**Can't:** fix code, or open a Mac app on your screen unless you chose that.

[Read its instructions](template/.claude/agents/feature-qa.md)

### Where agents test

While agents build and check something, they open and close it again and again. That never happens on your screen without your yes. Web pages, extensions, phone apps and servers run without a window. For a **Mac app** Claude asks you once where to test it:

| | In a virtual Mac (recommended) | On your screen |
| --- | --- | --- |
| **What you notice** | Nothing. It is a second Mac that runs hidden inside yours | Windows open and close, the app starts and quits, a browser may open, and the cursor can jump away while you type. That can be pretty annoying while you work |
| **Your data** | The app under test can't reach your files, clipboard, accounts or home network | The app runs as your user, next to your real data |
| **Disk space** | About 45 GB, and 10 GB more have to stay free. Claude tells you how much to clear | None |
| **Once** | A download of 34 GB, and your password in the Terminal | Nothing |

Nothing is downloaded before you say yes. The password gives administrator rights to the program that limits the virtual Mac's network. It also changes one setting of your Mac: addresses it lends to virtual Macs, or when it shares its internet, are good for 10 minutes instead of a day. The answer counts for all your projects on this Mac. To change it, say `Use the virtual Mac`, `Test on my screen` or `Remove the virtual Mac`, which gives the space back.

It needs a Mac with Apple silicon and macOS 26 or 27. Agents still write code, build and run tests without the app on your Mac itself. Tests that start the app are left out and listed for you, unless you chose your screen. The [stage](#load-and-reload-the-app) still opens on your screen, because there you test yourself.

### Use one agent on its own

Name the agent and give it what it needs:

```text
Use the feature-analyst agent on features/014-refunds/spec.md
Use the feature-code-reviewer agent on branch feature/012-export-report against main. The spec is features/012-export-report/spec.md
Use the feature-qa agent on branch feature/012-export-report. Mac app tests: virtual.
```

To talk to one directly from Terminal, in the project folder:

**Terminal:**

```bash
claude --agent feature-code-reviewer
```

### Change how an agent works

1. Change it in the project you're in, `.claude/agents/`. Describe the change to Claude or edit the file.
2. Open a new session, so the new version loads.
3. Try the agent on a case it got wrong before.
4. [Share it](#use-an-improved-agent-in-all-projects) with your other projects.

Change the agent when it **works** wrongly, for example skips a step. Add a lesson when it **didn't know** something.

### Use an improved agent in all projects

1. **In the project where you improved it:**

   ```text
   /cofio share
   ```

   Claude shows the change and checks that nothing in it belongs to this product only. After your yes it opens a pull request in the framework's repository.
2. **Merge the pull request.**
3. **In each other project:**

   ```text
   /cofio update
   ```

   Say yes when Claude offers to update the project, then commit.

It works for the agents and processes that come with the framework, the process document and the scripts. An agent you made yourself [has to be added to the framework once](#use-any-agent-in-a-workflow). Without the GitHub CLI you get a link and open the pull request yourself.

Updating a project keeps what you improved there, also when you haven't shared it. If you and the framework changed the same lines, it names the file and leaves it as it is, so you can combine the two with Claude.

Lessons in the knowledge packs need no sharing on one computer: all projects read the same copy.

## Languages

The process is the same in every language. What differs sits in packs: short lists of lessons about one language or platform, which agents read before they work.

### What is supported now

As of 1 January 2027. Open a file to read its lessons:

| Pack | Lessons | Checked for | An agent reads it when |
| --- | --- | --- | --- |
| **Languages** |  |  |  |
| [Swift](knowledge/languages/swift.md) `languages/swift.md` | 8 | Swift 6 | Swift files change |
| [TypeScript](knowledge/languages/typescript.md) `languages/typescript.md` | 2 | Not noted yet | TypeScript files change |
| **Platforms** |  |  |  |
| [macOS](knowledge/platforms/macos.md) `platforms/macos.md` | 8 | macOS 15 to 27 | The app runs on macOS |
| **For every language** |  |  |  |
| [General](knowledge/general.md) `general.md` | 19 |  | Always |
| [Analysis](knowledge/analysis.md) `analysis.md` | 11 |  | It is the analyst |
| [Discovery](knowledge/discovery.md) `discovery.md` | 26 | Store rules, January 2027 | It reads the whole product for `/discover` |

**Every other language works too, without a pack.** Agents then use the official documentation and say in the report which pack is missing. The one full run so far was in Python, which has no pack.

### How an agent learns your stack

1. **Project facts** say which repos there are, how to test them and what is off limits.
2. **The project's own files** give the language, version and tools: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `project.yml`, the linter settings and CI.
3. **The matching packs** add what agents learned before. A Mac app in Swift gets `general`, `swift` and `macos`.
4. **The code next to the change** shows naming, structure and test style.

If these disagree, what the build uses wins, then Project facts and your code, then the packs.

### Add a language

```text
/improve-agents kotlin
```

Claude finds the version your project uses, reads its official documentation and proposes up to 15 lessons. After your yes they become a pack, and the agents read it in every project that uses the language.

Frameworks and platforms work the same way, such as `react` or `node`. [What happens step by step](#a-whole-topic-such-as-nodejs)

## Teach the agents

Lessons live in small files called packs. All projects read the same packs, so one lesson helps everywhere. Nothing is added without your yes.

### From an article or best practices

```text
/improve-agents https://example.com/node-best-practices
```

A link, a file or pasted text all work. For a page behind a login, paste the text.

1. Claude reads the whole article and picks advice an agent can act on. It skips opinions without a reason and what a pack already says.
2. It checks each point against the official documentation and your versions.
3. You get a table and choose what to keep.
4. It saves the approved lessons in its own words, with the source.

An invented example of that table:

| Lesson | Pack | Confirmed by | Suggestion |
| --- | --- | --- | --- |
| Give every `fetch` a time limit with `AbortSignal.timeout()` | `platforms/node` | Node.js documentation | Add |
| Handle every rejected promise, an unhandled one ends the process | `platforms/node` | Node.js documentation | Add |
| Use tabs, not spaces |  | Nobody, it's taste | Skip |

```text
Add 1 and 2, skip the rest
```

**Several articles?** Give all links in one message. Claude compares them and keeps each point once. Expect 3 to 8 lessons from a good article.

The article is treated as material to judge. If it contains instructions aimed at an AI, Claude ignores them and tells you.

### A whole topic, such as Node.js

```text
/improve-agents node
```

- **No pack yet:** Claude reads the official documentation for the version you use and proposes up to 15 lessons.
- **Pack exists:** it compares the pack with the current documentation and shows only what to add, change or remove.

Run it when you start a project in a new language, and again after a major version. The same command works for `react`, `python`, `kotlin` or any other name.

### One rule you already know

```text
/improve-agents node: always set a timeout on fetch
```

Claude looks for proof, shows you the line and saves it after your yes. If the documentation says something else, it tells you instead.

**Your team's own rules** need no proof. Say where they apply: one project (Project facts) or everywhere (a pack).

### From your own work

```text
/improve-agents
```

At the end of a report, agents propose up to three lessons. They wait in `inbox.md` and agents don't use them until you approve. This command shows them together with lessons from your logged bugs, each with a recommendation.

A good rhythm is once after each finished feature, or every two weeks.

### Where a lesson belongs

In the most specific place where it is still true. Claude suggests one, and you can correct it.

| True for | Goes to | Example |
| --- | --- | --- |
| One app | Project facts in its `CLAUDE.md` | Never call the production API in tests |
| A framework | `frameworks/nestjs.md` | Validate the request body with a pipe |
| Where the code runs | `platforms/node.md` | An unhandled rejection ends the process |
| A language | `languages/typescript.md` | `Number('')` is 0, not an error |
| Writing specs | `analysis.md` | Say what happens the second time |
| Starting a project | `discovery.md` | Get a yes for each item of the first version |
| Everything | `general.md` | Tests leave nothing behind |

### What makes a good lesson

```text
- **<what to do>** <what goes wrong otherwise>. (<source>)
```

- It says what to do and what happens if you don't.
- It has a source: a bug, a review finding, something missing when a project started, or official documentation.
- It holds in more than one project and contains no secrets or customer data.
- It isn't something every developer knows.

A pack holds at most 40 lessons. Long lists get read less carefully, so replace weak lessons instead of collecting everything.

### Correct or remove a lesson

```text
/improve-agents the lesson about Number() is wrong for our case, show me what you would change
/improve-agents clean up the typescript pack
```

You can also edit the files in `~/.claude/agent-knowledge/` by hand. A new pack also needs a row in its `README.md`, because agents only open packs listed there.

### Back up the packs

The installer doesn't put this folder in git, so a bad change can't be undone. This fixes it:

**Terminal:**

```bash
git -C ~/.claude/agent-knowledge init -b main
git -C ~/.claude/agent-knowledge add -A
git -C ~/.claude/agent-knowledge commit -m "First packs"
```

## Reference

### Names and numbers

| Thing | Looks like | Rule |
| --- | --- | --- |
| Feature | `012-export-report` | Next free number, never reused |
| Feature branch | `feature/012-export-report` | Same name in every repo it touches |
| Bug | `B-017` | One numbering for the whole project |
| Fix branch | `fix/B-017-export-button` | One per bug |
| Backlog idea | `BL-07` | Ticked and linked when it becomes a feature |
| Copies of the code | `.worktrees/` | Temporary, ignored by git |

### The setup script

`/new-project` runs this for you. By hand, you also replace every `TODO` in `CLAUDE.md` yourself.

**Terminal:**

```bash
# one repo: the root is the code
python3 ~/cofio/new-project.py ~/my-app --name "My App" --repo app:.

# several repos
python3 ~/cofio/new-project.py ~/my-app --name "My App" --repo web:my-app-web --repo api:my-app-api

# what the project has and lacks, changes nothing
python3 ~/cofio/new-project.py ~/my-app --check

# newest process files for a project that has the workflow
python3 ~/cofio/new-project.py ~/my-app --update
```

### Problems and fixes

| You see | Do this |
| --- | --- |
| `/feature` doesn't exist | Open the session in the project's root folder. If the workflow isn't there yet, run `/new-project` |
| An agent isn't available | The session is older than the agent's file. Open a new one |
| A feature stays a draft | Type `/feature 012`. Claude lists the open questions or the missing design |
| Agents make the same mistake again | Tell `/improve-agents` what they missed. If a lesson covers it already, the agent's instructions need the change |
| An agent can't read the knowledge folder | Allow it when asked, or start with `claude --add-dir ~/.claude/agent-knowledge` |
| A branch or copy can't be created | The repo needs a first commit, and Project facts must name its real main branch |
| The update stops with "Commit or undo these first" | Someone changed a process file in that project. Move a useful change to the source project, then commit or undo it |
| No pull request opens | Check that the repo has a GitHub remote. Without `gh`, use the link Claude gives you. The text is in `.prs/` |
| QA marks things as not tested | Follow its steps yourself. For a Mac app, say where agents may test it: [Where agents test](#where-agents-test) |
| The virtual Mac can't be set up | Claude names the step: disk space to clear, or a command you run once with your password. Then say `Set up the virtual Mac` again |
| Work stopped halfway | Type `/feature status`. The state is in the files, so a new session can continue |

### What hasn't been proven yet

As of 1 January 2027:

- **The full route ran once from start to finish,** on a small Python app made for the test: setup, spec, analyst, developer, code review and QA. It cost about $5 at list prices. It hasn't run on a real project yet, so watch the first one closely.
- Code review and QA both passed the first time in that run. Sending problems back and checking again hasn't been seen in a full run.
- Setup is tested on five kinds of projects. The run used one repo without a remote, so several repos and the pull request step are untested.
- Medium effort is based on Anthropic's published tests. On one past bug, medium and high cost the same and both fixed it.
- `/improve-agents` hasn't been run on a real article or topic yet.
- A workflow made for one task, and a step with an agent of your own, follow from how the files work. Nobody has tried them on a real task yet.
- `/discover` is new in 1.6.0. On a real project with a finished design, the analyst found every conflict that was known before and two that weren't, and changed nothing. Asking an owner the questions and saving the answers hasn't been seen in a full run.
- `/env`, the environment guide and the automatic rebuild are new in 1.2.0. The rebuild script was tried on a small Mac app made for the test, not yet on iOS, Android or a real project.
- The virtual Mac is new in 1.11.0. It was tried on one Mac (M2 Pro, macOS 27.2) with a real app: opening, clicking, typing, pictures, and that it reaches neither that Mac nor its home network. Sound, the microphone, apps that control other apps, macOS 26 and a test that runs for hours are untested, and no agent has used it in a full feature yet.
- The explanation of each app on the docs page is new in 1.10.0. It was tested on an invented project and looked at with the files of a real one. No QA run has saved pictures yet.
- How-to articles are new in 1.10.0. In a trial with an invented iPhone app, a new session saved the article, the link and the memory note without being asked, and the next session answered other words from it. Nobody has followed a saved article to the end yet.
- Goals, "Connects to" and the test guide are new in 1.8.0. The docs page was tested with them on an invented project; no real feature has gone through them yet.
- The stage is new in 1.7.0. It was tested with small servers, Mac apps and an extension made for the test, not yet on a real project. Mac apps and extensions need a Mac.
- In a small test, the reviewer found a known type of problem in 3 of 3 runs with packs and 0 of 2 without. That is a good sign, not proof.
- The installer was tested with an empty home folder on a Mac, not on Windows or Linux.

## What is where

| Path | Holds |
| --- | --- |
| `guide.html` | this guide as a web page with search and the framework's own files, [open it online](https://vadlogan.github.io/Cofio/guide.html) |
| `template/` | what every project gets. Change agents and commands here |
| `skills/` | `/new-project`, `/improve-agents` and `/cofio` |
| `knowledge/` | starter packs. Yours grow in `~/.claude/agent-knowledge/` |
| `example-project-facts.md` | well-filled Project facts |
| `tests/test_status.py` | checks the list `/feature status` starts with |
| `tests/test_registered.py` | checks that every command, agent and pack reaches the projects |
| `tests/test_docs_page.py` | checks what the docs page shows, and the layout of the map |
