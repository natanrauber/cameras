import time
import tkinter as tk
from tkinter import Canvas

import cv2
import numpy as np
from PIL import Image, ImageTk

import lib.config as cfg
from lib.ui.window import configWindow
from lib.utils.resources import resource_path
from lib.streams import caps, releaseAllStreams, restartAllStreams, restartStream

exitFlag: bool = False
last_restart_time: float = time.time()


# Release all captures
def on_quit() -> None:
    releaseAllStreams()
    cv2.destroyAllWindows()
    root.destroy()


# Initialize Tkinter
root: tk.Tk = tk.Tk()
root.title("Cameras")
root.iconbitmap(resource_path("assets/icon.ico"))
root.configure(bg="black")
# root.attributes("-fullscreen", True)
root.attributes("-topmost", True)
root.protocol("WM_DELETE_WINDOW", on_quit)
root.bind("<F5>", restartAllStreams)
configWindow(root)


# Create a Canvas widget to display frames
canvas: Canvas = Canvas(
    root,
    width=cfg.display_width,
    height=cfg.display_height,
    bd=0,
    highlightthickness=0,
)
canvas.pack()

# Pace the main loop to about 30 frames per second. Without this the
# loop spins as fast as cap.read() returns, burning a full CPU core
# (and re-reading buffered frames) even when nothing new is displayed.
FRAME_INTERVAL = 1 / 30


while not exitFlag:
    frame_start = time.monotonic()
    current_time = time.time()
    elapsed_time = current_time - last_restart_time

    # Check if it's time to restart the streams
    if elapsed_time >= cfg.restart_interval:
        restartAllStreams()

    frames = []
    rets = []

    for cap in caps:
        ret, frame = cap.read()
        rets.append(ret)
        frames.append(frame)

    for i, ret in enumerate(rets):
        if not ret:
            print(f"Error reading from stream {i + 1}. Restarting stream...")
            caps[i] = restartStream(caps[i], cfg.stream_urls[i])

    # Check if all streams are working
    if all(rets):
        # Concatenate frames vertically
        combined_frame = np.vstack(frames)

        # Resize the frame to fit within the specified width and height
        resized_frame = cv2.resize(
            combined_frame,
            (cfg.display_width, cfg.display_height),
        )

        # Convert the frame to RGB format for displaying in Tkinter
        img_rgb = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
        img_tk = ImageTk.PhotoImage(image=img_pil)

        # Update the Canvas with the new image
        canvas.create_image(0, 0, anchor=tk.NW, image=img_tk)
        root.update()

    # Sleep off whatever is left of this frame's budget (nothing if
    # reading/converting the frames already took longer than that).
    remaining = FRAME_INTERVAL - (time.monotonic() - frame_start)
    if remaining > 0:
        time.sleep(remaining)
