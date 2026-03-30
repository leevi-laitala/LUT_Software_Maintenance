import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
import imsutil as iu

import unittest

class TestAddLabel(unittest.TestCase):
    def test_empty_label(self):
        root = tk.Tk()
        root.withdraw() # No GUI
        result = iu.add_label(root, "", (0, 0))
        root.destroy()

        self.assertIsNone(result)
    
    def test_valid_label(self):
        root = tk.Tk()
        root.withdraw() # No GUI
        result = iu.add_label(root, "hello", (0, 0))
        root.destroy()

        self.assertIsNotNone(result)

class TestSearchWhitelist(unittest.TestCase):
    def test_valid_uppercase_entry_lowercase_whitelist(self):
        column = "Product id"
        valid_columns = {"name", "product id", "category"}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertTrue(result)

    def test_invalid_uppercase_entry_lowercase_whitelist(self):
        column = "Employee id"
        valid_columns = {"name", "product id", "category"}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertFalse(result)

    def test_valid_uppercase_whitelist_lowercase_entry(self):
        column = "name"
        valid_columns = {"Category", "Name", "Product id"}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertTrue(result)

    def test_invalid_uppercase_whitelist_lowercase_entry(self):
        column = "quantity"
        valid_columns = {"Category", "Name", "Employee id"}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertFalse(result)

    def test_invalid_whitelist(self):
        column = "name"
        valid_columns = {}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertFalse(result)

    def test_invalid_whitelist(self):
        column = ""
        valid_columns = {"name", "product id"}
        result = iu.is_valid_search_column(column, valid_columns)

        self.assertFalse(result)

class TestCalculateTotals(unittest.TestCase):
    def test_valid_cart(self):
        cart = [
            #X, X, Price, Qty, Disc, X
            [0, 0, 100,   2,   0,    0], # + 200
            [0, 0, 100,   1,   50,   0], # + 50     + 50% disc
            [0, 0, 23,    1,   3,    0], # + 22,31  + 3% disc
        ]
        total_discount = 0               # x 0% = 272,31

        stotal, sdiscount, snetpay = 272.31, total_discount, 272.31

        wtotal, wdiscount, wnetpay = iu.calculate_totals(cart, total_discount)

        self.assertEqual(stotal, wtotal)
        self.assertEqual(sdiscount, wdiscount)
        self.assertEqual(snetpay, wnetpay)

    def test_free_item_valid_cart(self):
        cart = [
            #X, X, Price, Qty, Disc, X
            [0, 0, 100,   2,   100,  0], # + 0
            [0, 0, 100,   1,   50,   0], # + 50
            [0, 0, 23,    1,   3,    0], # + 22,31
        ]
        total_discount = 0               # x 0% = 72,31

        stotal, sdiscount, snetpay = 72.31, 0, 72.31

        wtotal, wdiscount, wnetpay = iu.calculate_totals(cart, total_discount)

        self.assertEqual(stotal, wtotal)
        self.assertEqual(sdiscount, wdiscount)
        self.assertEqual(snetpay, wnetpay)

    def test_total_discount(self):
        cart = [
            #X, X, Price, Qty, Disc, X
            [0, 0, 100,   2,   100,  0], # + 0
            [0, 0, 100,   1,   50,   0], # + 50
            [0, 0, 23,    1,   3,    0], # + 22,31 = 72,31
        ]
        total_discount = 50               # x 50% = 36,155

        stotal, sdiscount, snetpay = 72.31, 36.16, 36.16

        wtotal, wdiscount, wnetpay = iu.calculate_totals(cart, total_discount)

        self.assertEqual(stotal, wtotal)
        self.assertEqual(sdiscount, wdiscount)
        self.assertEqual(snetpay, wnetpay)

    def test_empty_cart(self):
        cart = []
        total_discount = 0

        stotal, sdiscount, snetpay = 0, 0, 0

        wtotal, wdiscount, wnetpay = iu.calculate_totals(cart, total_discount)

        self.assertEqual(stotal, wtotal)
        self.assertEqual(sdiscount, wdiscount)
        self.assertEqual(snetpay, wnetpay)

if __name__ == "__main__":
    unittest.main()

