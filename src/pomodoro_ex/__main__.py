import multiprocessing
import sys
import threading
from argparse import ArgumentParser
from pathlib import Path
from time import sleep, time

from configure import create_profile, read_profile
from notifypy import Notify
from pomodoro_profile import PomodoroProfile
from recorder import record

data_path = "data"

def initialize_directory(path):
    output_directory = Path(path)
    if not output_directory.is_dir():
        output_directory.mkdir()

def notify(message):
    """Create and send custon notification."""
    notification = Notify()
    notification.title = "POMODORO-EX"
    notification.message = message
    notification.send()

def timer(seconds, run_event):
    for remaining in range(seconds, 0, -1):
        if not run_event.is_set():
            return
        sys.stdout.write("\r")
        sys.stdout.write(f"{remaining//60:02}:{remaining%60:02}") 
        sys.stdout.flush()
        sleep(1)

    sys.stdout.write("\rComplete!\n")

def main(loop):
    profile = read_profile()
    if not profile:
        return
    while True:

        run_event = threading.Event()
        run_event.set()
        t = threading.Thread(target=timer, args=(profile.duration, run_event,))
        r = threading.Thread(target=record, args=(profile, run_event,))
        t.start()
        r.start()
        
        try:
            r.join()
            t.join()
            notify("Break time!")
        except KeyboardInterrupt:
            print("\nCancelling operation...")
            run_event.clear()
            r.join()
            t.join()

        break_start_time = time()
        caption = input("It's break time! What did you get done this period?\n\n")
        with open('data/journal.txt', mode="a", newline='\n') as file:
            file.write(caption+'\n')
        print("Good work!")

        if loop:
            time_remaining = break_start_time - time() + profile.duration_break
            print(f"You have {time_remaining} seconds until your next work period.")
            if time_remaining > 0:
                sleep(time_remaining)

            notify("Work time!")
        else:
            break

if __name__ == "__main__":
    multiprocessing.freeze_support()
    
    initialize_directory(PomodoroProfile.output_path)
    initialize_directory("data")

    parser = ArgumentParser()
    parser.add_argument("-c", "--configure", help="Configure pomodoro/recording settings", action="count", default=0)
    parser.add_argument("-l", "--loop", help="Loop pomodoro timer", action="count", default=0)
    args = parser.parse_args()
    
    if args.configure:
        create_profile()
    else:
        main(args.loop)

    print("Program ending")