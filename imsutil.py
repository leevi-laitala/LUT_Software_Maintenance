import os
import re

from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from config import IMG_DIR, FNT_FORM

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

def add_label(parent, label: str, pos: tuple, bg: str = "white"):
    if label == "":
        return

    l = Label(parent, text=label, font=FNT_FORM, bg=bg)
    l.place(x=pos[0], y=pos[1])

    return l

def add_entry(parent, label: str, entryvar, pos: tuple, xo: int = 100):
    add_label(parent, label, pos)

    e = Entry(parent, textvariable=entryvar, font=FNT_FORM, bg="lightyellow")
    e.place(x=pos[0] + xo, y=pos[1], width=180)

    return e

def add_combobox(parent, label: str, entryvar, values: tuple, pos: tuple, xo: int = 100):
    add_label(parent, label, pos)

    c = ttk.Combobox(parent, textvariable=entryvar, values=values, 
                     state='readonly', justify=CENTER, font=FNT_FORM)
    c.place(x=pos[0] + xo, y=pos[1], width=180)
    c.current(0)

    return c

def add_button(parent, buttontext, callback, color, pos):
    b = Button(parent, text=buttontext, command=callback, font=FNT_FORM, 
               bg=color, fg="white", cursor="hand2")
    b.place(x=pos[0], y=pos[1], width=110, height=28)

    return b

