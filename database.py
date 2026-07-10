import sqlite3

conn = sqlite3.connect("employees.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,

    email TEXT UNIQUE NOT NULL,

    department TEXT NOT NULL,

    salary INTEGER NOT NULL

)
""")

conn.commit()

conn.close()

print("Database Created Successfully")