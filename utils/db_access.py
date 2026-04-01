import pyodbc
import os

ACCESS_FOLDER = "data_access/access_files"

def list_access_files():
    if not os.path.exists(ACCESS_FOLDER):
        return []

    return [
        f for f in os.listdir(ACCESS_FOLDER)
        if f.lower().endswith((".mdb", ".accdb"))
    ]


def get_access_connection(file_name):
    db_path = os.path.join(ACCESS_FOLDER, file_name)

    conn_str = (
        r"DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};"
        rf"DBQ={db_path};"
    )

    return pyodbc.connect(conn_str)


def list_access_tables(conn):
    cursor = conn.cursor()
    tables = [
        row.table_name
        for row in cursor.tables(tableType="TABLE")
    ]
    cursor.close()
    return tables
