from tkinter import *
from tkinter import ttk, messagebox
import sqlite3

import imsutil
import dbmanager

class employeeClass:
    def __init__(self, root):
        self.var_searchby = StringVar()
        self.var_searchtxt = StringVar()
        self.var_emp_id = StringVar()
        self.var_gender = StringVar()
        self.var_contact = StringVar()
        self.var_name = StringVar()
        self.var_dob = StringVar()
        self.var_doj = StringVar()
        self.var_email = StringVar()
        self.var_pass = StringVar()
        self.var_utype = StringVar()
        self.var_salary = StringVar()

        self._formfnt = ("goudy old style", 15)

        self._init_window(root)

        self.show()

    def _add_label(self, root, label: str, pos: tuple, bg: str = "white"):
        if label == "":
            return

        l = Label(root, text=label, font=self._formfnt, bg=bg)
        l.place(x=pos[0], y=pos[1])

    def _add_entry(self, root, label: str, entryvar, pos: tuple):
        self._add_label(root, label, pos)

        e = Entry(root, textvariable=entryvar, font=self._formfnt, 
                  bg="lightyellow")
        e.place(x=pos[0] + 100, y=pos[1], width=180)

    def _add_combobox(self, root, label: str, entryvar, values: tuple, pos: tuple):
        self._add_label(root, label, pos)

        c = ttk.Combobox(root, textvariable=entryvar, values=values, 
                         state='readonly', justify=CENTER, font=self._formfnt)
        c.place(x=pos[0] + 100, y=pos[1], width=180)
        c.current(0)

    def _add_button(self, root, buttontext, callback, color, pos):
        btn = Button(root, text=buttontext, command=callback,
                     font=self._formfnt, bg=color, fg="white", cursor="hand2")
        btn.place(x=pos[0], y=pos[1], width=110, height=28)

    def _init_window(self,  root):
        self.root = root
        self.root.geometry("1100x500+320+220")
        self.root.config(bg="white")
        self.root.resizable(False,  False)
        self.root.focus_force()

        self._win_construct_search()
        self._win_construct_form()
        self._win_construct_details()

    def _win_construct_search(self):
        search_frame = LabelFrame(self.root, text="Search Employee", 
                                  font=("goudy old style", 12, "bold"), bd=2, 
                                  relief=RIDGE, bg="white")
        search_frame.place(x=250, y=20, width=600, height=70)

        self._add_combobox(search_frame, "", self.var_searchby,
                           ("Select", "Email", "Name", "Contact"), (-90, 10))

        self._add_entry(search_frame, "", self.var_searchtxt, (100, 10))

        btn_search=Button(search_frame, command=self.search, text="Search", 
                          font=self._formfnt, bg="#4caf50", 
                          fg="white", cursor="hand2")
        btn_search.place(x=410, y=9, width=150, height=30)

    def _win_construct_form(self):
        _ = Label(self.root, text="Employee Details", font=self._formfnt, 
                  bg="#0f4d7d", fg="white").place(x=50, y=100, width=1000)

        self._add_label(self.root, "Address", (50, 270))
        self.txt_address=Text(self.root, font=self._formfnt, bg="lightyellow")
        self.txt_address.place(x=150, y=270, width=300, height=60)

        self._add_entry(self.root, "Emp ID", self.var_emp_id, (50, 150))
        self._add_entry(self.root, "Contact", self.var_contact, (750, 150))
        self._add_entry(self.root, "Name", self.var_name, (50, 190))
        self._add_entry(self.root, "D.O.B.", self.var_dob, (350, 190))
        self._add_entry(self.root, "D.O.J.", self.var_doj, (750, 190))
        self._add_entry(self.root, "Email", self.var_email, (50, 230))
        self._add_entry(self.root, "Password", self.var_pass, (350, 230))
        self._add_entry(self.root, "Salary", self.var_salary, (500, 270))

        self._add_button(self.root, "Save", self.add, "#2196f3", (500, 305))
        self._add_button(self.root, "Update", self.update, "#4caf50", (620, 305))
        self._add_button(self.root, "Delete", self.delete, "#f44336", (740, 305))
        self._add_button(self.root, "Clear", self.clear, "#607d8b", (860, 305))

        self._add_combobox(self.root, "Gender", self.var_gender,
                           ("Select", "Male", "Female", "Other"), (350, 150))
        self._add_combobox(self.root, "User Type", self.var_utype,
                           ("Admin", "Employee"), (750, 230))

    def _win_construct_details(self):
        emp_frame=Frame(self.root, bd=3, relief=RIDGE)
        emp_frame.place(x=0, y=350, relwidth=1, height=150)

        items = [
            ("eid", "EMP ID", 90),
            ("name", "Name", 100),
            ("email", "Email", 100),
            ("gender", "Gender", 100),
            ("contact", "Contact", 100),
            ("dob", "D.O.B.", 100),
            ("doj", "D.O.J.", 100),
            ("pass", "Password", 100),
            ("utype", "User Type", 100),
            ("address", "Address", 100),
            ("salary", "Salary", 100),
        ]

        self.EmployeeTable = imsutil.construct_scrollable_table(emp_frame, items)

        self.EmployeeTable.pack(fill=BOTH, expand=1)
        self.EmployeeTable.bind("<ButtonRelease-1>", self.get_data)

    def _fetch_eid(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        cur.execute("select * from employee where eid=?", (self.var_emp_id.get(),))
        return cur.fetchone()

    def add(self):
        if self.var_emp_id.get() == "":
            messagebox.showerror("Error", "Employee ID must be required", parent=self.root)
            return

        row = None
        try:
            row = self._fetch_eid()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if row is not None:
            messagebox.showerror("Error", "This Employee ID is already assigned", parent=self.root)
            return
        
        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            with con:
                cur.execute("insert into employee(eid, name, email, gender, contact, dob, doj, pass, utype, address, salary) values(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
                    self.var_emp_id.get(), 
                    self.var_name.get(), 
                    self.var_email.get(), 
                    self.var_gender.get(), 
                    self.var_contact.get(), 
                    self.var_dob.get(), 
                    self.var_doj.get(), 
                    self.var_pass.get(), 
                    self.var_utype.get(), 
                    self.txt_address.get('1.0', END), 
                    self.var_salary.get(),))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Employee Added Successfully", parent=self.root)

        self.clear()
        self.show()

    def show(self):
        rows = []

        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            cur.execute("select * from employee")
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        self.EmployeeTable.delete(*self.EmployeeTable.get_children())

        for row in rows:
            self.EmployeeTable.insert('', END, values=row)

    def get_data(self, ev):
        f = self.EmployeeTable.focus()
        content = (self.EmployeeTable.item(f))
        row = content['values']

        if not row:
            return

        self.var_emp_id.set(row[0])
        self.var_name.set(row[1])
        self.var_email.set(row[2])
        self.var_gender.set(row[3])
        self.var_contact.set(row[4])
        self.var_dob.set(row[5])
        self.var_doj.set(row[6])
        self.var_pass.set(row[7])
        self.var_utype.set(row[8])
        self.txt_address.delete('1.0', END)
        self.txt_address.insert(END, row[9])
        self.var_salary.set(row[10])

    def update(self):
        if self.var_emp_id.get() == "":
            messagebox.showerror("Error", "Employee ID must be required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = None
        try:
            row = self._fetch_eid()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if row is None:
            messagebox.showerror("Error", "Invalid Employee ID", parent=self.root)
            return

        try:
            with con:
                cur.execute("update employee set name=?, email=?, gender=?, contact=?, dob=?, doj=?, pass=?, utype=?, address=?, salary=? where eid=?", (
                    self.var_name.get(), 
                    self.var_email.get(), 
                    self.var_gender.get(), 
                    self.var_contact.get(), 
                    self.var_dob.get(), 
                    self.var_doj.get(), 
                    self.var_pass.get(), 
                    self.var_utype.get(), 
                    self.txt_address.get('1.0', END), 
                    self.var_salary.get(), 
                    self.var_emp_id.get(), 
                ))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Success", "Employee Updated Successfully", parent=self.root)
        self.show()

    def delete(self):
        if self.var_emp_id.get()=="":
            messagebox.showerror("Error", "Employee ID must be required", parent=self.root)
            return

        con = dbmanager.connection_get()
        cur = con.cursor()

        row = None
        try:
            row = self._fetch_eid()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if row is None:
            messagebox.showerror("Error", "Invalid Employee ID", parent=self.root)
            return

        if not messagebox.askyesno("Confirm", "Do you really want to delete?", parent=self.root):
            return

        try:
            with con:
                cur.execute("delete from employee where eid=?", (self.var_emp_id.get(), ))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        messagebox.showinfo("Delete", "Employee Deleted Successfully", parent=self.root)

        self.clear()

    def clear(self):
        self.var_emp_id.set("")
        self.var_name.set("")
        self.var_email.set("")
        self.var_gender.set("Select")
        self.var_contact.set("")
        self.var_dob.set("")
        self.var_doj.set("")
        self.var_pass.set("")
        self.var_utype.set("Admin")
        self.txt_address.delete('1.0', END)
        self.var_salary.set("")
        self.var_searchby.set("Select")
        self.var_searchtxt.set("")
        self.show()

    def search(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        # SQL injection sanitization
        ALLOWED_COLUMS = {"email", "name", "contact"}
        column = self.var_searchby.get().lower()
        if column not in ALLOWED_COLUMS:
            messagebox.showerror("Error", "Invalid search column", parent=self.root)
            return

        if self.var_searchby.get() == "Select":
            messagebox.showerror("Error", "Select Search By option", parent=self.root)
            return

        if self.var_searchtxt.get() == "":
            messagebox.showerror("Error", "Search input should be required", parent=self.root)
            return

        try:
            cur.execute(f"select * from employee where {column} like ?", 
                        (f"%{self.var_searchtxt.get()}%",))
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if len(rows) == 0:
            messagebox.showerror("Error", "No record found!!!", parent=self.root)
            return

        self.EmployeeTable.delete(*self.EmployeeTable.get_children())

        for row in rows:
            self.EmployeeTable.insert('', END, values=row)

if __name__=="__main__":
    root = Tk()
    obj = employeeClass(root)
    root.mainloop()

