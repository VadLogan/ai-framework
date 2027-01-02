# Virtual Mac: agents test without disturbing the owner

Status: agreed with the owner on 2027-01-01. Size: medium. One new script with a test, and changes to the process text. Comes after the stage (1.7.0), on its own branch.

## Intent

While agents develop, they open, click and quit the product again and again. On the owner's own screen that means windows that blink, a browser that starts by itself and a cursor that jumps away. These runs move to a virtual Mac without a window. It costs disk space, so the owner decides, and knows what each choice means.

**Goals**

- With the virtual Mac, nothing an agent tests appears on the owner's screen.
- What runs there can't reach the owner's files, clipboard, accounts or other devices on their network.
- No disk space is used and nothing is downloaded before the owner's yes.
- The owner can change the answer and get the space back at any time.

**Not goals:** the stage, which still opens on the owner's own screen because they test there themselves. Building inside the virtual Mac. Macs with an Intel processor, Windows, Linux.

**It has failed if** something is downloaded without a yes, a test window appears on the owner's screen after they chose the virtual Mac, or an agent falls back to the owner's screen by itself because the virtual Mac didn't work.

## Approaches

1. **A virtual Mac, with the owner's consent (chosen by the owner).** Separate screen, browser, permissions and data. Costs about 45 GB.
2. **On the owner's own screen.** No extra space, but it disturbs. Stays as the second answer to the question.
3. **A second macOS user.** Little space, but starting apps in a background user's session is reported as unreliable. Dropped.

## What runs where

Only a Mac app needs the virtual Mac, so only a project with a Mac app gets the question. The rest never needs a window on the owner's screen, whatever the answer is:

| What is tested | Where |
| --- | --- |
| Web page, extension | A test browser without a window |
| iPhone app | The simulator, without opening its window |
| Server | In the background, with its own port and data |
| Mac app, and anything it works together with | Where the owner chose |

## The question

Asked once per Mac, not per project: every project uses the same virtual Mac. `/new-project` asks when the project has a Mac app. In a project that exists, the root session asks before the first `dispatch`, `review` or bug fix that has to open the app. The numbers come from the script, measured at that moment.

> **Agents have to open My App to test it. Where should they do that?**
>
> **In a virtual Mac (recommended).** A second Mac that runs hidden inside this one. You don't see the tests, and the app under test can't reach your files, clipboard or accounts. It takes about 45 GB of your disk. You have 20 GB free, so about 35 GB has to be cleared first. It is downloaded once (34 GB), and you type your password once, in the Terminal. You can remove it at any time and get the space back.
>
> **On this Mac, on your screen.** Takes no extra space. You will see the agent test: windows open and close, the app starts and quits, a browser may open, and the cursor can jump away while you type. That can be pretty annoying while you work. The app also runs as your user, next to your real data.

- **Until there is an answer,** agents open nothing on the owner's screen. They go on with everything that needs no window, and list the rest under "For the owner".
- **Virtual Mac, but too little space:** the agent says how much is missing and shows what takes the most space. It deletes nothing by itself. The answer is kept, and setup goes on when there is room.
- **On this Mac:** counts as permission for the developer and for QA (`Live app: allowed`), so QA doesn't ask for every run. The agent says so in one line before it starts. "Safety" in Project facts still wins.
- **Changing the answer:** the owner says "use the virtual Mac", "test on my screen" or "remove the virtual Mac".

The answer is in `~/.claude/cofio.json`, outside every project, because it belongs to this Mac and not to the code.

## How separate it is

| | Setting |
| --- | --- |
| Files | No shared folder. The script copies the built app in and the pictures out |
| Clipboard | Off (`--no-clipboard`). The image shares it with the Mac otherwise |
| Network | Internet only: not this Mac, not other devices at home. `--net-softnet` alone still lets it reach this Mac, so this Mac is blocked too, except for looking up internet addresses. This is what needs the password once: the owner types it in the Terminal, never the agent. The network program also shortens how long this Mac's addresses for virtual Macs are good, from a day to 10 minutes. |
| Accounts | No Apple Account, no sign-ins of the owner, test data only |
| After a test | Every run starts from a fresh copy, which is deleted afterwards |

**What it doesn't protect from,** and the owner is told when they ask how secure it is:

