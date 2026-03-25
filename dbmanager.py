import sqlite3
from config import DB_PATH

g_connection: sqlite3.Connection = None

def connection_get() -> sqlite3.Connection:
    global g_connection

    if g_connection is None:
        g_connection = sqlite3.connect(DB_PATH)
        #g_connection.row_factory = sqlite3.Row

    return g_connection

def connection_close():
    global g_connection

    if g_connection:
        g_connection.close()
        g_connection = None

