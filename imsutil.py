import os
import re

from tkinter import messagebox
from PIL import Image, ImageTk

from config import IMG_DIR

def load_image(root, fname: str, resize: tuple):
    img = None
    try:
        img = Image.open(os.path.join(IMG_DIR, fname))
    except Exception as e:
        messagebox.showerror("Filesystem error", e, parent=root)
        return None

    if resize:
        img = img.resize(resize)

    return ImageTk.PhotoImage(img)

def sanitize_input(s: str) -> str:
    m = re.compile("[a-zA-Z0-9]")
    out = ""
    for c in s:
        cur = re.match(c).group()
        out += cur if cur else ""

    return out

