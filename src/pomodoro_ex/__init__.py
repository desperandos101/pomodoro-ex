import cv2
from pathlib import Path
import sched, time
import pyscreenshot as ImageGrab
from pymonctl import getAllMonitors

# Params
interval = 1
duration = 10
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
            selection = int(input("Which would you like?: "))
        except ValueError:
            print("Invalid input.")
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
bounding_box = (monitor.box.left, monitor.box.top, monitor.box.left + monitor.box.width, monitor.box.top + monitor.box.height)

def grab(i):
    print("IMAGE " + str(i))
    t = time.time()
    img = ImageGrab.grab(bbox=bounding_box)
    tg = time.time() - t
    print("GRAB: " + str(tg))
    img.save(f"{output_path}/{pic_name} {i}.png")
    ts = time.time() - t - tg
    print("SAVE: " + str(ts))

# Schedule and run
print("Scheduling...")
s = sched.scheduler(time.time, time.sleep)
for i in range(duration):
    s.enter(i*interval, 1, grab, argument=(i,))

output_directory = Path(output_path)
if not output_directory.is_dir():
    output_directory.mkdir()

print("Running...")
s.run()
print("Finished.")

# Create timelapse
print("Creating timelapse...")
video = cv2.VideoWriter(filename=output_path+'/video.mp4v',
                        fourcc=cv2.VideoWriter.fourcc(*'mp4v'),
                        fps=10,
                        frameSize=(monitor.box.width, monitor.box.height))
for i in range(duration):
    file_path = output_path + "/" + pic_name + " " + str(i) + ".png"
    video.write(cv2.imread(file_path))
    Path(file_path).unlink()

cv2.destroyAllWindows()
video.release()

print("All done!")