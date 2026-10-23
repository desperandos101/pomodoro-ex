from datetime import datetime
from PIL import ImageGrab

time = datetime.now()
ImageGrab.grab(all_screens=False).save("your world.png")
print(datetime.now() - time)