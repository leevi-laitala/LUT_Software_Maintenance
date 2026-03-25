import os

from PIL import Image, ImageTk
from tkinter import ttk, messagebox
from tkinter import *

import imsutil

from config import BASE_DIR, IMG_DIR, BILL_DIR

os.makedirs(BILL_DIR, exist_ok=True)

class salesClass:
    def __init__(self, root):
        self.bill_list = []
        self.var_invoice = StringVar()

        self._init_window(root)

        self.show()

    def _init_window(self, root) -> None:
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        self._win_construct_title()
        self._win_construct_bill_list()
        self._win_construct_bill_area()
        self._win_construct_image()

    def _win_construct_title(self) -> None:
        lbl_title = Label(self.root, text="View Customer Bills",
                          font=("goudy old style", 30), bg="#184a45", fg="white",
                          bd=3, relief=RIDGE)

        lbl_invoice = Label(self.root, text="Invoice No.",
                            font=("times new roman", 15), bg="white")

        txt_invoice = Entry(self.root, textvariable=self.var_invoice,
                            font=("times new roman", 15), bg="lightyellow")

        btn_search = Button(self.root, text="Search", command=self.search,
                            font=("times new roman", 15, "bold"),
                            bg="#2196f3", fg="white", cursor="hand2")

        btn_clear = Button(self.root, text="Clear", command=self.clear,
                           font=("times new roman", 15, "bold"),
                           bg="lightgray", cursor="hand2")

        lbl_title.pack(side=TOP, fill=X, padx=10, pady=20)
        lbl_invoice.place(x=50, y=100)
        txt_invoice.place(x=160, y=100, width=180, height=28)
        btn_search.place(x=360, y=100, width=120, height=28)
        btn_clear.place(x=490, y=100, width=120, height=28)

    def _win_construct_bill_list(self) -> None:
        sales_frame = Frame(self.root, bd=3, relief=RIDGE)
        sales_frame.place(x=50, y=140, width=200, height=330)

        sales_list_scroll = Scrollbar(sales_frame, orient=VERTICAL)
        sales_list_scroll.pack(side=RIGHT, fill=Y)

        self.sales_list = Listbox(sales_frame, font=("goudy old style", 15),
                                  bg="white", yscrollcommand=sales_list_scroll.set)
        self.sales_list.pack(fill=BOTH, expand=1)
        self.sales_list.bind("<ButtonRelease-1>", self.get_data)

        sales_list_scroll.config(command=self.sales_list.yview)

    def _win_construct_bill_area(self):
        bill_frame = Frame(self.root, bd=3, relief=RIDGE)
        bill_frame.place(x=280, y=140, width=410, height=330)

        bill_label = Label(bill_frame, text="Customer Bill Area",
                           font=("goudy old style", 20), bg="orange")
        bill_label.pack(side=TOP, fill=X)

        bill_area_scroll = Scrollbar(bill_frame, orient=VERTICAL)
        bill_area_scroll.pack(side=RIGHT, fill=Y)

        self.bill_area = Text(bill_frame, bg="lightyellow", 
                              yscrollcommand=bill_area_scroll.set)
        self.bill_area.pack(fill=BOTH, expand=1)

        bill_area_scroll.config(command=self.bill_area.yview)

    def _win_construct_image(self):
        self.bill_photo = imsutil.load_image(self.root, "cat2.jpg", (450, 300))
        lbl_image = Label(self.root, image=self.bill_photo, bd=0)
        lbl_image.place(x=700, y=110)

    def show(self):
        del self.bill_list[:]
        self.sales_list.delete(0, END)

        for i in os.listdir(BILL_DIR):
            if i.split('.')[-1] == 'txt':
                self.sales_list.insert(END, i)
                self.bill_list.append(i.split('.')[0])

    def get_data(self, ev):
        index_ = self.sales_list.curselection()
        if not index_:
            return

        file_name = self.sales_list.get(index_)
        self.bill_area.delete('1.0', END)

        file_path = os.path.join(BILL_DIR, file_name)
        with open(file_path, 'r') as fp:
            for i in fp:
                self.bill_area.insert(END, i)

    def search(self):
        if self.var_invoice.get() == "":
            messagebox.showerror("Error", "Invoice no. should be required", parent=self.root)
        else:
            if self.var_invoice.get() in self.bill_list:
                file_path = os.path.join(BILL_DIR, f"{self.var_invoice.get()}.txt")
                self.bill_area.delete('1.0', END)

                with open(file_path, 'r') as fp:
                    for i in fp:
                        self.bill_area.insert(END, i)
            else:
                messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)

    def clear(self):
        self.show()
        self.bill_area.delete('1.0', END)


if __name__ == "__main__":
    root = Tk()
    obj = salesClass(root)
    root.mainloop()

