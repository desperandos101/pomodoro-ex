import numpy
import cv2
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sched, time
import pyscreenshot as ImageGrab
from pymonctl import getAllMonitors

# Params
interval = 1
duration = 10
thread_count = 2
pic_name = "your world"
output_path = "output"

# Monitor selection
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

# Set up screenshots
images = []
bounding_box = (monitor.box.left, monitor.box.top, monitor.box.left + monitor.box.width, monitor.box.top + monitor.box.height)

def grab(i):
    print("IMAGE " + str(i))
    t = time.time()
    images.append(ImageGrab.grab(bbox=bounding_box))
    tg = time.time() - t
    print("GRAB: " + str(tg))

# Schedule and run
def schedule(offset):
    s = sched.scheduler(time.time, time.sleep)
    for i in range(offset, duration, thread_count):
        s.enter(i*interval, 1, grab, argument=(i,))
    s.run()

output_directory = Path(output_path)
if not output_directory.is_dir():
    output_directory.mkdir()

print("Scheduling and running...")
with ThreadPoolExecutor(max_workers=thread_count) as exec:
    exec.submit(schedule, 0)
    exec.submit(schedule, 1)

print("Finished.")

# Create timelapse
print("Creating timelapse...")
video = cv2.VideoWriter(filename=output_path+'/video.avi',
                        fourcc=cv2.VideoWriter.fourcc(*'XVID'),
                        fps=10,
                        frameSize=(monitor.box.width, monitor.box.height))
for i in range(duration):
    video.write(numpy.flip(numpy.asarray(images[i]), 2))

cv2.destroyAllWindows()
video.release()

print("All done!")