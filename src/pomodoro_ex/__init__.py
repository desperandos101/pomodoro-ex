import sys

from notifypy import Notify
from pymonctl import getAllMonitors
from recorder import record
from timelapse_profile import TimelapseProfile


def yes_or_no(prompt):
    """Create a yes or no prompt for the user."""
    while True:
        result = input(prompt+": ").strip().upper()
        if result == 'Y':
            return True
        elif result == 'N':
            return False
        else:
            print("Invalid input.")
            continue

def intput(prompt, default):
    """Create an integer prompt for the user."""
    while True:
        try:
            result = input(prompt+": ").strip()
            if not result:
                return default
            return int(result)
        except ValueError:
            print("Invalid input.")
            continue

def create_profile() -> TimelapseProfile:
    """Prompt the user to configure a recording session."""
    duration = intput("How long (in seconds) do you want the timelapser to record for? (default: 60)", 60)
    multiplier = intput("How fast do you want the timelapser to be compared to original footage? Enter a multiplier. (default: 10)", 10)
    interval = 1.0 / float(intput("How many photos do you want to be taken per second? (default: 1)", 1))
    output_name = input("What to call the output video? (default: 'video')\n") or "video"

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
                monitor = monitors[selection - 1]
                print(f"Monitor {selection} selected.")
            else:
                print(f"Monitor {selection} is not among the listed options.")
    elif len(monitors) == 1:
        print("Only one monitor detected.")
        monitor = monitors[0]
    else:
        print("No monitors detected???")
        sys.exit(-1)

    return TimelapseProfile(duration, multiplier, interval, output_name, monitor)

def main():
    profile = None
    while True:

        if not profile:
            profile = create_profile()

        record(profile)
        
        notification = Notify()
        notification.title = "POMODORO-EX"
        notification.message = "Break time!"
        notification.send()

        print("Recording finished!")
        if yes_or_no("Would you like to record another?"):
            if yes_or_no("Would you like to reconfigure your recording profile?"):
                profile = None
        else:
            print("Ok!")
            break

if __name__ == "__main__":
    # Params
    print("Hi! Welcome to POMODORO-EX.")
    main()
    print("Main program loop terminated.")