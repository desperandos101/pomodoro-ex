import multiprocessing as mp
import sched
import signal
import time
from pathlib import Path

import cv2
import numpy
import pyscreenshot as ImageGrab
from pomodoro_profile import PomodoroProfile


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
    video = cv2.VideoWriter(filename=PomodoroProfile.output_path+'/'+name+'.avi',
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

def record(profile: PomodoroProfile) -> int:
    
    signal.signal(signal.SIGALRM, lambda x, y: print("BLEHH!!"))

    output_directory = Path(PomodoroProfile.output_path)
    if not output_directory.is_dir():
        output_directory.mkdir()

    start_time = time.time()
    print("Scheduling and running...")
    with mp.Pool(profile.thread_count) as pool:
        manager = mp.Manager()
        lock = manager.Lock()
        images = manager.list()
        p = mp.Process(target=watch_and_write, args=(images, lock, profile.output_name, profile.fps, (profile.monitor.box.width, profile.monitor.box.height), profile.photo_count))
        p.start()

        interrupted = False
        try:
            pool.starmap(schedule, [
                (
                    range(i, profile.photo_count, profile.thread_count),
                    profile.interval,
                    profile.bounding_box,
                    images,
                    lock)
                for i in range(profile.thread_count)])
        except KeyboardInterrupt:
            print("Recording interrupted!")
            interrupted = True
        finally:
            p.join()
        

    print("Finished.")
    total_time = time.time() - start_time

    # Performance report
    print(f"Took {profile.photo_count} photos over {total_time} seconds.\n"
        f"PHOTO PER SEC: {total_time/profile.duration}\n")

    print("All done!")

    return -1 if interrupted else 0
