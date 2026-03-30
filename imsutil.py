import os
import time
import sys
import subprocess

from tkinter import *
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from config import IMG_DIR, FNT_FORM

def calculate_totals(cart_list: list, total_discount: int):
    bill_amnt = 0
    for _, _, price, qty, disc, _ in cart_list:
        # Calculate discount per-product-basis
        bill_amnt += (float(price) * int(qty)) * (1 - int(disc) / 100)

    discount = bill_amnt * (total_discount / 100)
    net_pay = bill_amnt - discount

    return round(bill_amnt, 2), round(discount, 2), round(net_pay, 2)

def is_valid_search_column(column, allowed_columns):
    match = False

    for c in allowed_columns:
        if c.lower() == column.lower():
            match = True
            break

    return match

def open_file(path: str):
    match sys.platform:
        case "win32":
            os.startfile(path, "print")
        case "darwin":
            subprocess.run(["open", path])
        case _:
            subprocess.run(["xdg-open", path])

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

def add_label(parent, label: str, pos: tuple, size: tuple = (0, 0), bg: str = "white", fg: str = "black"):
    if label == "":
        return None

    l = Label(parent, text=label, font=FNT_FORM, bg=bg, fg=fg)

    if size == (0, 0):
        l.place(x=pos[0], y=pos[1])
    else:
        l.place(x=pos[0], y=pos[1], width=size[0], height=size[1])

    return l

def add_entry(parent, label: str, entryvar, pos: tuple, xo: int = 100, w: int = 180):
    add_label(parent, label, pos)

    e = Entry(parent, textvariable=entryvar, font=FNT_FORM, bg="lightyellow")
    e.place(x=pos[0] + xo, y=pos[1], width=w)

    return e

def add_combobox(parent, label: str, entryvar, values: tuple, pos: tuple, xo: int = 100):
    add_label(parent, label, pos)

    c = ttk.Combobox(parent, textvariable=entryvar, values=values, 
                     state='readonly', justify=CENTER, font=FNT_FORM)
    c.place(x=pos[0] + xo, y=pos[1], width=180)
    c.current(0)

    return c

def add_button(parent, buttontext, callback, color, pos, size=(110, 40)):
    b = Button(parent, text=buttontext, command=callback, font=FNT_FORM, 
               bg=color, fg="black", cursor="hand2")
    b.place(x=pos[0], y=pos[1], width=size[0], height=size[1])

    return b

def construct_dashboard_header(parentclass):
    def update_clock():
        nonlocal parentclass
        time_ = time.strftime("%I:%M:%S")
        date_ = time.strftime("%d-%m-%Y")
        parentclass.lbl_clock.config(text=f"Welcome to Inventory Management System\t\t Date: {date_}\t\t Time: {time_}")
        parentclass.lbl_clock.after(200, update_clock)

    parentclass.title_icon = load_image(parentclass.root, "logo.png", None)

    title = Label(parentclass.root, text="Inventory Management System",
                  image=parentclass.title_icon, compound=LEFT,
                  font=("times new roman", 40, "bold"), bg="#010c48",
                  fg="white", anchor="w", padx=20)
    title.place(x=0, y=0, relwidth=1, height=70)

    # Logout button
    btn_logout = Button(parentclass.root, text="Logout",
                        font=("times new roman", 15, "bold"), bg="yellow",
                        cursor="hand2")
    btn_logout.place(x=1150, y=10, height=50, width=150)

    # Clock
    parentclass.lbl_clock = Label(parentclass.root, font=("times new roman", 15),
                                  bg="#4d636d", fg="white")
    parentclass.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

    update_clock()

