import os
import time
import psutil
import subprocess
from pathlib import Path


FULL_CHARGE = 98.96
LOW_CHARGE = 15.00
AUDIO_FILE = Path(__file__).with_name("The_Lame_Song.mp3")
STATE_DIR = Path.home() / ".local" / "state" / "battery-alarm"
NOTIFIED_FILE = STATE_DIR / "full-charge-alarm"

def play_notification() -> bool:
    environment = os.environ.copy()
    environment.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    time.sleep(1)

    result = subprocess.run(
        [
            "/usr/bin/mpv",
            "--no-video",
            "--really-quiet",
            "--volume=80",
            str(AUDIO_FILE)
        ],
        env=environment,
        check=False,
    )

    return result.returncode == 0

def main() -> None:
    battery = psutil.sensors_battery()

    if battery is None:
        print("Battery information is unavailable.")
        return

    if battery.power_plugged:
        print(f"Charging: {battery.percent}")
    else:
        print(f"Not Charging: {battery.percent}")

    is_full_and_charging = (battery.power_plugged and battery.percent >= FULL_CHARGE)
    is_low_battery = battery.percent <= LOW_CHARGE

    if is_full_and_charging:
        if not NOTIFIED_FILE.exists() and play_notification():
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            NOTIFIED_FILE.touch()
            print("Success")
    elif is_low_battery:
        if not NOTIFIED_FILE.exists() and play_notification():
            STATE_DIR.mkdir(parents=True, exist_ok=True)
            NOTIFIED_FILE.touch()
            print("Success")
    elif NOTIFIED_FILE.exists():
        NOTIFIED_FILE.unlink()

if __name__ == "__main__":
    main()


