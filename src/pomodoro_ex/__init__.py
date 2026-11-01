import numpy
import cv2
from pathlib import Path
from multiprocessing import Pool
import sched, time
import pyscreenshot as ImageGrab
from pymonctl import getAllMonitors

# Params
interval = 0.25
duration = 10
thread_count = 8
pic_name = "your world"
output_path = "output"

photo_count = int(duration/interval)

# Schedule
def schedule(offset, bbox):
    images = []

    def grab(i):
        images.append(ImageGrab.grab(bbox=bbox))
    
    s = sched.scheduler(time.time, time.sleep)
    for i in range(offset, photo_count, thread_count):
        s.enter(i*interval, 1, grab, argument=(i,))
    s.run()
    return images

if __name__ == '__main__':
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
    bounding_box = (monitor.box.left, monitor.box.top, monitor.box.left + monitor.box.width, monitor.box.top + monitor.box.height)

    output_directory = Path(output_path)
    if not output_directory.is_dir():
        output_directory.mkdir()

    start_time = time.time()
    print("Scheduling and running...")
    if __name__ == "__main__":
        with Pool(thread_count) as pool:
            image_collection = pool.starmap(schedule, [(i, bounding_box) for i in range(thread_count)])

    images = [image_collection[i%thread_count][i//thread_count] for i in range(photo_count)]
        

    print("Finished.")
    total_time = time.time() - start_time

    # Performance report
    print(f"Took {photo_count} photos over {total_time} seconds.\n"
        f"The process took {total_time - duration} seconds longer than expected.\n"
        f"PHOTO PER SEC: {total_time/duration}\n")

    # Create timelapse
    print("Creating timelapse...")
    video = cv2.VideoWriter(filename=output_path+'/video.avi',
                            fourcc=cv2.VideoWriter.fourcc(*'XVID'),
                            fps=int(10/interval),
                            frameSize=(monitor.box.width, monitor.box.height))
    for i in range(photo_count):
        video.write(numpy.flip(numpy.asarray(images[i]), 2))

    cv2.destroyAllWindows()
    video.release()

    print("All done!")