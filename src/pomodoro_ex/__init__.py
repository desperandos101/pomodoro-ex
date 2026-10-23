import sched, time
from PIL import ImageGrab

s = sched.scheduler(time.time, time.sleep)

def grab(i):
    ImageGrab.grab(all_screens=False).save(f"your world {i}.png")
    print(time.time())

for i in range(10):
    s.enter(i, 1, grab, argument=(i,))
s.run()