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

class MockTable:
    def __init__(self, isfocused: bool = False):
        self._isfocused = isfocused
        pass

    def focus(self) -> str:
        return "I001" if self._isfocused else ""

    def item(self, row: str) -> dict:
        if row == "":
            return {"values": []}

        #                  id   name       contact  desc
        return {"values": ["1", "company", "12345", "sells good products"]}

# Mock version of tkinter's StringVar
class MockStringVar:
    def __init__(self, value: str = ""):
        self._value = value

    def get(self):
        return self._value
    
    def set(self, value: str):
        self._value = value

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

def test_supplier_invalid_table_update(db_setup):
    root, con = db_setup

    supplier = supplierClass(root)

    supplier.var_sup_invoice = MockStringVar("")
    supplier.var_name = MockStringVar("")
    supplier.var_contact = MockStringVar("")
    supplier.txt_desc.delete("1.0", tk.END)
    supplier.txt_desc.insert("1.0", "")

    supplier.SupplierTable = MockTable()

    supplier.get_data(None) # Should not raise exception

def test_category_invalid_table_update(db_setup):
    root, con = db_setup

    category = categoryClass(root)

    category.var_cat_id = MockStringVar("")
    category.var_name = MockStringVar("")

    category.table = MockTable()

    category.get_data(None) # Should not raise exception


