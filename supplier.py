from tkinter import *
from tkinter import ttk, messagebox

from config import FNT_FORM

import sqlite3
import imsutil as iu
import dbmanager

class supplierClass:
    def __init__(self, root):
        self.var_searchtxt = StringVar()
        self.var_sup_invoice = StringVar()
        self.var_name = StringVar()
        self.var_contact = StringVar()

        self._init_window(root)

        self.show()

    def _init_window(self, root) -> None:
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        self._win_construct_header()
        self._win_construct_search()
        self._win_construct_form()
        self._win_construct_details()

    def _win_construct_header(self) -> None:
        title = Label(self.root, text="Supplier Details",
                      font=("goudy old style",20,"bold"), bg="#0f4d7d", fg="white")
        title.place(x=50, y=10, width=1000, height=40)

    def _win_construct_search(self) -> None:
        _ = iu.add_entry(self.root, "Invoice No.", self.var_searchtxt, (700, 80))
        _ = iu.add_button(self.root, "Search", self.search, "#4caf50", (980, 79))

    def _win_construct_form(self) -> None:
        _ = iu.add_entry(self.root, "Invoice No.", self.var_sup_invoice, (50, 80), xo=130)
        _ = iu.add_entry(self.root, "Name", self.var_name, (50, 120), xo=130)
        _ = iu.add_entry(self.root, "Contact", self.var_contact, (50, 160), xo=130)

        _ = iu.add_label(self.root, "Description", (50, 200))

        self.txt_desc = Text(self.root, font=FNT_FORM, 
                             bg="lightyellow")
        self.txt_desc.place(x=180, y=200, width=470, height=120)

        _ = iu.add_button(self.root, "Save", self.add, "#2196f3", (180, 370))
        _ = iu.add_button(self.root, "Update", self.update, "#4caf50", (300, 370))
        _ = iu.add_button(self.root, "Delete", self.delete, "#f44336", (420, 370))
        _ = iu.add_button(self.root, "Clear", self.clear, "#607d8b", (540, 370))

    def _win_construct_details(self) -> None:
        sup_frame = Frame(self.root, bd=3, relief=RIDGE)
        sup_frame.place(x=700, y=120, width=380, height=350)

        table = [
            ("invoice", "Invoice", 90),
            ("name", "Name", 100),
            ("contact", "Contact", 100),
            ("desc", "Description", 100),
        ]

        self.table = iu.construct_scrollable_table(sup_frame, table)

        self.table.pack(fill=BOTH, expand=1)
        self.table.bind("<ButtonRelease-1>", self.get_data)

    def add(self) -> None:
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice is required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = self._fetch_invoice(self.var_sup_invoice.get())

        if row is not None:
            messagebox.showerror("Error", "Invoice no. is already assigned", parent=self.root)
            return

        try:
            with con:
                cur.execute("insert into supplier(invoice,name,contact,desc) values(?,?,?,?)", (
                            self.var_sup_invoice.get(),
                            self.var_name.get(),
                            self.var_contact.get(),
                            self.txt_desc.get('1.0', END)))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Supplier Added Successfully", parent=self.root)

        self.clear()
        self.show()

    def show(self) -> None:
        rows = []

        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            cur.execute("select * from supplier")
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        # Clear table
        self.table.delete(*self.table.get_children())
        
        # Add fetched data to the table
        for row in rows:
            self.table.insert('', END, values=row)

    def update(self) -> None:
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice is required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = self._fetch_invoice(self.var_sup_invoice.get())

        if row is None:
            messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)
            return

        try:
            with con:
                cur.execute("update supplier set name=?,contact=?,desc=? where invoice=?", (
                            self.var_name.get(),
                            self.var_contact.get(),
                            self.txt_desc.get('1.0', END),
                            self.var_sup_invoice.get()))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success","Supplier Updated Successfully", parent=self.root)

        self.show()

    def delete(self) -> None:
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error","Invoice No. is required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = self._fetch_invoice(self.var_sup_invoice.get())

        if row is None:
            messagebox.showerror("Error","Invalid Invoice No.", parent=self.root)
            return

        if not messagebox.askyesno("Confirm","Do you really want to delete?", parent=self.root):
            return

        try:
            with con:
                cur.execute("delete from supplier where invoice=?", (self.var_sup_invoice.get(),))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Delete", "Supplier deleted Successfully", parent=self.root)
        self.clear()

    def clear(self) -> None:
        self.var_sup_invoice.set("")
        self.var_name.set("")
        self.var_contact.set("")
        self.txt_desc.delete('1.0', END)
        self.var_searchtxt.set("")
        self.show()

    def search(self) -> None:
        if self.var_searchtxt.get() == "":
            messagebox.showerror("Error", "Invoice No. is required", parent=self.root)
            return

        con = dbmanager.connection_get()

        row = self._fetch_invoice(self.var_searchtxt.get())

        if row is None:
            messagebox.showerror("Error", "No record found!", parent=self.root)
            return

        self.table.delete(*self.table.get_children())
        self.table.insert('', END, values=row)

    def _fetch_invoice(self, invoice: str):
        con = dbmanager.connection_get()
        cur = con.cursor()

        cur.execute("select * from supplier where invoice=?", (invoice,))
        return cur.fetchone()

    def get_data(self, ev) -> None:
        f = self.table.focus()
        content = (self.table.item(f))
        row = content['values']

        if not row:
            return

        self.var_sup_invoice.set(row[0])
        self.var_name.set(row[1])
        self.var_contact.set(row[2])
        self.txt_desc.delete('1.0', END)
        self.txt_desc.insert(END,row[3])

if __name__ == "__main__":
    root = Tk()
    obj = supplierClass(root)
    root.mainloop()

