import time

import cv2
import lib.config as cfg

def openStream(url: str) -> cv2.VideoCapture:
    return cv2.VideoCapture(url)

# Create a list of captures
caps: list[cv2.VideoCapture] = [openStream(e) for e in cfg.stream_urls]

def restartStream(cap: cv2.VideoCapture, url: str) -> cv2.VideoCapture:
    cap.release()
    time.sleep(1)
    return openStream(url)


# event is passed by the Tkinter <F5> binding in main.py and ignored;
# the periodic restart in the main loop calls this with no argument.
def restartAllStreams(event=None):
    print("Restarting streams...")
    global last_restart_time
    for i, cap in enumerate(caps):
        caps[i] = restartStream(cap, cfg.stream_urls[i])
    last_restart_time = time.time()


def releaseAllStreams() -> None:
    global exitFlag
    exitFlag = True
    for cap in caps:
        cap.release()