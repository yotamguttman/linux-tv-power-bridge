import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent


class PowerTest(unittest.TestCase):
    def run_bridge(self, name, bus):
        with tempfile.TemporaryDirectory() as path:
            temp = Path(path)
            stubs = {
                "busctl": bus,
                "cec-ctl": 'echo "cec $*" >> "$LOG"',
                "systemctl": 'echo "systemctl $*" >> "$LOG"',
                "sleep": 'echo "sleep $*" >> "$LOG"',
            }
            for command, script in stubs.items():
                target = temp / command
                target.write_text("#!/bin/bash\n" + script + "\n")
                target.chmod(0o755)
            log = temp / "log"
            env = dict(os.environ, PATH=path + ":" + os.environ["PATH"],
                       BRIDGE_PID=str(temp / "pid"), LOG=str(log), COUNT=str(temp / "count"),
                       CEC_DEVICE="/dev/cec2", CEC_STANDBY_TARGET="0",
                       WAKE_RESTART_SERVICE="sonos-volume.service")
            result = subprocess.run(["bash", "-c", 'echo "$$" > "$BRIDGE_PID"; exec bash "$1"', "bridge", ROOT / name], env=env, timeout=5)
            self.assertEqual(result.returncode, -15 if name == "linux-tv-power" else 0)
            return log.read_text().splitlines()

    def test_display_transitions(self):
        calls = self.run_bridge("linux-tv-power", '''
n=0
if [[ -f "$COUNT" ]]; then read -r n < "$COUNT"; fi
echo "$((n + 1))" > "$COUNT"
case "$n" in
    0|3) echo 'i 0' ;;
    1) echo 'i 3' ;;
    2) echo 'i 1' ;;
    *) kill -TERM "$(cat "$BRIDGE_PID")" ;;
esac
''')
        self.assertEqual([line for line in calls if line != "sleep 1"], [
            "cec -d /dev/cec2 --playback",
            "cec -d /dev/cec2 --to 0 --standby",
            "cec -d /dev/cec2 --to 0 --image-view-on",
            "sleep 5",
            "systemctl --user restart -- sonos-volume.service",
        ])

    def test_manual_wake(self):
        calls = self.run_bridge("linux-tv-standby", '''
case "$2" in
    set-property) echo "display ${@: -1}" >> "$LOG" ;;
    call)
        if [[ -f "$COUNT" ]]; then echo "t 50"
        else touch "$COUNT"; echo "t 2000"; fi ;;
esac
''')
        self.assertEqual(calls, ["display 3", "sleep 2", "sleep 0.25", "display 0"])
