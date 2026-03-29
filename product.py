from tkinter import*
from PIL import Image,ImageTk
from tkinter import ttk,messagebox
import sqlite3

import dbmanager
import imsutil as iu

class productClass:
    def __init__(self, root):
        self.cat_list = ["Empty"]
        self.sup_list = ["Empty"]

        self.fetch_cat_sup()

        self.var_cat = StringVar()
        self.var_sup = StringVar()
        self.var_pid = StringVar()
        self.var_name = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_status = StringVar()
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()

        self._init_window(root)
        self.show()

    def _init_window(self, root):
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.config(bg="white")
        self.root.resizable(False, False)
        self.root.focus_force()

        self._win_construct_title()
        self._win_construct_form()
        self._win_construct_search()
        self._win_construct_details()

    def _win_construct_title(self):
        self.product_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        self.product_frame.place(x=10, y=10, width=450, height=480)

        t = Label(self.product_frame, text="Manage Product Details", 
                  font=("goudy old style", 18), bg="#0f4d7d", fg="white")
        t.pack(side=TOP, fill=X)

    def _win_construct_form(self):
        _ = iu.add_combobox(self.product_frame, "Category", self.var_cat,
                            self.cat_list, (30, 60), xo=120)
        _ = iu.add_combobox(self.product_frame, "Supplier", self.var_sup,
                            self.sup_list, (30, 110), xo=120)
        _ = iu.add_combobox(self.product_frame, "Status", self.var_status,
                            ("Active", "Inactive"), (30, 310), xo=120)
        
        _ = iu.add_entry(self.product_frame, "Name", self.var_name, 
                         (30, 160), xo=120)
        _ = iu.add_entry(self.product_frame, "Price", self.var_price, 
                         (30, 210), xo=120)
        _ = iu.add_entry(self.product_frame, "Quantity", self.var_qty, 
                         (30, 260), xo=120)
        
        _ = iu.add_button(self.product_frame, "Save", self.add, "#2196f3",
                          (10, 400))
        _ = iu.add_button(self.product_frame, "Update", self.update, "#4caf50",
                          (120, 400))
        _ = iu.add_button(self.product_frame, "Delete", self.delete, "#f44336",
                          (230, 400))
        _ = iu.add_button(self.product_frame, "Clear", self.clear, "#607d8b",
                          (340, 400))

    def _win_construct_search(self):
        f = LabelFrame(self.root, text="Search Product",
                       font=("goudy old style", 12, "bold"), bd=2,
                       relief=RIDGE, bg="white")
        f.place(x=480, y=10, width=600, height=80)

        _ = iu.add_combobox(f, "", self.var_searchby,
                            ("Select", "Category", "Supplier", "Name"),
                            (-90, 10))

        _ = iu.add_entry(f, "", self.var_searchtxt, (100, 10))
        _ = iu.add_button(f, "Search", self.search, "#4caf50", (400, 9))

    def _win_construct_details(self):
        self.product_frame=Frame(self.root, bd=3, relief=RIDGE)
        self.product_frame.place(x=480, y=100, width=600, height=390)

        table = [
            ("pid", "P ID", 90),
            ("category", "Category", 100),
            ("supplier", "Supplier", 100),
            ("name", "Name", 100),
            ("price", "Price", 100),
            ("qty", "Quantity", 100),
            ("status", "Status", 100)
        ]

        self.table = iu.construct_scrollable_table(self.product_frame, table)

        self.table.pack(fill=BOTH, expand=1)
        self.table.bind("<ButtonRelease-1>", self.get_data)

    def fetch_cat_sup(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            cur.execute("select name from category")
            cat = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        # When no categories, the list contains ["Empty"], so the dropdown
        # menu shows "Empy". When there exists categories, the first element
        # should be "Select", so it shows in the dropdown menu as a instruction
        # for user
        if len(cat) > 0:
            self.cat_list = ["Select"]
            for i in cat:
                self.cat_list.append(i[0])

        try:
            cur.execute("select name from supplier")
            sup = cur.fetchall()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        if len(sup) > 0:
            self.sup_list = ["Select"]
            for i in sup:
                self.sup_list.append(i[0])
    
    def add(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        if any(v in {"Select", "Empty"} for v in (self.var_cat.get(), self.var_sup.get())):
            messagebox.showerror("Error", "All fields are required", parent=self.root)
            return

        row = None
        try:
            cur.execute("Select * from product where name=?", (self.var_name.get(), ))
            row = cur.fetchone()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        if row != None:
            messagebox.showerror("Error", "Product already present", parent=self.root)
            return

        try:
            with con:
                cur.execute("insert into product(Category,Supplier,name,price,qty,status) values(?,?,?,?,?,?)",(
                    self.var_cat.get(),
                    self.var_sup.get(),
                    self.var_name.get(),
                    self.var_price.get(),
                    self.var_qty.get(),
                    self.var_status.get(),))
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Product Added Successfully", parent=self.root)

        self.clear()
        self.show()

    def show(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            cur.execute("select * from product")
            rows = cur.fetchall()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        self.table.delete(*self.table.get_children())
        for row in rows:
            self.table.insert('', END, values=row)

    def get_data(self, ev):
        f = self.table.focus()
        content = (self.table.item(f))
        row = content['values']

        if not row:
            return

        self.var_pid.set(row[0])
        self.var_cat.set(row[1])
        self.var_sup.set(row[2])
        self.var_name.set(row[3])
        self.var_price.set(row[4])
        self.var_qty.set(row[5])
        self.var_status.set(row[6])

    def update(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        if self.var_pid.get() == "":
            messagebox.showerror("Error", "Please select product from list", parent=self.root)
            return

        row = None
        try:
            cur.execute("Select * from product where pid=?", (self.var_pid.get(),))
            row = cur.fetchone()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        if row == None:
            messagebox.showerror("Error", "Invalid Product", parent=self.root)
            return

        try:
            with con:
                cur.execute("update product set Category=?,Supplier=?,name=?,price=?,qty=?,status=? where pid=?",(
                    self.var_cat.get(),
                    self.var_sup.get(),
                    self.var_name.get(),
                    self.var_price.get(),
                    self.var_qty.get(),
                    self.var_status.get(),
                    self.var_pid.get(),))
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Product Updated Successfully", parent=self.root)

        self.show()

    def delete(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        if self.var_pid.get()=="":
            messagebox.showerror("Error", "Select Product from the list", parent=self.root)
            return
        
        try:
            cur.execute("Select * from product where pid=?", (self.var_pid.get(),))
            row = cur.fetchone()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        if row == None:
            messagebox.showerror("Error", "Invalid Product", parent=self.root)
            return

        if not messagebox.askyesno("Confirm", "Do you really want to delete?", parent=self.root):
            return

        try:
            with con:
                cur.execute("delete from product where pid=?", (self.var_pid.get(), ))
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Delete", "Product Deleted Successfully", parent=self.root)

        self.clear()

    def search(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        if self.var_searchby.get() in {"Select", ""}:
            messagebox.showerror("Error", "Search input is required", parent=self.root)

        ALLOWED_COLUMS = {"category", "supplier", "name"}
        column = self.var_searchby.get().lower()
        if column not in ALLOWED_COLUMS:
            messagebox.showerror("Error", "Invalid search column", parent=self.root)
            return

        if self.var_searchtxt.get() == "":
            messagebox.showerror("error", "search input should be required", parent=self.root)
            return

        try:
            cur.execute(f"select * from product where {column} like ?",
                        (f"%{self.var_searchtxt.get()}%",))
            rows = cur.fetchall()
        except sqlite3.error as e:
            messagebox.showerror("sqlite error", e, parent=self.root)
            return

        if len(rows) == 0:
            messagebox.showerror("Error", "No record found!!!", parent=self.root)
            return

        self.table.delete(*self.table.get_children())
        for row in rows:
            self.table.insert('', END, values=row)

    def clear(self):
        self.var_cat.set(self.cat_list[0])
        self.var_sup.set(self.sup_list[0])
        self.var_name.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_status.set("Active")
        self.var_pid.set("")
        self.var_searchby.set("Select")
        self.var_searchtxt.set("")

        self.show()

if __name__ == "__main__":
    root = Tk()
    obj = productClass(root)
    root.mainloop()
