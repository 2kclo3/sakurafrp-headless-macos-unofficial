"""Exercise the production migration flow against temporary bundles and a fake launchd."""
import os
import pathlib
import subprocess
import tempfile

repo = pathlib.Path(__file__).resolve().parents[1]
source = (repo / "upgrade-3.1.9").read_text()
with tempfile.TemporaryDirectory() as tmp:
    work = pathlib.Path(tmp)
    root = work / "install"
    live = root / "natfrp-service.app"
    launcher = work / "DMG with spaces/SakuraLauncher.app"
    for app, version in [(live, "3.1.8"), (launcher / "Contents/MacOS/natfrp-service.app", "3.1.9")]:
        binary = app / "Contents/MacOS/natfrp-service"
        binary.parent.mkdir(parents=True)
        binary.touch(mode=0o755)
        (app / "Contents/Info.plist").write_text(version)
        frpc = binary.with_name("frpc")
        frpc.write_text("#!/bin/sh\necho 0.51.0-sakura-15.1\n")
        frpc.chmod(0o755)
    (work / "service.plist").touch()
    (work / "running").touch()
    config = work / "config.json"
    config.write_text('{"example":1}')
    # Substitute OS boundaries only. The copy/swap, backup, rollback and lock use real files.
    mocks = r'''
field() {
  case "$2" in
    CFBundleShortVersionString) cat "$1";;
    CFBundleIdentifier) echo com.natfrp.launcher;;
    CFBundleExecutable) echo natfrp-service;;
    ProgramArguments:0) echo "$live/Contents/MacOS/natfrp-service";;
    WorkingDirectory) echo "$TEST_DIR";;
    UserName) echo tester;;
  esac
}
id() { echo 501; }
uname() { echo arm64; }
codesign() { return 0; }
xattr() { return 0; }
chown() { return 0; }
ditto() { cp -R "$1" "$2"; }
sleep() { return 0; }
sudo() { shift 2; "$@"; }
launchctl() {
  case "$1" in
    print) [[ -f "$TEST_DIR/running" ]] && echo 'pid = 123';;
    bootout) unlink "$TEST_DIR/running";;
    bootstrap)
      if [[ -f "$TEST_DIR/fail-once" ]]; then unlink "$TEST_DIR/fail-once"; return 1; fi
      touch "$TEST_DIR/running";;
  esac
}
'''
    script = source.replace("root='/Library/Application Support/SakuraFrpHeadless'", 'root="$TEST_DIR/install"')
    script = script.replace('plist="/Library/LaunchDaemons/$label.plist"', 'plist="$TEST_DIR/service.plist"')
    script = script.replace("mode=${1:-check}", mocks + "\nmode=${1:-check}").replace("$EUID == 0", "1 == 1")
    helper = work / "upgrade-3.1.9"
    helper.write_text(script)
    entry = work / "sakurafrp-headless"
    entry.write_text((repo / entry.name).read_text().replace("require_macos\ncommand=", "command="))
    env = dict(os.environ, TEST_DIR=tmp, SSH_CONNECTION="", SSH_TTY="")
    def run(*args, ok=True):
        result = subprocess.run(["/bin/bash", entry, *args], env=env, capture_output=True, text=True)
        assert (result.returncode == 0) == ok, (args, result.stdout, result.stderr)
    run("upgrade-check", launcher)
    run("upgrade", launcher)
    config.write_text('{"example":2}')
    run("rollback")
    assert config.read_text() == '{"example":1}'
    assert (live / "Contents/Info.plist").read_text() == "3.1.8"
    (work / "fail-once").touch()
    run("upgrade", launcher, ok=False)
    assert (work / "running").exists()
    assert (live / "Contents/Info.plist").read_text() == "3.1.8"
    run("upgrade", launcher)
    assert (live / "Contents/Info.plist").read_text() == "3.1.9"
    print("Upgrade, rollback, failed start and retry passed")
