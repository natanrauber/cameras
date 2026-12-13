import time

import cv2
import lib.config as cfg

def openStream(url: str) -> cv2.VideoCapture:
    return cv2.VideoCapture(url)

# Create a list of captures
caps: list[cv2.VideoCapture] = [openStream(e) for e in cfg.stream_urls]

# Shared state read by main.py's loop. It must live in this module:
# restartAllStreams()/releaseAllStreams() update these globals, and
# main.py reads them as streams.last_restart_time / streams.exitFlag.
# Keeping separate copies in main.py meant the restart timer never
# reset and the loop never saw the quit flag.
last_restart_time: float = time.time()
exitFlag: bool = False

def restartStream(cap: cv2.VideoCapture, url: str) -> cv2.VideoCapture:
    cap.release()
    time.sleep(1)
    return openStream(url)


def restartAllStreams():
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