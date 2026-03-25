from tkinter import *
from PIL import Image, ImageTk
from tkinter import ttk, messagebox

import sqlite3
import imsutil

class supplierClass:
    def __init__(self, root):
        self.var_searchby = StringVar()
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

    def _win_construct_header(self) -> None:
        title = Label(self.root, text="Supplier Details",
                      font=("goudy old style",20,"bold"), bg="#0f4d7d", fg="white")
        title.place(x=50, y=10, width=1000, height=40)

    def _win_construct_search(self) -> None:
        lbl_search=Label(self.root, text="Invoice No.", bg="white",
                         font=("goudy old style", 15))
        lbl_search.place(x=700, y=80)

        txt_search=Entry(self.root, textvariable=self.var_searchtxt, 
                         font=("goudy old style", 15), bg="lightyellow")
        txt_search.place(x=850, y=80, width=160)

        btn_search=Button(self.root, command=self.search, text="Search",
                          font=("goudy old style", 15), bg="#4caf50",
                          fg="white", cursor="hand2")
        btn_search.place(x=980, y=79, width=100, height=28)

    def _win_construct_form(self) -> None:
        lbl_i = 0

        def add_form(label_text: str, entry_txt_var, wh: tuple):
            nonlocal lbl_i
            offset = 40

            lbl = Label(self.root, text=label_text,
                        font=("goudy old style", 15), bg="white")
            lbl.place(x=50, y=80 + offset * lbl_i)

            entry = Entry(self.root, textvariable=entry_txt_var, 
                          font=("goudy old style", 15), bg="lightyellow")
            entry.place(x=180, y=80 + offset * lbl_i, width=180)

            #return lbl, entry

        add_form("Invoice No.", self.var_sup_invoice)
        add_form("Name", self.var_name)
        add_form("Contact", self.var_contact)
        add_form("Description", self.var_sup_invoice)

        ##---------- row 1 ----------------
        #lbl_supplier_invoice = Label(self.root, text="Invoice No.", font=("goudy old style", 15), bg="white")
        #lbl_supplier.place(x=50,y=80)

        #txt_supplier_invoice = Entry(self.root, textvariable=self.var_sup_invoice, 
        #                             font=("goudy old style", 15),
        #                             bg="lightyellow")
        #txt_supplier_invoice.place(x=180, y=80, width=180)
        #
        ##---------- row 2 ----------------
        #lbl_name = Label(self.root, text="Name", font=("goudy old style", 15),
        #                 bg="white")
        #lbl_name.place(x=50, y=120)
        #txt_name = Entry(self.root, textvariable=self.var_name,
        #                 font=("goudy old style", 15), bg="lightyellow")
        #txt_name.place(x=180, y=120, width=180)
        #
        ##---------- row 3 ----------------
        #lbl_contact = Label(self.root, text="Contact",
        #                    font=("goudy old style", 15), bg="white")
        #lbl_contact.place(x=50, y=160)

        #txt_contact = Entry(self.root, textvariable=self.var_contact,
        #                    font=("goudy old style", 15), bg="lightyellow")
        #txt_contact.place(x=180, y=160, width=180)
        
        #---------- row 4 ----------------
        lbl_desc = Label(self.root, text="Description",
                         font=("goudy old style", 15), bg="white")
        lbl_desc.place(x=50, y=200)

        self.txt_desc = Text(self.root, font=("goudy old style", 15), 
                             bg="lightyellow")
        self.txt_desc.place(x=180, y=200, width=470, height=120)
        

        btn_i = 0
        def add_button(buttontext: str, color: str, callback):
            nonlocal btn_i

            offset = 120

            btn = Button(self.root,
                         text=buttontext,
                         command=callback,
                         font=("goudy old style",15),
                         bg=color,fg="white",cursor="hand2")
            btn.place(x=180 + btn_i * offset, y=370, width=110, height=35)

            btn_i += 1

            return btn

        btn_add = add_button("Save", "#2196f3")
        btn_update = add_button("Update", "#4caf50")
        btn_delete = add_button("Delete", "#f44336")
        btn_clear = add_button("Clear", "#607d8b")

    def _win_construct_details(self) -> None:
        sup_frame=Frame(self.root, bd=3, relief=RIDGE)
        sup_frame.place(x=700, y=120, width=380, height=350)

        scrolly=Scrollbar(sup_frame, orient=VERTICAL)
        scrollx=Scrollbar(sup_frame, orient=HORIZONTAL)\
        
        self.SupplierTable=ttk.Treeview(sup_frame, columns=("invoice", "name", "contact", "desc"), yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=BOTTOM, fill=X)
        scrolly.pack(side=RIGHT, fill=Y)
        scrollx.config(command=self.SupplierTable.xview)
        scrolly.config(command=self.SupplierTable.yview)
        self.SupplierTable.heading("invoice", text="Invoice")
        self.SupplierTable.heading("name", text="Name")
        self.SupplierTable.heading("contact", text="Contact")
        self.SupplierTable.heading("desc", text="Description")
        self.SupplierTable["show"]="headings"
        self.SupplierTable.column("invoice", width=90)
        self.SupplierTable.column("name", width=100)
        self.SupplierTable.column("contact", width=100)
        self.SupplierTable.column("desc", width=100)
        
        self.SupplierTable.pack(fill=BOTH, expand=1)
        self.SupplierTable.bind("<ButtonRelease-1>", self.get_data)

    def add(self) -> None:
        if self.var_sup_invoice.get() == "":
            messagebox.showerror("Error", "Invoice must be required", parent=self.root)
            return

        con = connection_get()
        
        with con:
            cur = con.cursor()

            try:
                cur.execute("select * from supplier where invoice=?", (self.var_sup_invoice.get(),))
                row = cur.fetchone()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")

            if row != None:
                messagebox.showerror("Error", "Invoice no. is already assigned", parent=self.root)
                return

            try:
                cur.execute("insert into supplier(invoice,name,contact,desc) values(?,?,?,?)",(
                            self.var_sup_invoice.get(),
                            self.var_name.get(),
                            self.var_contact.get(),
                            self.txt_desc.get('1.0', END)))
                con.commit()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
            except Exception as ex:
                messagebox.showerror("Error",f"Error due to : {str(ex)}")

        messagebox.showinfo("Success","Supplier Added Successfully",parent=self.root)

        self.clear()
        self.show()

    def show(self) -> None:
        con = connection_get()

        with con:
            cur = con.cursor()

            try:
                cur.execute("select * from supplier")
                rows = cur.fetchall()

            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")

        self.SupplierTable.delete(*self.SupplierTable.get_children())
        
        for row in rows:
            self.SupplierTable.insert('', END, values=row)

    def get_data(self, ev) -> None:
        f = self.SupplierTable.focus()
        content = (self.SupplierTable.item(f))
        row = content['values']
        self.var_sup_invoice.set(row[0])
        self.var_name.set(row[1])
        self.var_contact.set(row[2])
        self.txt_desc.delete('1.0', END)
        self.txt_desc.insert(END,row[3])

    def update(self) -> None:
        con = connection_get()

        with con:
            cur = con.cursor()
            if self.var_sup_invoice.get() == "":
                messagebox.showerror("Error", "Invoice must be required", parent=self.root)
                return

            cur.execute("select * from supplier where invoice=?", (self.var_sup_invoice.get(),))
            row = cur.fetchone()

            if row == None:
                messagebox.showerror("Error", "Invalid Invoice No.", parent=self.root)
                return

            try:
                cur.execute("update supplier set name=?,contact=?,desc=? where invoice=?", (
                    self.var_name.get(),
                    self.var_contact.get(),
                    self.txt_desc.get('1.0', END),
                    self.var_sup_invoice.get()))

                con.commit()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")
                return

        messagebox.showinfo("Success","Supplier Updated Successfully", parent=self.root)

        self.show()

    def delete(self) -> None:
        con = connection_get()
        
        with con:
            cur = con.cursor()
            if self.var_sup_invoice.get() == "":
                messagebox.showerror("Error","Invoice No. must be required", parent=self.root)
                return

            try:
                cur.execute("Select * from supplier where invoice=?", (self.var_sup_invoice.get(),))
                row=cur.fetchone()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")
                return

            if row==None:
                messagebox.showerror("Error","Invalid Invoice No.", parent=self.root)
                return

            op = messagebox.askyesno("Confirm","Do you really want to delete?", parent=self.root)

            if not op:
                return

            try:
                cur.execute("delete from supplier where invoice=?", (self.var_sup_invoice.get(),))
                con.commit()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")
                return

            messagebox.showinfo("Delete", "Supplier Deleted Successfully", parent=self.root)
            self.clear()

    def clear(self) -> None:
        self.var_sup_invoice.set("")
        self.var_name.set("")
        self.var_contact.set("")
        self.txt_desc.delete('1.0', END)
        self.var_searchtxt.set("")
        self.show()

    def search(self) -> None:
        con = connection_get()

        with con:
            cur = con.cursor()
            if self.var_searchtxt.get() == "":
                messagebox.showerror("Error","Invoice No. should be required", parent=self.root)
                return

            try:
                cur.execute("select * from supplier where invoice=?", (self.var_searchtxt.get(),))
                row = cur.fetchone()
            except sqlite3.OperationalError as e:
                messagebox.showerror("Sqlite error", e, parent=self.root)
                return
            except Exception as ex:
                messagebox.showerror("Error", f"Error due to : {str(ex)}")
                return

        if row != None:
            self.SupplierTable.delete(*self.SupplierTable.get_children())
            self.SupplierTable.insert('', END, values=row)
            return
        
        messagebox.showerror("Error", "No record found!!!", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = supplierClass(root)
    root.mainloop()

