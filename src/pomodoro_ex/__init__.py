from pymonctl import getAllMonitors
from recorder import record

if __name__ == "__main__":
    print("Hi! Welcome to the timelapser.")

    monitors = getAllMonitors()
    monitor = None
    if len(monitors) > 1:
        print(f"Multiple monitors detected!")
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
        print(f"Only one monitor detected.")
        monitor = monitors[0]
    else:
        print(f"No monitors detected???")
        exit(-1)

    record()