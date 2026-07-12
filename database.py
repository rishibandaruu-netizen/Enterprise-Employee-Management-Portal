import sqlite3

conn = sqlite3.connect("employees.db")

cursor = conn.cursor()

# ---------------- EMPLOYEES TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(

id INTEGER PRIMARY KEY AUTOINCREMENT,

employee_id TEXT UNIQUE,

name TEXT NOT NULL,

email TEXT UNIQUE,

phone TEXT,

department TEXT,

designation TEXT,

salary REAL,

gender TEXT,

dob TEXT,

joining_date TEXT,

address TEXT,

manager TEXT,

status TEXT,

photo TEXT

)
""")

# ---------------- DEPARTMENTS TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS departments(

id INTEGER PRIMARY KEY AUTOINCREMENT,

department_name TEXT UNIQUE NOT NULL,

manager TEXT,

location TEXT

)
""")
# ---------------- ATTENDANCE TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance(

id INTEGER PRIMARY KEY AUTOINCREMENT,

employee_id TEXT,

employee_name TEXT,

department TEXT,

date TEXT,

status TEXT

)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS payroll(

id INTEGER PRIMARY KEY AUTOINCREMENT,

employee_id TEXT,

employee_name TEXT,

department TEXT,

basic_salary REAL,

bonus REAL,

deduction REAL,

net_salary REAL,

pay_month TEXT

)
""")
# ---------------- LEAVE TABLE ----------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS leaves(

id INTEGER PRIMARY KEY AUTOINCREMENT,

employee_id TEXT,

employee_name TEXT,

leave_type TEXT,

from_date TEXT,

to_date TEXT,

reason TEXT,

status TEXT

)
""")
conn.commit()
conn.close()

print("Database Created Successfully")