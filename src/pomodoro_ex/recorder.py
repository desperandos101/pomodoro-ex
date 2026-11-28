import multiprocessing as mp
import os
import sched
import signal
import sys
import threading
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
            s.cancel(s.queue[0])
    
    signal.signal(signal.SIGINT, abort)
    for i in r:
        s.enter(i*interval, 1, grab, argument=(i,))
    s.run()

def watch_and_write(shared_list, lock, name: str, fps, size, photo_count):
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

def record(profile: PomodoroProfile, run_event) -> int:

    output_directory = Path(PomodoroProfile.output_path)
    output_name = str(time.time())
    if not output_directory.is_dir():
        output_directory.mkdir()

    with mp.Pool(profile.thread_count) as pool:
        manager = mp.Manager()
        lock = manager.Lock()
        images = manager.list()
        writer = mp.Process(
            target=watch_and_write,
            args=(
                images,
                lock,
                output_name,
                profile.fps,
                (profile.monitor.box.width, profile.monitor.box.height),
                profile.photo_count
            )
        )
        writer.start()

        interrupted = False
        pool.starmap(schedule, [
            (
                range(i, profile.photo_count, profile.thread_count),
                profile.interval,
                profile.bounding_box,
                images,
                lock)
            for i in range(profile.thread_count)])
        writer.join()

    return -1 if interrupted else 0
