# Virtual Mac Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Agents test Mac apps in a hidden virtual Mac, after the owner agreed to the disk space it takes.

**Architecture:** One script, `virtual-mac.py`, keeps the owner's answer per Mac and drives Tart: a saved virtual Mac, and a fresh copy of it for every test. The process text tells agents when to ask the question and where each kind of part is tested.

**Tech Stack:** Python 3.9 standard library, Tart 2.43.0 and softnet 0.26.0 from their GitHub releases, macOS 26 or 27 on Apple silicon.

**Spec:** `docs/superpowers/specs/2027-01-01-virtual-mac-design.md`

## Global Constraints

- Python 3.9 or newer, no packages. No other project is named anywhere in this repo.
- Nothing is installed or downloaded before `answer virtual`. The script deletes only what it made.
- `NEED = 45`, `LEAVE = 10` (GB, 1 GB = 10^9 bytes).
- Every run uses `--no-graphics --no-audio --no-clipboard --net-softnet --net-softnet-block=@host` and `--net-softnet-allow=out proto udp @host port 53` (one argument), and never `--dir`.
- The agent never types the owner's password and never falls back to the owner's screen.
- Version 1.11.0. Branch `feat/virtual-mac`, from `main` once 1.7.0 is merged, otherwise from `feat/stage`.

## Review Focus

- The Mac restarted or the agent died during a test: the next `start` removes the leftover copy and works. (Task 3)
- The download broke halfway: `setup` can be run again, and a half-made virtual Mac is never used for a test. (Task 3)
- The disk filled up after setup: `start` refuses below `LEAVE` and says how much to clear. (Task 3)
- Another agent runs `stop` during a test: refused, the test goes on. (Task 3)
- An app with a space in its name arrives complete. (Task 3)

---

### Task 1: Trial by hand (done on 2027-01-01)

All of it worked. What was seen is under "Proven" in the spec. What the next tasks take from it:

- **Programs:** `tart.tar.gz` and `softnet.tar.gz` from the releases of `github.com/openai/tart` (2.43.0) and `github.com/openai/softnet` (0.26.0), with their SHA-256 written in the script: `5816bc7d7c292bea1255a0f6a394d3765b07fe776ed899cf8e8de4459a2c1411` and `8469759f9cdfaaba52a150b629877985129308461702bc074c3ad7727837db82`. They live in `~/.local/share/virtual-mac/tart` and `/softnet`. Softnet has to be in `PATH` when `tart run` starts. Not Homebrew: it refused because of old Command Line Tools.
- **Password:** `sudo chown root:wheel <softnet> && sudo chmod 4755 <softnet>`, run by the owner. `setup` can tell that it is done by the set-user-ID bit.
- **Image:** `ghcr.io/cirruslabs/macos-golden-gate-base:latest` on macOS 27, `macos-tahoe-base` on macOS 26 (not tried).
- **`guest()`** is `tart exec [-i] agents-run …`. Its `PATH` has no `/sbin`.
- **Shutting down:** `sudo /sbin/shutdown -h now` in the guest, then wait until `tart run` has ended. Only then is the state saved and can the copy be deleted.
- **Picture question:** take one picture, then in `~/Library/Group Containers/group.com.apple.replayd/ScreenCaptureApprovals.plist` of the guest move every date to the year 2100 and run `killall replayd`. Clicking "Allow" is not dependable: the question isn't always in the same place.
- **Clicks:** `osascript -l JavaScript` with `CGEventPost`, in points of the 1024 × 768 screen. A picture has twice as many pixels. Talking to "System Events" hangs there.
- **`remove`** deletes `agents-base` and the downloaded image. They share their data, so deleting only one gives little back.

---

### Task 2: The answer and the space check

**Files:**
- Create: `template/scripts/virtual-mac.py`, `tests/test_virtual_mac.py`
- Modify: `new-project.py` (`PROCESS`), `tests/test_registered.py`

**Interfaces:**
- Produces: `class Stop(Exception)`; `read_answer() -> Optional[str]` (`"virtual"`, `"screen"` or `None`); `free_gb() -> int` (`VIRTUAL_MAC_FREE_GB` wins, for tests); `to_clear(need: int) -> int` = `max(0, need + LEAVE - free_gb())`; `tart(*args) -> subprocess.CompletedProcess`; `setup() -> None`.
- The answer is the key `tests` in `~/.claude/cofio.json`.

