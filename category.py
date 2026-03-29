from tkinter import*
from PIL import Image,ImageTk
from tkinter import ttk, messagebox
import sqlite3

import imsutil as iu
import dbmanager

class categoryClass:
    def _init_window(self, root):
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        self._win_construct_title()

    def _win_construct_title(self):
        _ = Label(self.root, text="Manage Product Category", 
                  font=("goudy old style", 30), bg="#184a45", fg="white", bd=3,
                  relief=RIDGE).pack(side=TOP, fill=X, padx=10, pady=20)
        
        _ = Label(self.root, text="Enter Category Name", 
                  font=("goudy old style", 30), bg="white").place(x=50, y=100)
        _ = iu.add_entry(self.root, "", self.var_name, (50, 170))

    def __init__(self, root):
        self.var_cat_id = StringVar()
        self.var_name = StringVar()

        self._init_window(root)

        _ = iu.add_button(self.root, "Add", self.add, "#4caf50", (360, 170))
        _ = iu.add_button(self.root, "Delete", self.delete, "red", (520, 170))

        cat_frame=Frame(self.root, bd=3, relief=RIDGE)
        cat_frame.place(x=700, y=100, width=380, height=100)

        table = [
            ("cid", "C ID", 90),
            ("name", "Name", 100),
        ]

        self.table = iu.construct_scrollable_table(cat_frame, table)

        self.table.pack(fill=BOTH, expand=1)
        self.table.bind("<ButtonRelease-1>", self.get_data)
        self.show()

        self.im1 = iu.load_image(self.root, "cat1.jpg", (500, 250))
        _ = Label(self.root, image=self.im1, bd=2, relief=RAISED).place(x=50, y=220)

        self.im2 = iu.load_image(self.root, "cat3.jpg", (500, 250))
        _ = Label(self.root, image=self.im2, bd=2, relief=RAISED).place(x=580, y=220)

    def add(self):
        if self.var_name.get() == "":
            messagebox.showerror("Error", "Category Name must be required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = None
        try:
            cur.execute("Select * from category where name=?", (self.var_name.get(),))
            row = cur.fetchone()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if row is not None:
            messagebox.showerror("Error", "Category already present", parent=self.root)
            return

        try:
            with con:
                cur.execute("insert into category(name) values(?)", (self.var_name.get(),))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Category Added Successfully", parent=self.root)

        self.clear()
        self.show()

    def show(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        rows = None
        try:
            cur.execute("select * from category")
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        self.table.delete(*self.table.get_children())
        for row in rows:
            self.table.insert('', END, values=row)
    
    def delete(self):
        if self.var_cat_id.get() == "":
            messagebox.showerror("Error", "Category name must be required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            cur.execute("Select * from category where cid=?",(self.var_cat_id.get(),))
            row = cur.fetchone()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if row is None:
            messagebox.showerror("Error", "Invalid Category Name", parent=self.root)
            return

        if not messagebox.askyesno("Confirm", "Do you really want to delete?", parent=self.root):
            return

        try:
            with con:
                cur.execute("delete from category where cid=?", (self.var_cat_id.get(),))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Delete", "Category Deleted Successfully", parent=self.root)

        self.clear()
    
    def clear(self):
        self.var_name.set("")
        self.var_cat_id.set("")
        self.show()

    def get_data(self,ev):
        f = self.table.focus()
        content = (self.table.item(f))
        row = content['values']

        if not row:
            return

        self.var_cat_id.set(row[0])
        self.var_name.set(row[1])

if __name__ == "__main__":
    root = Tk()
    obj = categoryClass(root)
    root.mainloop()
