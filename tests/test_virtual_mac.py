#!/usr/bin/env python3
"""Check `virtual-mac.py` with stand-ins for Tart, in a throwaway home folder. Run: python3 tests/test_virtual_mac.py
Nothing is downloaded and no virtual Mac starts. `test_virtual_mac.py real` uses the one this Mac has, for about a minute."""
import fcntl, json, os, re, signal, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "template/scripts/virtual-mac.py"
HERE = ".local/share/virtual-mac"

# Keeps its virtual Macs as folders. A file named like a failure in the box makes that step fail.
TART = r'''#!/usr/bin/env python3
import json, os, shutil, subprocess, sys, time
from pathlib import Path
box, args = Path(os.environ["BOX"]), sys.argv[1:]
with open(box / "calls.log", "a") as log:
    log.write(" ".join(["tart", *args]) + "\n")
vms, command = box / "vms", args[0]
folder = lambda name: vms / name.replace("/", "_")
if command == "list":
    source = args[args.index("--source") + 1]
    found = [v for v in sorted(vms.iterdir()) if v.name.startswith("ghcr.io") == (source == "oci")]
    print(json.dumps([{"Name": v.name.replace("_", "/"), "Running": (v / "running").exists(), "Source": source} for v in found]))
elif command == "clone":
    source, target = map(folder, args[1:])
    if args[1].startswith("ghcr.io") and (box / "broken-download").exists():
        sys.exit("the connection was lost")
    if not source.exists():
        (source / "home").mkdir(parents=True)
    shutil.copytree(source, target)
elif command == "run":
    vm = folder(args[-1])
    (vm / "running").touch()
    while (vm / "running").exists():
        time.sleep(0.05)
elif command == "exec":
    args = [a for a in args[1:] if a != "-i"]
    vm = folder(args[0])
    if not (vm / "running").exists() or (box / "never-answers").exists():
        sys.exit("no connection")
    env = {**os.environ, "HOME": str(vm / "home"), "VM": str(vm), "PATH": f"{box}/guest:/usr/bin:/bin"}
    sys.exit(subprocess.run(args[1:], env=env, cwd=vm / "home").returncode)
elif command == "stop":
    (folder(args[1]) / "running").unlink()
elif command == "delete":
    for name in args[1:]:
        shutil.rmtree(folder(name))
elif command == "rename":
    folder(args[1]).rename(folder(args[2]))
'''
# What the fresh macOS inside does: it notes when to ask about pictures again.
SCREENCAPTURE = r'''#!/bin/sh
for file; do :; done
[ -e "$BOX/blank" ] && : > "$file" || printf '\211PNG picture' > "$file"
approvals="$HOME/Library/Group Containers/group.com.apple.replayd"
[ -e "$approvals" ] && exit 0
mkdir -p "$approvals"
plutil -create binary1 "$approvals/ScreenCaptureApprovals.plist"
plutil -insert next -date 2027-01-31T16:32:11Z "$approvals/ScreenCaptureApprovals.plist"
'''
SW_VERS = '#!/bin/sh\ncat "$BOX/version"\n'