- [ ] **Step 1: Write the failing tests.** `box` is a temporary home with fake `tart`, `softnet` and `curl` first in `PATH`; all append their arguments to `calls.log`. `mac(box, *args, free=100, ok=True)` runs the script with that `HOME` and returns its output. `changed(box)` is the log without `tart list`.

```python
def test_nothing_without_a_yes(box):
    assert "no answer yet" in mac(box, "status")
    assert "ask the owner" in mac(box, "setup", ok=False)
    mac(box, "answer", "screen")
    assert "their own screen" in mac(box, "setup", ok=False)
    assert changed(box) == []

def test_space(box):
    mac(box, "answer", "virtual")
    for command, ok in (("status", True), ("setup", False)):
        out = mac(box, command, free=20, ok=ok)
        assert all(s in out for s in ("needs 45 GB", "20 GB free", "clear 35 GB")), out
    assert changed(box) == []
    assert "clear" not in mac(box, "status", free=55)

def test_answer_keeps_other_settings(box):
    file = box / ".claude/app-workflow.json"
    file.write_text('{"other": 1}')
    mac(box, "answer", "virtual")
    assert json.loads(file.read_text()) == {"other": 1, "tests": "virtual"}
```

- [ ] **Step 2: Run** `python3 tests/test_virtual_mac.py`. Expected: fails, the script is missing.
- [ ] **Step 3: Implement** `status`, `answer` and the checks at the start of `setup`, in this order: Apple silicon and macOS 26 or 27, the answer, the space. Argument parsing, `Stop` and the exit message follow `stage.py`.
- [ ] **Step 4: Register.** Add `"scripts/virtual-mac.py"` to `PROCESS`, and to `test_registered.py`: every `template/scripts/*.py` is in `PROCESS`.
- [ ] **Step 5: Run** `python3 tests/test_virtual_mac.py` and `python3 tests/test_registered.py`. Expected: `ok` from both.
- [ ] **Step 6: Commit** `virtual Mac: the owner's answer and the space it needs`.

---

### Task 3: Setup, test runs and removal

**Files:**
- Modify: `template/scripts/virtual-mac.py`, `tests/test_virtual_mac.py`

**Interfaces:**
- Consumes: everything Task 2 produces, and the decisions of Task 1.
- Produces the commands agents use: `setup`, `start <id>`, `stop <id>`, `push <path>`, `run <command>`, `shot <file>`, `remove`.
- `guest(command: list, stdin=None) -> subprocess.CompletedProcess` is the only function that knows how to reach the copy.
- Names: `agents-setup` (being made), `agents-base` (saved), `agents-run` (the copy). `~/.claude/virtual-mac-run.json` holds `{"by": "012", "pid": 123, "since": "14:05"}`.

- [ ] **Step 1: Write the failing tests.** The fake `tart` keeps its virtual Macs as folders, `tart run` sleeps until it is stopped, and `tart exec` runs the command in a folder of the box. `test_setup_is_whole_or_absent` starts with the answer `virtual`; the tests after it start with a finished setup.

