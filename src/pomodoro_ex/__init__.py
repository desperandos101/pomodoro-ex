import sys
from pathlib import Path
from time import sleep, time

from notifypy import Notify
from pomodoro_profile import PomodoroProfile
from pymonctl import getAllMonitors
from recorder import record

data_path = "data"

def initialize_directory(path):
    output_directory = Path(path)
    if not output_directory.is_dir():
        output_directory.mkdir()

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
            result = input(prompt+f" (default: {default}): ").strip()
            if not result:
                return default
            return int(result)
        except ValueError:
            print("Invalid input.")
            continue

def create_profile() -> PomodoroProfile:
    """Prompt the user to configure a recording session."""
    duration_work = intput("How long (in minutes) do you want to work for?", 25) * 60
    duration_break = intput("How long (in minutes) do you want to break for?", 5) * 60
    multiplier = intput("How fast do you want the timelapse to be compared to original footage? Enter a multiplier.", 30)
    interval = 1.0 / float(intput("How many photos do you want to be taken per second?", 1))
    output_name = input("What to call the output video?\n") or str(time())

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

    return PomodoroProfile(duration_work, duration_break, multiplier, interval, output_name, monitor)

def notify(message):
    """Create and send custon notification."""
    notification = Notify()
    notification.title = "POMODORO-EX"
    notification.message = message
    notification.send()

def main():
    profile = create_profile()
    while True:

        result = record(profile)

        if result == 0:
            notify("Break time!")

        break_start_time = time()
        caption = input("It's break time! What did you get done this period?\n\n")
        with open('data/journal.txt', mode="a", newline='\n') as file:
            file.write(caption+'\n')
        print("Good work!")
        if yes_or_no("Would you like to record another?"):
            if yes_or_no("Would you like to reconfigure your recording profile?"):
                profile = create_profile()
        else:
            print("Ok!")
            break

        time_remaining = break_start_time - time() + profile.duration_break
        print(f"You have {time_remaining} seconds until your next work period.")
        if time_remaining > 0:
            sleep(time_remaining)

        notify("Work time!")
        

if __name__ == "__main__":
    # Params
    print("Hi! Welcome to POMODORO-EX. Let's get some work done today!")

    initialize_directory(PomodoroProfile.output_path)
    initialize_directory("data")

    main()
    print("Main program loop terminated.")