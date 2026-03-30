from tkinter import*
from PIL import Image, ImageTk
from tkinter import ttk, messagebox
from typing import Callable
import sqlite3
import time
import os
import tempfile

from config import BILL_DIR, BUSINESS_NAME, BUSINESS_ADDR, BUSINESS_PHONE, DEFAULT_DISCOUNT, DEFAULT_TOTAL_DISCOUNT

import imsutil as iu
import dbmanager

class billClass:
    def __init__(self,root):
        self.cart_list = []
        self.chk_print = 0
        self.var_search = StringVar()
        self.var_cname = StringVar()
        self.var_contact = StringVar()
        self.var_cal_input = StringVar()
        self.var_pid = StringVar()
        self.var_pname = StringVar()
        self.var_price = StringVar()
        self.var_qty = StringVar()
        self.var_stock = StringVar()
        self.var_discount = StringVar()
        self.var_total_discount = StringVar()
        self.var_total_discount.set(f"{DEFAULT_TOTAL_DISCOUNT}")

        self._init_window(root)

        self.show()

    def _init_window(self, root):
        self.root = root
        self.root.geometry("1350x700+110+80")
        self.root.resizable(False, False)
        self.root.config(bg="white")

        iu.construct_dashboard_header(self)
        self._win_construct_product()
        self._win_construct_customer_panel()
        self._win_construct_calculator()
        self._win_construct_cart()
        self._win_construct_addcart()
        self._win_construct_billing()

    def _win_construct_product(self):
        prod_frame_parent = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        prod_frame_parent.place(x=6, y=110, width=410, height=550)

        _ = Label(prod_frame_parent, text="All Products",
                  font=("goudy old style", 20, "bold"),
                  bg="#262626", fg="white").pack(side=TOP, fill=X)
        
        _ = Label(prod_frame_parent,
                  text="Note: 'Enter 0 Quantity to remove product from the Cart'",
                  font=("goudy old style", 12), anchor="w", bg="white",
                  fg="red").pack(side=BOTTOM, fill=X)

        search_frame = Frame(prod_frame_parent, bd=2, relief=RIDGE, bg="white")
        search_frame.place(x=2, y=42, width=398, height=90)

        _ = Label(search_frame, text="Search Product | By Name",
                  font=("times new roman", 15, "bold"), bg="white",
                  fg="green").place(x=2, y=5)
        
        _ = iu.add_entry(search_frame, "Product Name", self.var_search, (2, 45),
                         xo=140, w=140)

        _ = iu.add_button(search_frame, "Show All", self.show, "#083531", (285, 0))
        _ = iu.add_button(search_frame, "Search", self.search, "#2196f3", (285, 45))

        list_frame = Frame(prod_frame_parent, bd=3, relief=RIDGE)
        list_frame.place(x=2, y=140, width=398, height=375)

        table = [
            ("pid", "P ID", 40),
            ("name", "Name", 100),
            ("price", "Price", 100),
            ("qty", "Quantity", 40),
            ("status", "Status", 90)
        ]

        self.product_table = iu.construct_scrollable_table(list_frame, table)
        self.product_table.pack(fill=BOTH, expand=1)
        self.product_table.bind("<ButtonRelease-1>", self.get_data)

    def _win_construct_customer_panel(self):
        customer_frame = Frame(self.root, bd=4, relief=RIDGE, bg="white")
        customer_frame.place(x=420, y=110, width=530, height=70)

        _ = Label(customer_frame, text="Customer Details",
                  font=("goudy old style", 15),
                  bg="lightgray").pack(side=TOP, fill=X)

        _ = iu.add_entry(customer_frame, "Name", self.var_cname, (5, 30), xo=60)
        _ = iu.add_entry(customer_frame, "Contact No.", self.var_contact, (270, 30), xo=120, w=120)

        self.calculations_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        self.calculations_frame.place(x=420, y=190, width=530, height=360)

    def _win_construct_calculator(self):
        calc_frame = Frame(self.calculations_frame, bd=9, relief=RIDGE, bg="white")
        calc_frame.place(x=5, y=10, width=268, height=340)
        calc_frame.columnconfigure(index=0, weight=1)
        calc_frame.columnconfigure(index=1, weight=1)
        calc_frame.columnconfigure(index=2, weight=1)
        calc_frame.columnconfigure(index=3, weight=1)

        self.txt_cal_input = Entry(calc_frame, textvariable=self.var_cal_input,
                                   font=('arial', 15, 'bold'), width=16, bd=10,
                                   relief=GROOVE, state='readonly', justify=LEFT)
        self.txt_cal_input.grid(row=0, column=0, columnspan=4)

        def add_button(txt: str, pos: tuple):
            padding = 15 if pos[0] == 4 else 10 # Last (4th) row is taller
            _ = Button(calc_frame, text=txt, font=('arial', 15, 'bold'),
                       command=lambda:self.get_input(txt), bd=5, width=4,
                       pady=padding, cursor="hand2").grid(row=pos[0], column=pos[1])

        add_button("7", (1, 0))
        add_button("8", (1, 1))
        add_button("9", (1, 2))
        add_button("+", (1, 3))

        add_button("4", (2, 0))
        add_button("5", (2, 1))
        add_button("6", (2, 2))
        add_button("-", (2, 3))

        add_button("1", (3, 0))
        add_button("2", (3, 1))
        add_button("3", (3, 2))
        add_button("*", (3, 3))

        add_button("0", (4, 0))
        add_button("C", (4, 1))
        add_button("=", (4, 2))
        add_button("/", (4, 3))

    def _win_construct_cart(self):
        cart_frame = Frame(self.calculations_frame, bd=3, relief=RIDGE)
        cart_frame.place(x=280, y=8, width=245, height=342)

        self.cart_title = Label(cart_frame, text="Cart - Total Products: [0]", 
                  font=("goudy old style",15), bg="lightgray")
        self.cart_title.pack(side=TOP, fill=X)

        table = [
            ("pid", "P ID", 25),
            ("name", "Name", 80),
            ("price", "Price", 40),
            ("qty", "Qty", 40),
            ("disc", "Disc", 40)
        ]

        self.cart_table = iu.construct_scrollable_table(cart_frame, table)
        self.cart_table.pack(fill=BOTH,expand=1)
        self.cart_table.bind("<ButtonRelease-1>",self.get_data_cart)

    def _win_construct_addcart(self):
        addcart_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        addcart_frame.place(x=420, y=550, width=530, height=110)

        _ = iu.add_label(addcart_frame, "Product Name", (5, 5))
        _ = iu.add_entry(addcart_frame, "", self.var_pname, (-95, 35))

        _ = iu.add_label(addcart_frame, "Price/Qty", (280, 5))
        _ = iu.add_entry(addcart_frame, "", self.var_price, (180, 35), w=120)

        _ = iu.add_label(addcart_frame, "Qty", (190, 5))
        _ = iu.add_entry(addcart_frame, "", self.var_qty, (90, 35), w=80)

        _ = iu.add_label(addcart_frame, "Discount (%)", (410, 5))
        _ = iu.add_entry(addcart_frame, "", self.var_discount, (310, 35), w=100)

        self.lbl_instock = iu.add_label(addcart_frame, "In Stock", (5, 70))

        _ = iu.add_button(addcart_frame, "Clear", self.clear_cart,
                          "lightgray", (180, 70), (150, 30))
        _ = iu.add_button(addcart_frame, "Add | Update", self.add_update_cart,
                          "orange", (340, 70), (180, 30))

    def _win_construct_billing(self):
        bill_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        bill_frame.place(x=953, y=110, width=400, height=410)

        _ = Label(bill_frame, text="Customer Bill Area", 
                  font=("goudy old style", 20, "bold"), 
                  bg="#262626", fg="white").pack(side=TOP, fill=X)

        scrolly = Scrollbar(bill_frame, orient=VERTICAL)
        scrolly.pack(side=RIGHT, fill=Y)

        self.txt_bill_area = Text(bill_frame, yscrollcommand=scrolly.set)
        self.txt_bill_area.pack(fill=BOTH, expand=1)
        scrolly.config(command=self.txt_bill_area.yview)

        bill_menu_frame = Frame(self.root, bd=2, relief=RIDGE, bg="white")
        bill_menu_frame.place(x=953, y=520, width=400, height=140)

        self.lbl_amnt = iu.add_label(bill_menu_frame, "Bill Amount\n[0]", (2, 5),
                                     (120, 70), "#3f51b5", "white")

        _ = iu.add_label(bill_menu_frame, f"Total Disc.",
                         (124, 5))
        _ = iu.add_entry(bill_menu_frame, "", self.var_total_discount, (124, 40), xo=0, w=100)

        self.lbl_net_pay = iu.add_label(bill_menu_frame, "Net Pay\n[0]", (246, 5),
                                        (160, 70), "#607d8b", "white")

        _ = iu.add_button(bill_menu_frame, "Print", self.print_bill, "lightgreen", (2, 80), (120, 50))
        _ = iu.add_button(bill_menu_frame, "Clear All", self.clear_all, "gray", (124, 80), (120, 50))
        _ = iu.add_button(bill_menu_frame, "Generate Bill", self.generate_bill, "#009688", (246, 80), (160, 50))

    def get_input(self,num):
        if num == "C":
            self.clear_cal()
            return

        if num == "=":
            self.perform_cal()
            return

        xnum = self.var_cal_input.get() + str(num)
        self.var_cal_input.set(xnum)

    def clear_cal(self):
        self.var_cal_input.set('')

    def perform_cal(self):
        state = self.var_cal_input.get()
        self.var_cal_input.set(eval(state))

    def show(self):
        con = dbmanager.connection_get()
        cur = con.cursor()


        try:
            cur.execute("select pid,name,price,qty,status from product where status='Active'")
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        self.product_table.delete(*self.product_table.get_children())

        for row in rows:
            self.product_table.insert('', END, values=row)

    def search(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        if self.var_search.get() == "":
            messagebox.showerror("Error", "Search input is required", parent=self.root)
            return

        rows = None
        try:
            cur.execute("select pid,name,price,qty,status from product where name LIKE '%"+self.var_search.get()+"%'")
            rows = cur.fetchall()
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        if len(rows) == 0:
            messagebox.showerror("Error", "No record found", parent=self.root)
            return

        self.product_table.delete(*self.product_table.get_children())
        for row in rows:
            self.product_table.insert('', END, values=row)

    def get_data(self,ev):
        f = self.product_table.focus()
        content = (self.product_table.item(f))
        row = content['values']

        if not row:
            return

        self.var_pid.set(row[0])
        self.var_pname.set(row[1])
        self.var_price.set(row[2])
        self.lbl_instock.config(text=f"In Stock [{str(row[3])}]")
        self.var_stock.set(row[3])
        self.var_qty.set('1')
        self.var_discount.set(f"{DEFAULT_DISCOUNT}")
    
    def get_data_cart(self,ev):
        f = self.cart_table.focus()
        content = (self.cart_table.item(f))
        row = content['values']

        if not row:
            return

        self.var_pid.set(row[0])
        self.var_pname.set(row[1])
        self.var_price.set(row[2])
        self.var_qty.set(row[3])
        self.lbl_instock.config(text=f"In Stock [{str(row[5])}]")
        self.var_discount.set(row[4])
        
        self.var_stock.set(row[5])

    def add_update_cart(self):
        if self.var_pid.get() == "":
            messagebox.showerror("Error", "Please select product from the list", parent=self.root)
            return

        if self.var_qty.get() == "":
            messagebox.showerror("Error", "Quantity is required", parent=self.root)
            return

        if int(self.var_qty.get()) > int(self.var_stock.get()):
            messagebox.showerror("Error", "Invalid Quantity", parent=self.root)
            return
        
        if int(self.var_discount.get()) < 0:
            messagebox.showerror("Error", "Invalid discount", parent=self.root)
            return

        price_cal = self.var_price.get()
        cart_data = [self.var_pid.get(), self.var_pname.get(), price_cal, 
                   self.var_qty.get(), self.var_discount.get(), self.var_stock.get()]

        present = False
        for i, row in enumerate(self.cart_list):
            if self.var_pid.get() == row[0]:
                present = True
                present_at = i
                break

        if present:
            if messagebox.askyesno("Confirm","Product already present\nDo you want to Update|Remove from the Cart List", parent=self.root):
                if self.var_qty.get() == "0":
                    self.cart_list.pop(present_at)
                else:
                    self.cart_list[present_at][1] = self.var_pname.get()
                    self.cart_list[present_at][2] = self.var_price.get()
                    self.cart_list[present_at][3] = self.var_qty.get()
                    self.cart_list[present_at][4] = self.var_discount.get()
        else:
            self.cart_list.append(cart_data)

        self.show_cart()
        self.bill_update()

    def bill_update(self):
        self.bill_amnt, self.discount, self.net_pay = iu.calculate_totals(self.cart_list, int(self.var_total_discount.get()))

        self.lbl_amnt.config(text=f"Bill Amnt\n{str(self.bill_amnt)}")
        self.lbl_net_pay.config(text=f"Net Pay\n{str(self.net_pay)}")
        self.cart_title.config(text=f"Cart - Total Products: [{str(len(self.cart_list))}]")

    def show_cart(self):
        self.cart_table.delete(*self.cart_table.get_children())
        for row in self.cart_list:
            self.cart_table.insert('',END,values=row)

    def generate_bill(self):
        if self.var_cname.get() == "" or self.var_contact.get() == "":
            messagebox.showerror("Error",f"Customer Details are required",parent=self.root)
            return

        if len(self.cart_list) == 0:
            messagebox.showerror("Error",f"Please Add product to the Cart!!!",parent=self.root)
            return

        self.bill_top()
        self.bill_middle()
        self.bill_bottom()

        try:
            with open(f'{BILL_DIR}/{str(self.invoice)}.txt','w') as fp:
                fp.write(self.txt_bill_area.get('1.0',END))
        except Exception as ex:
            messagebox.showerror("Error",f"Error due to : {str(ex)}")
            return

        messagebox.showinfo("Saved","Bill has been generated",parent=self.root)
        self.chk_print=1

    def bill_top(self):
        self.invoice = int(time.strftime("%H%M%S")) + int(time.strftime("%d%m%Y"))
        bill_top_temp = f'''
\t\t{BUSINESS_NAME}
\t Phone No. {BUSINESS_PHONE}, {BUSINESS_ADDR}
{str("="*46)}
 Customer Name: {self.var_cname.get()}
 Ph. no. : {self.var_contact.get()}
 Bill No. {str(self.invoice)}\t\t\tDate: {str(time.strftime("%d/%m/%Y"))}
{str("="*46)}
 Product Name\t\t\tQTY\tDisc%\tPrice
{str("="*46)}
'''
        self.txt_bill_area.delete('1.0', END)
        self.txt_bill_area.insert('1.0', bill_top_temp)

    def bill_bottom(self):
        bill_bottom_temp = f'''
{str("="*46)}
 Bill Amount\t\t\t\t\tRs.{round(self.bill_amnt, 2)}
 Total Discount\t\t\t\t{self.var_total_discount.get()}\tRs.{round(self.discount, 2)}
 Net Pay\t\t\t\t\tRs.{round(self.net_pay, 2)}
{str("="*46)}\n
'''
        self.txt_bill_area.insert(END, bill_bottom_temp)

    def bill_middle(self):
        con = dbmanager.connection_get()
        cur = con.cursor()

        try:
            with con:
                for pid, name, price, qty, disc, stock in self.cart_list:
                    new_stock_qty = int(stock) - int(qty)

                    status = "Inactive" if int(new_stock_qty) == int(stock) else "Active"

                    price = str(float(price) * int(qty) * (1 - int(disc) / 100))

                    self.txt_bill_area.insert(END, f"\n {name}\t\t\t{qty}\t{disc}\tRs.{price}")

                    cur.execute("update product set qty=?,status=? where pid=?",(
                                new_stock_qty,
                                status,
                                pid))
        except sqlite3.Error as e:
            messagebox.showerror("Sqlite error", e, parent=self.root)
            return

        self.show()

    def clear_cart(self):
        self.var_pid.set("")
        self.var_pname.set("")
        self.var_price.set("")
        self.var_qty.set("")
        self.var_discount.set("")
        self.lbl_instock.config(text=f"In Stock")
        self.var_stock.set("")

    def clear_all(self):
        del self.cart_list[:]
        self.clear_cart()
        self.show()
        self.show_cart()
        self.var_cname.set("")
        self.var_contact.set("")
        self.chk_print = 0
        self.txt_bill_area.delete('1.0', END)
        self.cart_title.config(text=f"Cart \t Total Products: [0]")
        self.var_search.set("")
        self.var_total_discount.set(f"{DEFAULT_TOTAL_DISCOUNT}")

    def print_bill(self):
        if self.chk_print != 1:
            messagebox.showinfo("Print", "Please generate bill to print the receipt", parent=self.root)
            return

        messagebox.showinfo("Print", "Please wait while printing", parent=self.root)

        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w") as f:
            f.write(self.txt_bill_area.get("1.0", END))
            iu.open_file(f.name)

if __name__ == "__main__":
    root = Tk()
    obj = billClass(root)
    root.mainloop()
