import cv2
import numpy
import sched
import time
import pyscreenshot as ImageGrab
from pathlib import Path
from multiprocessing import Pool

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