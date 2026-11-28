import sys
from configparser import ConfigParser
from pathlib import Path

from cli import intput, yes_or_no
from pomodoro_profile import PomodoroProfile
from pymonctl import getAllMonitors

config_file_name = "config.ini"

def create_profile():
    """Prompt the user to configure a recording session."""
    config = ConfigParser()
    config["Configuration"] = {}
    config_dict = config["Configuration"]

    config_dict["work_time"] = str(intput("How long (in minutes) do you want to work for?", 25) * 60)
    config_dict["break_time"] = str(intput("How long (in minutes) do you want to break for?", 5) * 60)
    config_dict["timelapse_speed"] = str(intput("How fast do you want the timelapse to be compared to original footage? Enter a multiplier.", 30))
    config_dict["photo_per_sec"] = str(intput("How many photos do you want to be taken per second?", 1))

    monitors = getAllMonitors()
    monitor = None
    if len(monitors) > 1:
        print("Multiple monitors detected!")
        for i in range(len(monitors)):
            m = monitors[i]
            print(f"MONITOR {i+1}: {m.size}{" (PRIMARY)" if m.isPrimary else ""}")
        while not monitor:
            try:
                selection = int(input("Which would you like?: ").strip())
            except ValueError:
                print("Invalid input.")
                continue
            if 0 < selection <= len(monitors):
                monitor = str(selection)
                print(f"Monitor {selection} selected.")
            else:
                print(f"Monitor {selection} is not among the listed options.")
    elif len(monitors) == 1:
        print("Only one monitor detected.")
        monitor = "1"
    else:
        print("No monitors detected???")
        sys.exit(-1)

    config_dict["monitor"] = monitor

    with open(config_file_name, 'w') as config_file:
        config.write(config_file)

    print("Configuration saved.")

def read_profile() -> PomodoroProfile | None:
    """Read pomodoro configuration from config.ini."""
    if not Path(config_file_name).is_file():
        if yes_or_no("No config file detected! Would you like to configure one?"):
            create_profile()
        else:
            return None

    config = ConfigParser()
    config.read(config_file_name)
    try:
        config_dict = config["Configuration"]
        work_time = int(config_dict["work_time"])
        break_time = int(config_dict["break_time"])
        timelapse_speed = int(config_dict["timelapse_speed"])
        interval = int(config_dict["photo_per_sec"]) / 1.0
        monitor = getAllMonitors()[int(config_dict["monitor"]) - 1]
    except KeyError:
        print("CONFIGURATION ERROR: The config file is malformed or missing entries.")
        return None
    except ValueError:
        print("CONFIGURATION ERROR: The config file has one or more invalid entries.")
        return None
    print("Configuration loaded successfully.")
    return PomodoroProfile(work_time, break_time, timelapse_speed, interval, monitor)
