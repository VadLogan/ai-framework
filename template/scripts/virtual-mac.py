#!/usr/bin/env python3
"""A virtual Mac where agents test Mac apps, so nothing opens on the owner's screen.

  virtual-mac.py status            the owner's answer, what is set up and the space it needs; changes nothing
  virtual-mac.py answer virtual    the owner agreed to the virtual Mac
  virtual-mac.py answer screen     the owner wants the tests on their own screen
  virtual-mac.py setup             download it, only after that yes and with enough space
  virtual-mac.py start 012         a fresh copy without a window, for the tests of 012 (or B-014). Prints its name,
                                   such as 012-7f3a: every command below needs it, so nobody gets into another's test
  virtual-mac.py push <name> <path>       copy an app or folder into ~/Apps of that copy
  virtual-mac.py run <name> "<command>"   run a shell command in it, such as: open ~/Apps/'My App.app'
  virtual-mac.py shot <name> <file.png>   a picture of its screen
  virtual-mac.py click <name> <x> <y>     click there, in pixels of that picture
  virtual-mac.py type <name> "<text>"     type into what has the focus; a line break is the Return key
  virtual-mac.py stop <name>              delete the copy
  virtual-mac.py remove                   delete everything and forget the answer

When to ask and what to say: "Where agents test" in docs/orchestration.md.
There is one per computer, for every project. Everything it makes is in ~/.local/share/virtual-mac and ~/.tart.
"""
import argparse, fcntl, hashlib, json, os, secrets, shlex, shutil, signal, stat, subprocess, sys, time
from pathlib import Path

SETTINGS = Path.home() / ".claude/cofio.json"
HERE = Path.home() / ".local/share/virtual-mac"
STATE = HERE / "run.json"  # who is testing and since when
IMAGES = {27: "ghcr.io/cirruslabs/macos-golden-gate-base:latest", 26: "ghcr.io/cirruslabs/macos-tahoe-base:latest"}
NEED, TEST, LEAVE = 45, 5, 10  # GB: the virtual Mac with a test running, the test alone, and what has to stay free for the owner's Mac
WAIT = int(os.environ.get("VIRTUAL_MAC_WAIT", 120))  # seconds it has to answer after the start
BASE, NEW, COPY = "agents-base", "agents-setup", "agents-run"  # the saved one, the one being made, the copy for a test
# Tart runs the virtual Mac, softnet limits its network. Not with Homebrew: it refuses when the Command Line Tools are old.
PROGRAMS = {
    "tart": ("https://github.com/openai/tart/releases/download/2.43.0/tart.tar.gz", "5816bc7d7c292bea1255a0f6a394d3765b07fe776ed899cf8e8de4459a2c1411"),
    "softnet": ("https://github.com/openai/softnet/releases/download/0.26.0/softnet.tar.gz", "8469759f9cdfaaba52a150b629877985129308461702bc074c3ad7727837db82"),
}
os.environ["PATH"] = f"{HERE}/tart/tart.app/Contents/MacOS:{HERE}/softnet:{os.environ['PATH']}"
# No window, sound, clipboard or folder of the owner. Softnet alone still lets it reach the owner's Mac, so that is
# blocked too, except for looking up internet addresses.
APART = ["--no-graphics", "--no-audio", "--no-clipboard", "--net-softnet", "--net-softnet-block=@host", "--net-softnet-allow=out proto udp @host port 53"]
# macOS asks every 30 days if pictures may be taken. Moves the next time to 2100, inside the virtual Mac.
SETTLE = """screencapture -x /tmp/first.png
file="$HOME/Library/Group Containers/group.com.apple.replayd/ScreenCaptureApprovals.plist"
plutil -convert xml1 "$file" && sed -i "" -E "s#<date>20[0-9]{2}-#<date>2100-#" "$file" && plutil -convert binary1 "$file" && killall replayd"""
# Mouse and keyboard with what macOS has. "System Events" would wait for a permission nobody can give.
HANDS = """ObjC.import('AppKit'); ObjC.import('CoreGraphics');
const send = event => { $.CGEventPost($.kCGHIDEventTap, event); delay(0.05); };
function run([what, a, b]) {
  if (what === 'click') {
    const scale = $.NSScreen.mainScreen.backingScaleFactor, at = {x: a / scale, y: b / scale};
    for (const kind of [$.kCGEventMouseMoved, $.kCGEventLeftMouseDown, $.kCGEventLeftMouseUp])
      send($.CGEventCreateMouseEvent(null, kind, at, $.kCGMouseButtonLeft));
  } else for (const letter of a)
    for (const down of [true, false]) {
      const event = $.CGEventCreateKeyboardEvent(null, letter === '\\n' ? 36 : 0, down), code = Ref('unsigned short');
      code[0] = letter.charCodeAt(0);  // a plain string would type only "a"
      if (letter !== '\\n') $.CGEventKeyboardSetUnicodeString(event, 1, code);
      send(event);
    }
}"""


