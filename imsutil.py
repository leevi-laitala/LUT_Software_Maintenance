import os
import re

from tkinter import *
from tkinter import ttk, messagebox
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

# Tuple (heading, desc, width)
def construct_scrollable_table(parent, info: list[tuple]) -> ttk.Treeview:
    scrolly = Scrollbar(parent, orient=VERTICAL)
    scrollx = Scrollbar(parent, orient=HORIZONTAL)

    column_names = tuple(zip(*info))[0]
    table = ttk.Treeview(parent, columns=column_names, 
                         yscrollcommand=scrolly.set, 
                         xscrollcommand=scrollx.set)

    scrollx.pack(side=BOTTOM, fill=X)
    scrolly.pack(side=RIGHT, fill=Y)
    scrollx.config(command=table.xview)
    scrolly.config(command=table.yview)

    for heading, desc, width in info:
        table.heading(heading, text=desc)
        table.column(heading, width=width)

    table["show"] = "headings"

    return table