- Agents still edit, build and run tests that don't open the app on the Mac itself. UI tests, and unit tests that run inside the app, count as opening it: only with `screen`. Only the running app is separated.
- The image is made by the developers of Tart, not by Apple, and has two protections of macOS turned off (Gatekeeper and System Integrity Protection). So nothing of the owner's ever goes into it, and it can't show how macOS treats a downloaded app.
- It has internet, so a product that calls an online service still reaches it. Staging and production stay forbidden, as today.

## The tool

`scripts/virtual-mac.py`, the same in every project, Python 3.9 or newer without packages. It drives [Tart](https://tart.run), which is free to use on one's own Mac.

| Command | What it does |
| --- | --- |
| `status` | The owner's answer, whether it is set up, free space and what is needed. Changes nothing |
| `answer virtual` / `answer screen` | Keeps the owner's answer |
| `setup` | Only after the answer `virtual` and with enough space: downloads Tart and the image, settles the question about pictures, keeps the result |
| `start <id>` / `stop <name>` | A fresh copy without a window for that feature or fix. It prints the copy's name, such as `012-7f3a`, which every command below needs: projects share the virtual Mac, and each has a 012 / deletes that copy |
| `push <name> <path>`, `run <name> <command>`, `shot <name> <file>` | Copies the app in, runs a command there, brings a picture back |
| `click <name> <x> <y>`, `type <name> <text>` | The mouse, in pixels of that picture, and the keyboard |
| `remove` | Deletes the virtual Mac and says how much space came back |

- `setup` refuses if less than 10 GB would stay free, because macOS gets slow and unreliable on a full disk.
- One copy at a time. Another agent waits for it. Apple allows two per Mac, and memory is the real limit.
- If the virtual Mac doesn't start, the agent reports it. It never goes on the owner's screen instead.

## What changes

- New: `template/scripts/virtual-mac.py`, `tests/test_virtual_mac.py` (space check, answer, and that nothing is installed without a yes).
- `template/docs/orchestration.md`: a "Where agents test" section with the question, its only home.
- `feature-developer.md` and `feature-qa.md`: where to run each kind of part. Today the developer is told to look at the screen, without a place.
- `feature` and `bug` skills: ask before the first run, and put the answer in the brief.
- `skills/new-project/SKILL.md`: the question during setup. `new-project.py`: the script reaches new and updated projects. README and `guide.html`. Version 1.11.0.

## Calls made by the builder

- Once per Mac instead of per project, so the space is used once and the question comes once.
- The ready-made image with tools, not the smaller one without them (30 GB download): that one lacks the tool that lets agents run commands, take pictures and click.
- Tart's own download, checked against its published checksum, instead of Homebrew: Homebrew refuses to install anything when the Command Line Tools are old.
- Its own script instead of more commands in `stage.py`: the stage is for the owner's test, this is for the agents'.
- Our own script instead of `testvm`, a tool that does much of this: it comes with a paid app, and its pages name no way to turn the clipboard off or limit the network.

## Proven

Tried by hand on 2027-01-01 with a real Mac app and its sample data, on an M2 Pro with 32 GB and macOS 27.2, Tart 2.43.0 and the macOS 27 image.

| Question | What was seen |
| --- | --- |
| Does it stay out of sight? | Yes. No window and no Dock icon, and the program in front on the owner's Mac stayed the same. Sound is switched off, nobody listened for it |
| Does an app work in it? | Yes. Copied in whole, opened, pictured, clicked, and the second picture shows the result. A name with spaces is fine |
| How fast? | About 30 s from `start` until it answers, 5 s to stop. Copying the small app in, opening it, two pictures and a click: 9 s |
| Does the permission stay? | Yes. Once settled in the saved one, a fresh copy asked nothing. macOS keeps the date of its next question in a file there, and the script sets it far ahead |
| What can it reach? | With the final setting: the internet. Not the home router, not two services of this Mac, not the clipboard, no shared folder. Without protection it reached the router and both services |
| How much space? | 34 GB to download, about 40 GB on the disk, 3 GB more during a short test, given back when the copy is deleted |

Everything goes through `tart exec`, so SSH isn't needed. Clicks use what macOS has (`osascript`), so nothing is installed in the image.

Typing works too, umlauts and Cyrillic included, but no emoji (tried with the finished script).

**Not tried:** sound and the microphone, an app that controls other apps, an app signed with a certificate, a browser with an extension, macOS 26, two agents waiting for each other, and a test that runs for hours.
