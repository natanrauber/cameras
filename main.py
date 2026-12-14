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

# A single canvas image item, updated in place each frame. Creating a
# new item per frame (the old code) left every previous item on the
# canvas forever, so the item count grew without bound.
canvas_image_id = canvas.create_image(0, 0, anchor=tk.NW)
# Keep a reference to the PhotoImage currently on the canvas: Tkinter
# does not retain it, so letting it be garbage-collected blanks the
# displayed frame.
displayed_image = None


while not exitFlag:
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

        # Update the Canvas with the new image, reusing the same item
        canvas.itemconfig(canvas_image_id, image=img_tk)
        displayed_image = img_tk
        root.update()
