import numpy
import cv2
from pathlib import Path
from multiprocessing import Pool
import sched
import time
import pyscreenshot as ImageGrab

output_path = "output"

def schedule(r, interval, bbox):
    images = []
    def grab(i):
        images.append(ImageGrab.grab(bbox=bbox))
    
    s = sched.scheduler(time.time, time.sleep)
    for i in r:
        s.enter(i*interval, 1, grab, argument=(i,))
    s.run()
    print("FUCK")
    return images

def record(monitor, duration, multiplier, interval, output_name):
    photo_count = int(duration/interval)
    thread_count = int(2/interval)

    # Set up screenshots
    bounding_box = (monitor.box.left, monitor.box.top, monitor.box.left + monitor.box.width, monitor.box.top + monitor.box.height)

    output_directory = Path(output_path)
    if not output_directory.is_dir():
        output_directory.mkdir()

    start_time = time.time()
    print("Scheduling and running...")
    with Pool(thread_count) as pool:
        image_collection = pool.starmap(schedule, [(range(i, photo_count, thread_count), interval, bounding_box) for i in range(thread_count)])

    images = [image_collection[i%thread_count][i//thread_count] for i in range(photo_count)]
        

    print("Finished.")
    total_time = time.time() - start_time

    # Performance report
    print(f"Took {photo_count} photos over {total_time} seconds.\n"
        f"The process took {total_time - duration} seconds longer than expected.\n"
        f"PHOTO PER SEC: {total_time/duration}\n")

    # Create timelapse
    print("Creating timelapse...")
    video = cv2.VideoWriter(filename=output_path+'/'+output_name+'.avi',
                            fourcc=cv2.VideoWriter.fourcc(*'XVID'),
                            fps=int(multiplier/interval),
                            frameSize=(monitor.box.width, monitor.box.height))
    for i in range(photo_count):
        video.write(numpy.flip(numpy.asarray(images[i]), 2))

    cv2.destroyAllWindows()
    video.release()

    print("All done!")
