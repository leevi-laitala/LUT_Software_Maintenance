import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import pytest
import tempfile
import tkinter as tk

import dbmanager
from create_db import create_db

from supplier import supplierClass
from category import categoryClass

from unittest.mock import patch, MagicMock

# Mock version of tkinter's StringVar
class MockStringVar:
    def __init__(self, value: str = ""):
        self._value = value

    def get(self):
        return self._value
    
    def set(self, value: str):
        self._value = value

#cur.execute("insert into supplier(invoice,name,contact,desc) values(?,?,?,?)", (
#            self.var_sup_invoice.get(),
#            self.var_name.get(),
#            self.var_contact.get(),
#            self.txt_desc.get('1.0', END)))

@pytest.fixture
def db_setup():
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmp.close()

    dbmanager.g_connection = sqlite3.connect(tmp.name)
    create_db(tmp.name) # Create tables to db

    root = tk.Tk()
    root.withdraw() # No GUI

    yield root, dbmanager.g_connection

    dbmanager.connection_close()
    root.destroy()
    os.unlink(tmp.name)

def test_supplier_add_record(db_setup):
    root, con = db_setup

    supplier = supplierClass(root)

    invoice_no = "1"
    name = "Bike world ltd."
    contact = "044 12 34567"

    supplier.var_sup_invoice = MockStringVar(invoice_no)
    supplier.var_name = MockStringVar(name)
    supplier.var_contact = MockStringVar(contact)
    supplier.txt_desc.delete("1.0", tk.END)
    supplier.txt_desc.insert("1.0", "Test supplier")

    # Override tkinter messagebox implementation to a mock object
    with patch("supplier.messagebox") as mock_messagebox:
        supplier.add()
        mock_messagebox.showinfo.assert_called_once()

    cur = con.cursor()
    cur.execute("SELECT * FROM supplier WHERE invoice=?", (invoice_no,))
    row = cur.fetchone()

    assert row is not None
    assert row[1] == name
    assert row[2] == contact

def test_supplier_reject_duplicate_add(db_setup):
    root, con = db_setup

    con.execute("INSERT INTO supplier VALUES (1, 'Bike world ltd.', '044 12 34567', 'Test supplier')")

    supplier = supplierClass(root)

    invoice_no = "1"
    name = "Handlebars inc."
    contact = "044 76 54321"

    supplier.var_sup_invoice = MockStringVar(invoice_no)
    supplier.var_name = MockStringVar(name)
    supplier.var_contact = MockStringVar(contact)
    supplier.txt_desc.delete("1.0", tk.END)
    supplier.txt_desc.insert("1.0", "Test supplier")

    with patch("supplier.messagebox") as mock_messagebox:
        supplier.add()
        mock_messagebox.showerror.assert_called_once()

    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM supplier WHERE invoice=?", (invoice_no,))

    assert cur.fetchone()[0] == 1

def test_category_invalid_entry_add(db_setup):
    root, con = db_setup

    category = categoryClass(root)

    category.var_name = MockStringVar() # Empty string

    with patch("category.messagebox") as mock_messagebox:
        category.add()
        mock_messagebox.showerror.assert_called_once()

    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM category")

    assert cur.fetchone()[0] == 0 # Check for no entries

def test_category_valid_entry_delete_user_cancel(db_setup):
    root, con = db_setup

    con.execute("INSERT INTO category VALUES (1, 'test category')")

    category = categoryClass(root)
    category.var_cat_id = MockStringVar("1")

    with patch("category.messagebox") as mock_messagebox:
        mock_messagebox.askyesno.return_value = False # User cancels deletion
        category.delete()

    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM category")

    assert cur.fetchone()[0] == 1 # Entry was not deleted, should still exist


def test_category_valid_entry_delete_user_accept(db_setup):
    root, con = db_setup

    con.execute("INSERT INTO category VALUES (1, 'test category')")

    category = categoryClass(root)
    category.var_cat_id = MockStringVar("1")

    with patch("category.messagebox") as mock_messagebox:
        mock_messagebox.askyesno.return_value = True # User accepts deletion
        category.delete()
        mock_messagebox.showinfo.assert_called_once()

    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM category")

    assert cur.fetchone()[0] == 0 # Entry was deleted

