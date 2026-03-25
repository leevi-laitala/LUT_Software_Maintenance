from tkinter import *
from PIL import Image, ImageTk
from tkinter import messagebox
import time
import sqlite3
import os

from employee import employeeClass
from supplier import supplierClass
from category import categoryClass
from product import productClass
from sales import salesClass

from config import IMG_DIR, BILL_DIR
from dbmanager import *

os.makedirs(BILL_DIR, exist_ok=True)

class IMS:
    def _init_window(self, root) -> None:
        self.root = root
        self.root.geometry("1350x700+110+80")
        self.root.resizable(False, False)
        self.root.config(bg="white")

        self._win_construct_title()
        self._win_construct_leftmenu()
        self._win_construct_middlelabels()

    def _load_image(self, fname):
        img = None
        try:
            img = PhotoImage(file=os.path.join(IMG_DIR, fname))
        except Exception as e:
            messagebox.showerror("Filesystem error", e, parent=self.root)

        return img

    def _win_construct_title(self):
        self.title_icon = self._load_image("logo.png")

        title = Label(self.root, text="Inventory Management System",
                      image=self.title_icon, compound=LEFT,
                      font=("times new roman", 40, "bold"), bg="#010c48",
                      fg="white", anchor="w", padx=20)
        title.place(x=0, y=0, relwidth=1, height=70)

        # Logout button
        btn_logout = Button(self.root, text="Logout",
                            font=("times new roman", 15, "bold"), bg="yellow",
                            cursor="hand2")
        btn_logout.place(x=1150, y=10, height=50, width=150)

        # Clock
        self.lbl_clock = Label(self.root, font=("times new roman", 15),
                               bg="#4d636d", fg="white")
        self.lbl_clock.place(x=0, y=70, relwidth=1, height=30)

    def _win_construct_leftmenu(self):
        self.img_menu_logo = Image.open(os.path.join(IMG_DIR, "menu.png"))
        self.img_menu_logo = self.img_menu_logo.resize((200, 200))
        self.img_menu_logo = ImageTk.PhotoImage(self.img_menu_logo)

        left_menu = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        left_menu.place(x=0, y=102, width=200, height=565)

        lbl_menu_logo = Label(left_menu, image=self.img_menu_logo)
        lbl_menu_logo.pack(side=TOP, fill=X)

        lbl_menu = Label(left_menu, text="Menu", font=("times new roman", 20),
                         bg="#009688")
        lbl_menu.pack(side=TOP, fill=X)

        self.icon_side = PhotoImage(file=os.path.join(IMG_DIR, "side.png"))

        def add_button(buttontext, callback):
            return Button(left_menu, text=buttontext, command=callback,
                          image=self.icon_side, compound=LEFT, padx=5,
                          anchor="w", font=("times new roman", 20, "bold"),
                          bg="white", bd=3, cursor="hand2").pack(side=TOP, fill=X)

        btn_employee = add_button("Employee", self.employee)
        btn_supplier = add_button("Supplier", self.supplier)
        btn_category = add_button("Category", self.category)
        btn_product = add_button("Products", self.product)
        btn_sales = add_button("Sales", self.sales)
        btn_exit = add_button("Exit", self.root.destroy)

    def _win_construct_middlelabels(self):
        btn_i = 0
        btn_maxrow = 3

        def add_label(color):
            nonlocal btn_i, btn_maxrow

            initialposx = 300
            initialposy = 120
            offsetx = 350
            offsety = 180

            lbl = Label(self.root, bd=5, relief=RIDGE, bg=color, fg="white",
                        font=("goudy old style", 20, "bold"))

            lbl.place(x=initialposx + offsetx * (btn_i % btn_maxrow), 
                      y=initialposy + offsety * (btn_i // btn_maxrow), 
                      height=150, width=300)

            btn_i += 1

            return lbl

        self.lbl_employee = add_label("#33bbf9")
        self.lbl_supplier = add_label("#ff5722")
        self.lbl_category = add_label("#009688")
        self.lbl_product = add_label("#607d8b")
        self.lbl_sales = add_label("#ffc107")

    def _win_construct_footer(self):
        lbl_footer = Label(self.root, text="IMS-Inventory Management System",
            font=("times new roman", 12), bg="#4d636d", fg="white"
        ).pack(side=BOTTOM, fill=X)

    def __init__(self, root):
        self._init_window(root)

        self.update_content()

    # App launcher functions
    def employee(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = employeeClass(self.new_win)

    def supplier(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = supplierClass(self.new_win)

    def category(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = categoryClass(self.new_win)

    def product(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = productClass(self.new_win)

    def sales(self):
        self.new_win = Toplevel(self.root)
        self.new_obj = salesClass(self.new_win)

    def update_content(self):
        con = connection_get()

        with con:
            cur = con.cursor()

            try:
                cur.execute("select * from product")
                product = cur.fetchall()

                cur.execute("select * from category")
                category = cur.fetchall()

                cur.execute("select * from employee")
                employee = cur.fetchall()

                cur.execute("select * from supplier")
                supplier = cur.fetchall()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
            except Exception as e:
                messagebox.showerror("Error", e, parent=self.root)

        self.lbl_product.config(text=f"Total Product\n[ {len(product)} ]")
        self.lbl_category.config(text=f"Total Category\n[ {len(category)} ]")
        self.lbl_employee.config(text=f"Total Employee\n[ {len(employee)} ]")
        self.lbl_supplier.config(text=f"Total Supplier\n[ {len(supplier)} ]")

        bill = len(os.listdir(BILL_DIR))
        self.lbl_sales.config(text=f"Total Sales\n[ {bill} ]")

        time_ = time.strftime("%I:%M:%S")
        date_ = time.strftime("%d-%m-%Y")
        self.lbl_clock.config(
            text=f"Welcome to Inventory Management System\t\t Date: {date_}\t\t Time: {time_}"
        )

        self.lbl_clock.after(200, self.update_content)

if __name__ == "__main__":
    root = Tk()
    obj = IMS(root)
    root.mainloop()

    connection_close()

