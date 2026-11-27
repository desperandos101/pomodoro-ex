import numpy
import cv2
from pathlib import Path
import multiprocessing as mp
import signal
import sched
import time
import pyscreenshot as ImageGrab

output_path = "output"

def schedule(r, interval, bbox, shared_list, lock):
    def grab(i):
        image = ImageGrab.grab(bbox=bbox)
        with lock:
            shared_list.append(image)
    
    s = sched.scheduler(time.time, time.sleep)

    def abort(sig, frame):
        while not s.empty():
            s.cancel()
    
    signal.signal(signal.SIGINT, abort)
    for i in r:
        s.enter(i*interval, 1, grab, argument=(i,))
    s.run()
    print("FUCK")

def watch_and_write(shared_list, lock, name, fps, size, photo_count):
    video = cv2.VideoWriter(filename=output_path+'/'+name+'.avi',
                            fourcc=cv2.VideoWriter.fourcc(*'XVID'),
                            fps=fps,
                            frameSize=size)
    
    images_left = photo_count
    def abort(sig, frame):
        nonlocal images_left
        images_left = len(shared_list)
    signal.signal(signal.SIGINT, abort)
    
    while images_left > 0:
        if shared_list:
            with lock:
                image = shared_list.pop(0)
                video.write(numpy.flip(numpy.array(image), 2))
                images_left -= 1
    cv2.destroyAllWindows()
    video.release()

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
    with mp.Pool(thread_count) as pool:
        manager = mp.Manager()
        lock = manager.Lock()
        images = manager.list()
        p = mp.Process(target=watch_and_write, args=(images, lock, output_name, int(multiplier/interval), (monitor.box.width, monitor.box.height), photo_count))
        p.start()
        try:
            pool.starmap(schedule, [(range(i, photo_count, thread_count), interval, bounding_box, images, lock) for i in range(thread_count)])
        except KeyboardInterrupt:
            print("Recording interrupted!")
        finally:
            p.join()
        

    print("Finished.")
    total_time = time.time() - start_time

    # Performance report
    print(f"Took {photo_count} photos over {total_time} seconds.\n"
        f"PHOTO PER SEC: {total_time/duration}\n")

    print("All done!")