class Stop(Exception):
    """A step that failed, in words for the agent."""


# The owner's answer

def settings():
    if not SETTINGS.exists():
        return {}
    try:
        return dict(json.loads(SETTINGS.read_text(encoding="utf-8")))
    except (ValueError, TypeError) as e:
        raise Stop(f"{SETTINGS} can't be read, correct it first: {e}")


def read_answer():
    return settings().get("tests")


def save_answer(answer):
    new = {k: v for k, v in settings().items() if k != "tests"}
    if answer:
        new["tests"] = answer
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(new, indent=1) + "\n", encoding="utf-8")


def need_yes():
    answer = read_answer()
    if answer == "screen":
        raise Stop("The owner chose their own screen for the tests")
    if answer != "virtual":
        raise Stop('There is no answer yet: ask the owner first, as "Where agents test" in docs/orchestration.md says')


# The computer

def output(*command):
    try:
        return subprocess.run(command, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:  # not a Mac
        return ""


def image():
    release = output("sw_vers", "-productVersion").split(".")[0]
    if output("sysctl", "-n", "hw.optional.arm64") != "1" or not release.isdigit() or int(release) not in IMAGES:
        raise Stop("The virtual Mac needs a Mac with Apple silicon and macOS 26 or 27")
    return IMAGES[int(release)]


def free_gb():
    return int(os.environ.get("VIRTUAL_MAC_FREE_GB") or shutil.disk_usage(Path.home()).free // 10**9)


def to_clear(need):
    return max(0, need + LEAVE - free_gb())


def space(need):
    clear = to_clear(need)
    return f"It needs {need} GB and {LEAVE} GB more have to stay free. There are {free_gb()} GB free" + (f": clear {clear} GB first" if clear else ", enough")


def install(name):
    """Downloads the program. Keeps it only if it is the file its makers published, and no other one is ever used."""
    if (HERE / name).exists():
        return
    url, digest = PROGRAMS[name]
    archive, fresh = HERE / f"{name}.tar.gz", HERE / f"{name}.new"
    try:
        if subprocess.run(["curl", "-fsSL", "-o", str(archive), url]).returncode:
            raise Stop(f"{url} can't be downloaded")
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise Stop(f"{url} is not the file its makers published, so it was deleted")
        shutil.rmtree(fresh, ignore_errors=True)
        fresh.mkdir()
        subprocess.run(["tar", "-xzf", str(archive), "-C", str(fresh)], check=True)
        fresh.rename(HERE / name)
    finally:
        archive.unlink(missing_ok=True)


# Virtual Macs

def tart(*args):
    r = subprocess.run(["tart", *args], capture_output=True, text=True)
    if r.returncode:
        raise Stop(f"tart {args[0]}: {(r.stderr or r.stdout).strip()}")
    return r.stdout


def machines(source="local"):
    """{name: is it running}"""
    return {m["Name"]: m["Running"] for m in json.loads(tart("list", "--source", source, "--format", "json"))} if (HERE / "tart").exists() else {}


def guest(*command, vm=COPY, **options):
    return subprocess.run(["tart", "exec", *(["-i"] if "stdin" in options else []), vm, *command], **options)


def answers(vm, seconds):
    try:
        return guest("true", vm=vm, capture_output=True, timeout=max(1, seconds)).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def boot(vm):
    log = HERE / "run.log"
    with open(log, "wb") as out:
        process = subprocess.Popen(["tart", "run", *APART, vm], stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)
    end = time.time() + WAIT
    while time.time() < end and process.poll() is None:
        if answers(vm, end - time.time()):
            return process
        time.sleep(0.5)
    raise Stop("The virtual Mac didn't start. " + log.read_text(encoding="utf-8", errors="replace").strip()[-800:])


def discard(vm):
    if machines().get(vm):
        tart("stop", vm, "--timeout", "5")
        end = time.time() + 30
        while machines().get(vm):
            if time.time() > end:
                raise Stop(f"{vm} doesn't stop")
            time.sleep(0.5)
    if vm in machines():
        tart("delete", vm)


def tester():
    """Whose test is running: its name and a sentence about it. Empty if none is."""
    return json.loads(STATE.read_text(encoding="utf-8")) if machines().get(COPY) else {}


def need_copy(name):
    now = tester()
    if not now:
        raise Stop("The virtual Mac is not running. Start it with `virtual-mac.py start <id>`")
    if now["name"] != name:
        raise Stop(f"{now['use']}, not by {name}")


# The commands

def status():
    print("Where agents test Mac apps:", {"virtual": "in the virtual Mac", "screen": "on their own screen"}.get(read_answer(), "no answer yet"))
    try:
        wanted = image()
    except Stop as e:
        print(e)
        return
    if BASE in machines():
        print("The virtual Mac is set up.", tester().get("use", "Nobody uses it now"))
    else:
        print("Not set up.", space(TEST if wanted in machines("oci") else NEED))


def setup():
    wanted = image()
    need_yes()
    if BASE in machines():
        print("The virtual Mac is set up already")
        return
    need = TEST if wanted in machines("oci") else NEED
    if to_clear(need):
        raise Stop(space(need))
    install("tart")
    install("softnet")
    softnet = HERE / "softnet/softnet"
    if not softnet.stat().st_mode & stat.S_ISUID:
        path = shlex.quote(str(softnet))
        raise Stop("The owner has to run this in the Terminal once and type their password. It gives administrator rights to softnet, the program that "
                   "limits the virtual Mac's network. Tell them that it also changes one setting of this Mac: addresses it lends to virtual Macs, or when it "
                   f"shares its internet, are good for 10 minutes instead of a day. Then run setup again:\nsudo chown root:wheel {path} && sudo chmod 4755 {path}")
    try:
        discard(NEW)
        if need == NEED:
            print("Downloading the virtual Mac, about 34 GB …", flush=True)
        if subprocess.run(["tart", "clone", wanted, NEW]).returncode:
            raise Stop("The download didn't finish")
        process = boot(NEW)
        if guest("sh", "-c", SETTLE, vm=NEW, capture_output=True, timeout=60).returncode:
            print("Note: macOS in the virtual Mac may ask if pictures may be taken. Click Allow there")
        guest("sudo", "/sbin/shutdown", "-h", "now", vm=NEW, capture_output=True, timeout=60)
        process.wait(timeout=60)
        tart("rename", NEW, BASE)
    except BaseException as e:
        discard(NEW)
        if isinstance(e, (Stop, subprocess.TimeoutExpired)):
            raise Stop(f"{e}\nNothing half-made is kept, run setup again")
        raise
    print("The virtual Mac is set up")


def start(by):
    need_yes()
    if BASE not in machines():
        raise Stop("There is no virtual Mac yet, set it up first: `virtual-mac.py setup`")
    now = tester()
    if now:
        raise Stop(f"{now['use']}. Wait until it is free. Only if that session has ended: `virtual-mac.py stop {now['name']}`")
    if to_clear(0):
        raise Stop(f"Only {free_gb()} GB are free on this Mac: clear {to_clear(0)} GB first")
    discard(COPY)  # left over when the Mac restarted during a test
    tart("clone", BASE, COPY)
    name, project = f"{by}-{secrets.token_hex(2)}", Path(__file__).resolve().parents[1].name
    STATE.write_text(json.dumps({"name": name, "use": f"In use by {name} of {project} since {time.strftime('%Y-%m-%d %H:%M')}"}), encoding="utf-8")
    try:
        boot(COPY)
    except BaseException as e:
        discard(COPY)
        if isinstance(e, Stop):
            raise Stop(f"{e}\nReport this. Don't test on the owner's screen instead")
        raise
    print(name, flush=True)
    print("The virtual Mac is ready. Every other command needs this name", file=sys.stderr)


def stop(name):
    if tester():
        need_copy(name)
    else:
        print("The virtual Mac is not running")
    discard(COPY)


def push(name, path):
    need_copy(name)
    source = Path(path).expanduser().resolve()
    if not source.exists():
        raise Stop(f"{source}: no such file")
    pack = subprocess.Popen(["tar", "-cf", "-", "-C", str(source.parent), source.name], stdout=subprocess.PIPE)
    there = guest("sh", "-c", 'mkdir -p ~/Apps && cd ~/Apps && rm -rf "./$1" && tar -xf -', "sh", source.name, stdin=pack.stdout)
    pack.stdout.close()  # or tar waits forever if the other side ended early
    if pack.wait() or there.returncode:
        raise Stop(f"{source} didn't arrive whole")
    print(f"~/Apps/{source.name}")


def run(name, command):
    need_copy(name)
    sys.exit(guest("sh", "-c", f'PATH="$PATH:/usr/sbin:/sbin"\n{command}').returncode)


def shot(name, file):
    need_copy(name)
    picture = guest("sh", "-c", "rm -f /tmp/shot.png; screencapture -x /tmp/shot.png && cat /tmp/shot.png", capture_output=True).stdout
    if not picture.startswith(b"\x89PNG"):
        raise Stop("macOS gave an empty picture")
    Path(file).expanduser().write_bytes(picture)


def hands(name, *what):
    need_copy(name)
    if any(ord(letter) > 0xFFFF for letter in what[-1]):
        raise Stop("emoji can't be typed, only letters and signs")
    try:
        r = guest("osascript", "-l", "JavaScript", "-e", HANDS, *what, capture_output=True, text=True, timeout=WAIT + len(what[-1]) * 0.2)  # a letter takes 0.1
    except subprocess.TimeoutExpired:
        raise Stop(f"{what[0]} timed out. Look at a picture before you go on, a part may have arrived")
    if r.returncode:
        raise Stop(f"{what[0]}: {r.stderr.strip()}")


def remove():
    if tester():
        raise Stop(tester()["use"])
    before = free_gb()
    for vm in (COPY, NEW, BASE):
        discard(vm)
    ours = {name.split(":")[0] for name in IMAGES.values()}  # ponytail: also takes the image if the owner uses Tart with it themselves; it can be downloaded again
    for name in machines("oci"):
        if name.split("@")[0].split(":")[0] in ours and name in machines("oci"):
            tart("delete", name)
    save_answer(None)
    shutil.rmtree(HERE)
    print(f"The virtual Mac is removed. {free_gb()} GB are free, before it was {before} GB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = ap.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    commands.add_parser("answer").add_argument("where", choices=["virtual", "screen"])
    commands.add_parser("setup"), commands.add_parser("remove")
    commands.add_parser("start").add_argument("id")
    for command, needs in {"stop": [], "push": ["path"], "run": ["shell"], "shot": ["file"], "click": ["x", "y"], "type": ["text"]}.items():
        its = commands.add_parser(command)
        for need in ["name", *needs]:
            its.add_argument(need, type=int if need in "xy" else str)
    a = ap.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # a tool that gave up waiting: clean up first
    simple = {"status": status, "answer": lambda: save_answer(a.where), "push": lambda: push(a.name, a.path), "run": lambda: run(a.name, a.shell),
              "shot": lambda: shot(a.name, a.file), "click": lambda: hands(a.name, "click", str(a.x), str(a.y)), "type": lambda: hands(a.name, "type", a.text)}
    alone = {"setup": setup, "remove": remove, "start": lambda: start(a.id), "stop": lambda: stop(a.name)}
    try:
        if a.command in simple:
            simple[a.command]()
            return
        HERE.mkdir(parents=True, exist_ok=True)
        with open(HERE / "lock", "w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX if a.command == "stop" else fcntl.LOCK_EX | fcntl.LOCK_NB)  # an unfinished stop would block everybody
            except OSError:
                raise Stop("Another command is setting up, starting or stopping the virtual Mac. Wait for it")
            alone[a.command]()
    except Stop as e:
        sys.exit(f"Stopped: {e}")


if __name__ == "__main__":
    main()