def program(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


def new_box(tmp, name, answer=None):
    box = Path(tmp).resolve() / name
    (box / ".claude").mkdir(parents=True)
    (box / "vms").mkdir()
    (box / "version").write_text("27.2\n")
    program(box / HERE / "tart/tart.app/Contents/MacOS/tart", TART)
    program(box / HERE / "softnet/softnet", "#!/bin/sh\n")
    (box / HERE / "softnet/softnet").chmod(0o4755)
    program(box / "bin/sw_vers", SW_VERS)
    program(box / "bin/curl", '#!/bin/sh\necho "curl $*" >> "$BOX/calls.log"\nfor file; do [ "$last" = -o ] && echo "not the real one" > "$file"; last="$file"; done\n')
    program(box / "guest/screencapture", SCREENCAPTURE)
    program(box / "guest/killall", "#!/bin/sh\n")
    program(box / "guest/osascript", '#!/bin/sh\nwhile [ "$1" != -e ]; do shift; done\nshift 2\n[ -e "$BOX/slow-hands" ] && sleep 5\necho "hands $*" >> "$BOX/calls.log"\n')  # or a test would click on the real screen
    program(box / "guest/sudo", '#!/bin/sh\n[ "$*" = "/sbin/shutdown -h now" ] && rm "$VM/running"\n')
    if answer:
        mac(box, "answer", answer)
    return box


def begin(box, *args, free=100):
    env = {**os.environ, "HOME": str(box), "BOX": str(box), "PATH": f"{box}/bin:/usr/bin:/bin:/usr/sbin:/sbin",
           "VIRTUAL_MAC_FREE_GB": str(free), "VIRTUAL_MAC_WAIT": "3"}
    return subprocess.Popen([sys.executable, str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)


def mac(box, *args, free=100, ok=True):
    process = begin(box, *args, free=free)
    try:
        out, err = process.communicate(timeout=20)
    finally:
        process.kill()
    assert (process.returncode == 0) == ok, f"{args}: exit {process.returncode}\n{out}{err}"
    assert "Traceback" not in err, err
    return out + err


def start(box, by):
    """The name to use in the other commands."""
    return mac(box, "start", by).split()[0]


def changed(box):
    """Everything that ran and could have changed something."""
    log = box / "calls.log"
    return [line for line in log.read_text().splitlines() if not line.startswith("tart list")] if log.exists() else []


# The answer and the space

def test_nothing_without_a_yes(tmp):
    box = new_box(tmp, "consent")
    assert "no answer yet" in mac(box, "status")
    assert "ask the owner" in mac(box, "setup", ok=False)
    mac(box, "answer", "screen")
    assert "their own screen" in mac(box, "setup", ok=False)
    assert "their own screen" in mac(box, "status")
    assert changed(box) == []


def test_space(tmp):
    box = new_box(tmp, "space", "virtual")
    for command, ok in (("status", True), ("setup", False)):
        out = mac(box, command, free=20, ok=ok)
        assert all(s in out for s in ("needs 45 GB", "20 GB free", "clear 35 GB")), out
    assert changed(box) == []
    assert "clear" not in mac(box, "status", free=55)


def test_answer_keeps_other_settings(tmp):
    box = new_box(tmp, "settings")
    file = box / ".claude/cofio.json"
    file.write_text('{"other": 1}')
    mac(box, "answer", "virtual")
    assert json.loads(file.read_text()) == {"other": 1, "tests": "virtual"}
    file.write_text('{"other": 1')  # somebody's typing mistake: say so, never write over it
    assert "can't be read" in mac(box, "answer", "screen", ok=False)
    assert file.read_text() == '{"other": 1'


def test_another_computer(tmp):
    box = new_box(tmp, "old", "virtual")
    (box / "version").write_text("15.6\n")
    assert "macOS 26 or 27" in mac(box, "setup", ok=False)
    assert "macOS 26 or 27" in mac(box, "status")
    assert changed(box) == []


# Setup, test runs and removal

def ready(tmp, name):
    box = new_box(tmp, name, "virtual")
    mac(box, "setup")
    return box


def vms(box):
    return {v.name for v in (box / "vms").iterdir() if not v.name.startswith("ghcr.io")}


def test_setup_is_whole_or_absent(tmp):
    box = new_box(tmp, "setup", "virtual")
    (box / "broken-download").touch()
    assert "run setup again" in mac(box, "setup", ok=False)
    assert "set it up first" in mac(box, "start", "012", ok=False)
    (box / "broken-download").unlink()
    (box / "never-answers").touch()  # downloaded, but it doesn't start
    assert "run setup again" in mac(box, "setup", ok=False)
    assert vms(box) == set()
    (box / "never-answers").unlink()
    assert "Downloading" not in mac(box, "setup", free=20)  # the download is there already, so its space isn't needed again
    assert vms(box) == {"agents-base"}
    assert "set up" in mac(box, "status") and "Not set up" not in mac(box, "status")
    before = changed(box)
    assert "already" in mac(box, "setup") and changed(box) == before


def test_setup_settles_the_picture_question(tmp):
    box = ready(tmp, "question")
    plist = box / "vms/agents-base/home/Library/Group Containers/group.com.apple.replayd/ScreenCaptureApprovals.plist"
    assert "2100-01-31" in subprocess.run(["plutil", "-p", str(plist)], capture_output=True, text=True).stdout


def test_setup_needs_the_password_step(tmp):
    box = new_box(tmp, "password", "virtual")
    softnet = box / HERE / "softnet/softnet"
    softnet.chmod(0o755)
    out = mac(box, "setup", ok=False)
    assert f"sudo chown root:wheel {softnet} && sudo chmod 4755 {softnet}" in out, out
    assert changed(box) == []  # before the long download, so the owner isn't called back after it


def test_setup_refuses_other_programs(tmp):
    box = new_box(tmp, "checksum", "virtual")
    for name in ("tart/tart.app/Contents/MacOS/tart", "softnet/softnet"):
        (box / HERE / name).parent.mkdir(exist_ok=True)
        (box / HERE / name).rename(box / "bin" / Path(name).name)  # one from somewhere else, which nobody compared
    subprocess.run(["rm", "-r", str(box / HERE)], check=True)
    assert "not the file its makers published" in mac(box, "setup", ok=False)
    assert [c.split()[0] for c in changed(box)] == ["curl"]
    assert not list((box / HERE).glob("tart*"))


def test_a_run(tmp):
    box = ready(tmp, "run")
    me = start(box, "012")
    boots = [c for c in changed(box) if c.startswith("tart run")]
    assert [b.split()[-1] for b in boots] == ["agents-setup", "agents-run"]
    for line in boots:
        for flag in ("--no-graphics", "--no-audio", "--no-clipboard", "--net-softnet", "--net-softnet-block=@host", "--net-softnet-allow=out proto udp @host port 53"):
            assert flag in line, line
        assert "--dir" not in line
    assert me in mac(box, "status")

    app = box / "My App.app/Contents/MacOS/My App"
    program(app, "one")
    program(app.with_name("old helper"), "")
    mac(box, "push", me, str(box / "My App.app"))
    app.with_name("old helper").unlink()
    app.write_text("two")
    assert "~/Apps/My App.app" in mac(box, "push", me, str(box / "My App.app") + "/")
    there = box / "vms/agents-run/home/Apps/My App.app/Contents/MacOS"
    assert [p.name for p in there.iterdir()] == ["My App"] and (there / "My App").read_text() == "two"  # the new build, nothing left of the old one
    assert os.access(there / "My App", os.X_OK)

    assert "two" in mac(box, "run", me, "cat ~/Apps/'My App.app'/Contents/MacOS/*")
    assert "went wrong" in mac(box, "run", me, "echo went wrong >&2; exit 3", ok=False)
    mac(box, "click", me, "150", "350")
    mac(box, "type", me, "two words")
    assert "emoji" in mac(box, "type", me, "done 😀", ok=False)
    assert [c for c in changed(box) if c.startswith("hands")] == ["hands click 150 350", "hands type two words"]
    mac(box, "shot", me, str(box / "a.png"))
    assert (box / "a.png").read_bytes().startswith(b"\x89PNG")
    mac(box, "stop", me)
    assert vms(box) == {"agents-base"} and me not in mac(box, "status")
    assert not (box / "vms/agents-base/home/Apps").exists()  # the saved one stays clean


def test_only_who_started_it(tmp):  # other projects have a 012 too, and so has the other repo of the same feature
    box = ready(tmp, "others")
    me = start(box, "012")
    out = mac(box, "start", "012", ok=False)
    assert all(s in out for s in (time.strftime("%Y-%m-%d"), "template", f"stop {me}")), out  # since when, which project, and the way out if that session is gone
    before = changed(box)
    for command in (["stop", "012"], ["push", "012", str(box / "bin")], ["run", "012", "true"], ["shot", "012", str(box / "a.png")], ["click", "012", "1", "2"], ["type", "012", "a"]):
        assert me in mac(box, *command, ok=False)
    assert changed(box) == before
    mac(box, "stop", me)
    assert start(box, "012") != me


def test_stop_waits_for_its_turn(tmp):  # others ask all the time if it is free
    box = ready(tmp, "turn")
    me = start(box, "012")
    with open(box / HERE / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        process = begin(box, "stop", me)
        time.sleep(1)
    assert process.wait(timeout=20) == 0, process.stderr.read()
    assert vms(box) == {"agents-base"}


def test_killed_halfway(tmp):  # the agent's tool gave up waiting
    box = new_box(tmp, "killed", "virtual")
    for command, left in (["setup"], set()), (["start", "012"], {"agents-base"}):
        (box / "never-answers").touch()
        process = begin(box, *command)
        end = time.time() + 10
        while not list((box / "vms").glob("agents-[sr]*/running")):
            assert time.time() < end and process.poll() is None
            time.sleep(0.05)
        process.send_signal(signal.SIGTERM)
        process.wait(timeout=20)
        assert vms(box) == left
        (box / "never-answers").unlink()
        mac(box, "setup")


def test_push_breaks_off(tmp):  # its disk is full
    box = ready(tmp, "full")
    me = start(box, "012")
    (box / "big.app").write_bytes(bytes(3_000_000))
    program(box / "guest/tar", "#!/bin/sh\nexit 1\n")
    assert "didn't arrive whole" in mac(box, "push", me, str(box / "big.app"), ok=False)


def test_long_text(tmp):  # a letter takes 0.1 seconds
    box = ready(tmp, "long")
    me = start(box, "012")
    (box / "slow-hands").touch()
    mac(box, "type", me, "x" * 40)
    assert len(mac(box, "type", me, "x", ok=False)) < 200  # says so, without the whole program


def test_leftover(tmp):  # the Mac restarted during a test
    box = ready(tmp, "leftover")
    mac(box, "start", "012")
    (box / "vms/agents-run/running").unlink()
    me = start(box, "013")
    assert me in mac(box, "status")
    mac(box, "stop", me)
    assert vms(box) == {"agents-base"}


def test_refusals(tmp):
    box = ready(tmp, "refusals")
    assert "clear 6 GB" in mac(box, "start", "012", free=4, ok=False)
    for command in (["shot", "012", str(box / "a.png")], ["push", "012", str(box / "bin")], ["run", "012", "true"], ["click", "012", "1", "2"], ["type", "012", "a"]):
        assert "not running" in mac(box, *command, ok=False)
    assert "not running" in mac(box, "stop", "012")
    me = start(box, "012")
    assert "no such file" in mac(box, "push", me, str(box / "missing.app"), ok=False)
    (box / "blank").touch()
    assert "empty picture" in mac(box, "shot", me, str(box / "a.png"), ok=False)
    assert not (box / "a.png").exists()
    assert me in mac(box, "remove", ok=False)
    mac(box, "stop", me)
    mac(box, "answer", "screen")  # they changed their mind: the virtual Mac isn't used against their word
    assert "their own screen" in mac(box, "start", "012", ok=False)


def test_a_broken_start(tmp):
    box = ready(tmp, "broken")
    (box / "never-answers").touch()
    out = mac(box, "start", "012", ok=False)
    assert "didn't start" in out and "Don't test on the owner's screen instead" in out, out
    assert vms(box) == {"agents-base"}


def test_remove(tmp):
    box = ready(tmp, "remove")
    (box / ".claude/cofio.json").write_text('{"other": 1, "tests": "virtual"}')
    (box / "vms/somebody-elses").mkdir()
    assert "GB" in mac(box, "remove")
    assert [v.name for v in (box / "vms").iterdir()] == ["somebody-elses"]  # the downloaded image went too
    assert "no answer yet" in mac(box, "status")
    assert json.loads((box / ".claude/cofio.json").read_text()) == {"other": 1}
    assert not (box / HERE).exists()


def real():
    """What the stand-ins can't show: windows, the keyboard, pictures and the network of a real one."""
    def run(*args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], check=True, capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory() as tmp:
        me = run("start", "test")
        try:
            run("run", me, "open -a Terminal; sleep 4")
            run("type", me, "echo 'Über 3 €, ґ' > ~/typed.txt\n")
            assert run("run", me, "sleep 1; cat ~/typed.txt") == "Über 3 €, ґ"
            run("click", me, "30", "30")  # the Apple menu
            run("shot", me, f"{tmp}/a.png")
            assert Path(tmp, "a.png").stat().st_size > 100_000
            assert run("run", me, "curl -s -m 9 -o /dev/null -w '%{http_code}' https://example.com") == "200"
            gateway = "$(route -n get default | awk '/gateway/{print $2}')"
            assert run("run", me, f"for port in 22 5000 7000; do nc -z -G 2 {gateway} $port && echo reached; done; true") == ""
        finally:
            run("stop", me)


if __name__ == "__main__":
    if sys.platform != "darwin":
        sys.exit(print("skipped: a virtual Mac needs a Mac"))
    if sys.argv[1:] == ["real"]:
        sys.exit(print(real() or "ok"))
    with tempfile.TemporaryDirectory() as tmp:
        tests = [test for name, test in globals().items() if name.startswith("test_") and (len(sys.argv) < 2 or name in sys.argv[1:])]
        with ThreadPoolExecutor(4) as pool:  # each has its own box
            list(pool.map(lambda test: test(tmp), tests))
    print("ok")