```python
def test_setup_is_whole_or_absent(box):       # the fake breaks the first time
    assert "run setup again" in mac(box, "setup", ok=False)
    assert "set it up first" in mac(box, "start", "012", ok=False)
    mac(box, "setup")
    assert vms(box) == {"agents-base"}

def test_a_run(box):
    mac(box, "start", "012")
    line = next(c for c in changed(box) if c.startswith("tart run"))
    assert all(f in line for f in ("--no-graphics", "--no-audio", "--no-clipboard", "--net-softnet", "--net-softnet-block=@host", "port 53")) and "--dir" not in line
    assert "012" in mac(box, "start", "013", ok=False)      # says who is testing
    assert "012" in mac(box, "stop", "013", ok=False)       # and nobody else ends it
    mac(box, "push", str(box / "My App.app"))
    assert (guest_home(box) / "Apps/My App.app/Contents/MacOS/My App").exists()
    mac(box, "stop", "012")
    assert vms(box) == {"agents-base"}

def test_leftover(box):                       # the Mac restarted during a test
    mac(box, "start", "012"); kill_vm(box)
    mac(box, "start", "013"); mac(box, "stop", "013")

def test_refusals(box):
    assert "clear 6 GB" in mac(box, "start", "012", free=4, ok=False)
    assert "not running" in mac(box, "shot", str(box / "a.png"), ok=False)
    mac(box, "start", "012")
    assert "no such file" in mac(box, "push", str(box / "missing.app"), ok=False)
    assert "empty picture" in mac(box, "shot", str(box / "a.png"), ok=False)   # the fake returns nothing
    assert not (box / "a.png").exists()
    assert "012" in mac(box, "remove", ok=False)
    mac(box, "stop", "012")

def test_a_broken_start(box):                 # the fake never answers, VIRTUAL_MAC_WAIT=2
    assert "didn't start" in mac(box, "start", "012", ok=False)
    assert vms(box) == {"agents-base"}

def test_remove(box):
    assert "GB" in mac(box, "remove")
    assert vms(box) == set() and "no answer yet" in mac(box, "status")
```

- [ ] **Step 2: Run** `python3 tests/test_virtual_mac.py`. Expected: fails, `setup` does nothing after its checks.
- [ ] **Step 3: Implement `setup`.** Tart and softnet as Task 1 found, unless `tart` is already in `PATH`; if softnet lacks its rights, stop with the command from Task 1 for the owner; image to `agents-setup`; start it, settle the picture question; stop; `tart rename agents-setup agents-base`. A leftover `agents-setup` is deleted first.
- [ ] **Step 4: Implement the rest.** `start` waits for `guest(["true"])`, 120 seconds at most, and settles the 30-day picture question. `push` streams `tar` into `~/Apps`. `shot` writes the file only if the picture isn't empty. `remove` also deletes the downloaded image and the answer, and prints the space that came back.
- [ ] **Step 5: Run** `python3 tests/test_virtual_mac.py`. Expected: `ok`, in under a minute.
- [ ] **Step 6: Run it for real** with the app from Task 1: `setup`, `start 001`, `push`, `run "open …"`, `shot`, `stop 001`. Expected: a picture of the app, and nothing on this Mac's screen.
- [ ] **Step 7: Commit** `virtual Mac: setup, a fresh copy for every test, removal`.

---

### Task 4: The question and the process text

**Files:**
- Modify: `template/docs/orchestration.md`: new "Where agents test" before "Stage"; rows in the "Files" tables beside `scripts/stage.py`; the line "QA doesn't launch the app unless…"
- Modify: `template/.claude/agents/feature-developer.md` ("look at the result yourself"), `template/.claude/agents/feature-qa.md` (the brief, "Live app")
- Modify: `template/.claude/skills/feature/SKILL.md` (`dispatch` step 2 and brief, `review` QA step), `template/.claude/skills/bug/SKILL.md` (brief, step 4), `skills/new-project/SKILL.md` (step 3)
- Modify: `README.md`, `guide.html` (the same places as commit `7aefb15`), `template/.claude/workflow-version` (1.11.0)

**Interfaces:**
- Consumes: the commands of Task 3. `status` gives the numbers for the question.
- Produces: the brief line `Mac app tests: virtual | screen | not answered`. It replaces `Live app: allowed | not allowed` everywhere.

- [ ] **Step 1: "Where agents test".** The table "What runs where", the question word for word, the rules under it and "What it doesn't protect from", all from the spec. This section is their only home; the other files link to it. Add: if the id that holds the virtual Mac belongs to a session that has ended, `stop <that id>` frees it.
- [ ] **Step 2: Agents and skills.** Each says in a line or two when to ask, what the brief line means, and that `not answered` means nothing opens on the owner's screen.
- [ ] **Step 3: README, guide and version.** The guide's list of limits says what the trial did and didn't cover.
- [ ] **Step 4: Check.** `grep -rn 'Live app' template README.md guide.html` finds nothing. All files in `tests/` print `ok`. In a throwaway project from `new-project.py`, `--check` ends with `ready`.
- [ ] **Step 5: Commit** `1.11.0: agents test Mac apps in a virtual Mac, if the owner agrees`.
