from io import BytesIO
import os
from werkzeug.utils import secure_filename

from flask import Flask, render_template, request, redirect, session, send_file, flash
import sqlite3
from openpyxl import Workbook

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from io import BytesIO

app = Flask(__name__)
app.secret_key = "employee_portal_secret_key"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------------- DATABASE CONNECTION ----------------

def get_connection():
    conn = sqlite3.connect("employees.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/login")


# ---------------- DASHBOARD ----------------
@app.route("/")
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    # ---------- Dashboard Cards ----------

    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM departments")
    total_departments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    present_today = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leaves WHERE status='Pending'")
    pending_leaves = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leaves WHERE status='Approved'")
    approved_leaves = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leaves WHERE status='Rejected'")
    rejected_leaves = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM payroll")
    total_payroll = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(salary) FROM employees")
    avg_salary = cursor.fetchone()[0] or 0

    # ---------- Department Pie Chart ----------

    cursor.execute("""
        SELECT department, COUNT(*)
        FROM employees
        GROUP BY department
    """)

    department_data = cursor.fetchall()

    department_labels = []
    department_counts = []

    for row in department_data:
        department_labels.append(row[0])
        department_counts.append(row[1])

    # ---------- Leave Bar Chart ----------

    cursor.execute("""
        SELECT status, COUNT(*)
        FROM leaves
        GROUP BY status
    """)

    leave_data = cursor.fetchall()

    leave_labels = []
    leave_counts = []

    for row in leave_data:
        leave_labels.append(row[0])
        leave_counts.append(row[1])

    # ---------- Attendance Doughnut Chart ----------

    cursor.execute("""
        SELECT status, COUNT(*)
        FROM attendance
        GROUP BY status
    """)

    attendance_data = cursor.fetchall()

    attendance_labels = []
    attendance_counts = []

    for row in attendance_data:
        attendance_labels.append(row[0])
        attendance_counts.append(row[1])

    conn.close()

    return render_template(
        "dashboard.html",
        total_employees=total_employees,
        total_departments=total_departments,
        present_today=present_today,
        pending_leaves=pending_leaves,
        approved_leaves=approved_leaves,
        rejected_leaves=rejected_leaves,
        total_payroll=total_payroll,
        avg_salary=round(avg_salary, 2),

        department_labels=department_labels,
        department_counts=department_counts,

        leave_labels=leave_labels,
        leave_counts=leave_counts,

        attendance_labels=attendance_labels,
        attendance_counts=attendance_counts
    )

# ---------------- ADD EMPLOYEE ----------------

@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        employee_id = request.form["employee_id"]
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        department = request.form["department"]
        designation = request.form["designation"]
        salary = request.form["salary"]
        gender = request.form["gender"]
        dob = request.form["dob"]
        joining_date = request.form["joining_date"]
        address = request.form["address"]
        manager = request.form["manager"]
        status = request.form["status"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO employees(
            employee_id,
            name,
            email,
            phone,
            department,
            designation,
            salary,
            gender,
            dob,
            joining_date,
            address,
            manager,
            status
        )
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            employee_id,
            name,
            email,
            phone,
            department,
            designation,
            salary,
            gender,
            dob,
            joining_date,
            address,
            manager,
            status
        ))

        conn.commit()
        conn.close()

        flash("Employee added successfully!", "success")
        return redirect("/employees")
    cursor.execute(
    "SELECT * FROM employees WHERE email=?",
    (email,)
    )

    existing_employee = cursor.fetchone()

    if existing_employee:
        flash("Email already exists!", "danger")
        conn.close()
        return redirect("/add")

    return render_template("add_employee.html")

# ---------------- VIEW EMPLOYEES ----------------

@app.route("/employees")
def employees():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees ORDER BY id DESC")

    employees = cursor.fetchall()

    conn.close()

    return render_template(
        "employees.html",
        employees=employees
    )


# ---------------- SEARCH ----------------

@app.route("/search")
def search():

    if "user" not in session:
        return redirect("/login")

    keyword = request.args.get("keyword", "")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM employees
    WHERE
    name LIKE ?
    OR department LIKE ?
    OR email LIKE ?
    """,
    (
        "%" + keyword + "%",
        "%" + keyword + "%",
        "%" + keyword + "%"
    ))

    employees = cursor.fetchall()

    conn.close()

    return render_template(
        "employees.html",
        employees=employees
    )


# ---------------- EDIT EMPLOYEE ----------------

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        cursor.execute("""
        UPDATE employees
        SET
        name=?,
        email=?,
        department=?,
        salary=?
        WHERE id=?
        """,
        (
            name,
            email,
            department,
            salary,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/employees")

    cursor.execute(
        "SELECT * FROM employees WHERE id=?",
        (id,)
    )

    employee = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# ---------------- DELETE EMPLOYEE ----------------

@app.route("/delete/<int:id>")
def delete_employee(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employees WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/employees")


# ================= ADD THE NEW CODE HERE =================

# ---------------- ADD DEPARTMENT ----------------

@app.route("/add_department", methods=["GET", "POST"])
def add_department():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        department_name = request.form["department_name"]
        manager = request.form["manager"]
        location = request.form["location"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO departments(
            department_name,
            manager,
            location
        )
        VALUES(?,?,?)
        """, (
            department_name,
            manager,
            location
        ))

        conn.commit()
        conn.close()

        return redirect("/departments")

    return render_template("add_department.html")


# ---------------- VIEW DEPARTMENTS ----------------

@app.route("/departments")
def departments():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM departments ORDER BY id DESC")

    departments = cursor.fetchall()

    conn.close()

    return render_template(
        "departments.html",
        departments=departments
    )
# ---------------- DELETE DEPARTMENT ----------------

@app.route("/delete_department/<int:id>")
def delete_department(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM departments WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/departments")
# ---------------- EDIT DEPARTMENT ----------------

@app.route("/edit_department/<int:id>", methods=["GET", "POST"])
def edit_department(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        department_name = request.form["department_name"]
        manager = request.form["manager"]
        location = request.form["location"]

        cursor.execute("""
        UPDATE departments
        SET
        department_name=?,
        manager=?,
        location=?
        WHERE id=?
        """,
        (
            department_name,
            manager,
            location,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/departments")

    cursor.execute(
        "SELECT * FROM departments WHERE id=?",
        (id,)
    )

    department = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_department.html",
        department=department
    )
# ---------------- MARK ATTENDANCE ----------------

@app.route("/mark_attendance", methods=["GET", "POST"])
def mark_attendance():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        employee_id = request.form["employee_id"]
        employee_name = request.form["employee_name"]
        department = request.form["department"]
        date = request.form["date"]
        status = request.form["status"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO attendance(
            employee_id,
            employee_name,
            department,
            date,
            status
        )
        VALUES(?,?,?,?,?)
        """, (
            employee_id,
            employee_name,
            department,
            date,
            status
        ))

        conn.commit()
        conn.close()

        return redirect("/attendance")

    return render_template("mark_attendance.html")
# ---------------- VIEW ATTENDANCE ----------------

@app.route("/attendance")
def attendance():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance ORDER BY id DESC")

    attendance = cursor.fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        attendance=attendance
    )
# ---------------- EDIT ATTENDANCE ----------------

@app.route("/edit_attendance/<int:id>", methods=["GET","POST"])
def edit_attendance(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method=="POST":

        employee_id=request.form["employee_id"]
        employee_name=request.form["employee_name"]
        department=request.form["department"]
        date=request.form["date"]
        status=request.form["status"]

        cursor.execute("""
        UPDATE attendance
        SET
        employee_id=?,
        employee_name=?,
        department=?,
        date=?,
        status=?
        WHERE id=?
        """,
        (
            employee_id,
            employee_name,
            department,
            date,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/attendance")

    cursor.execute(
        "SELECT * FROM attendance WHERE id=?",
        (id,)
    )

    attendance=cursor.fetchone()

    conn.close()

    return render_template(
        "edit_attendance.html",
        attendance=attendance
    )
# ---------------- DELETE ATTENDANCE ----------------

@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if "user" not in session:
        return redirect("/login")

    conn=get_connection()
    cursor=conn.cursor()

    cursor.execute(
        "DELETE FROM attendance WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/attendance")
# ---------------- APPLY LEAVE ----------------

@app.route("/apply_leave", methods=["GET","POST"])
def apply_leave():

    if "user" not in session:
        return redirect("/login")

    if request.method=="POST":

        employee_id=request.form["employee_id"]
        employee_name=request.form["employee_name"]
        leave_type=request.form["leave_type"]
        from_date=request.form["from_date"]
        to_date=request.form["to_date"]
        reason=request.form["reason"]
        status = "Pending"

        conn=get_connection()
        cursor=conn.cursor()

        cursor.execute("""
        INSERT INTO leaves(
        employee_id,
        employee_name,
        leave_type,
        from_date,
        to_date,
        reason,
        status
        )
        VALUES(?,?,?,?,?,?,?)
        """,
        (
            employee_id,
            employee_name,
            leave_type,
            from_date,
            to_date,
            reason,
            status
        ))

        conn.commit()
        conn.close()

        return redirect("/leave")

    return render_template("apply_leave.html")
# ---------------- VIEW LEAVE ----------------

@app.route("/leave")
def leave():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM leaves ORDER BY id DESC")

    leaves = cursor.fetchall()

    conn.close()

    return render_template(
        "leave.html",
        leaves=leaves
    )
# ---------------- EDIT LEAVE ----------------

@app.route("/edit_leave/<int:id>", methods=["GET", "POST"])
def edit_leave(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        employee_id = request.form["employee_id"]
        employee_name = request.form["employee_name"]
        leave_type = request.form["leave_type"]
        from_date = request.form["from_date"]
        to_date = request.form["to_date"]
        reason = request.form["reason"]
        status = request.form["status"]

        cursor.execute("""
        UPDATE leaves
        SET
        employee_id=?,
        employee_name=?,
        leave_type=?,
        from_date=?,
        to_date=?,
        reason=?,
        status=?
        WHERE id=?
        """,
        (
            employee_id,
            employee_name,
            leave_type,
            from_date,
            to_date,
            reason,
            status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/leave")

    cursor.execute(
        "SELECT * FROM leaves WHERE id=?",
        (id,)
    )

    leave = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_leave.html",
        leave=leave
    )
@app.route("/approve_leave/<int:id>")
def approve_leave(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE leaves SET status='Approved' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/leave")


@app.route("/reject_leave/<int:id>")
def reject_leave(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE leaves SET status='Rejected' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/leave")
# ---------------- DELETE LEAVE ----------------

@app.route("/delete_leave/<int:id>")
def delete_leave(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM leaves WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/leave")
# ---------------- ADD PAYROLL ----------------

@app.route("/add_payroll", methods=["GET", "POST"])
def add_payroll():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        employee_id = request.form["employee_id"]
        employee_name = request.form["employee_name"]
        department = request.form["department"]

        basic_salary = float(request.form["basic_salary"])
        bonus = float(request.form["bonus"])
        deduction = float(request.form["deduction"])

        pay_month = request.form["pay_month"]

        # Calculate Net Salary
        net_salary = basic_salary + bonus - deduction

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO payroll(
            employee_id,
            employee_name,
            department,
            basic_salary,
            bonus,
            deduction,
            net_salary,
            pay_month
        )
        VALUES(?,?,?,?,?,?,?,?)
        """,
        (
            employee_id,
            employee_name,
            department,
            basic_salary,
            bonus,
            deduction,
            net_salary,
            pay_month
        ))

        conn.commit()
        conn.close()

        return redirect("/payroll")

    return render_template("add_payroll.html")
# ---------------- VIEW PAYROLL ----------------

@app.route("/payroll")
def payroll():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM payroll ORDER BY id DESC")

    payroll = cursor.fetchall()

    conn.close()

    return render_template(
        "payroll.html",
        payroll=payroll
    )
# ---------------- EDIT PAYROLL ----------------

@app.route("/edit_payroll/<int:id>", methods=["GET", "POST"])
def edit_payroll(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        employee_id = request.form["employee_id"]
        employee_name = request.form["employee_name"]
        department = request.form["department"]

        basic_salary = float(request.form["basic_salary"])
        bonus = float(request.form["bonus"])
        deduction = float(request.form["deduction"])

        pay_month = request.form["pay_month"]

        net_salary = basic_salary + bonus - deduction

        cursor.execute("""
        UPDATE payroll
        SET
        employee_id=?,
        employee_name=?,
        department=?,
        basic_salary=?,
        bonus=?,
        deduction=?,
        net_salary=?,
        pay_month=?
        WHERE id=?
        """,
        (
            employee_id,
            employee_name,
            department,
            basic_salary,
            bonus,
            deduction,
            net_salary,
            pay_month,
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/payroll")

    cursor.execute(
        "SELECT * FROM payroll WHERE id=?",
        (id,)
    )

    payroll = cursor.fetchone()

    conn.close()

    return render_template(
        "edit_payroll.html",
        payroll=payroll
    )
# ---------------- DELETE PAYROLL ----------------

@app.route("/delete_payroll/<int:id>")
def delete_payroll(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM payroll WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/payroll")

# ---------------- REPORTS ----------------

@app.route("/reports")
def reports():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    # Total Employees
    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    # Total Departments
    cursor.execute("SELECT COUNT(*) FROM departments")
    total_departments = cursor.fetchone()[0]

    # Present Employees
    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    present_today = cursor.fetchone()[0]

    # Total Payroll
    cursor.execute("SELECT COUNT(*) FROM payroll")
    total_payroll = cursor.fetchone()[0]

    # Average Salary
    cursor.execute("SELECT AVG(salary) FROM employees")
    avg_salary = cursor.fetchone()[0]

    # Highest Salary
    cursor.execute("SELECT MAX(salary) FROM employees")
    max_salary = cursor.fetchone()[0]

    # Lowest Salary
    cursor.execute("SELECT MIN(salary) FROM employees")
    min_salary = cursor.fetchone()[0]

    conn.close()

    if avg_salary is None:
        avg_salary = 0

    if max_salary is None:
        max_salary = 0

    if min_salary is None:
        min_salary = 0

    return render_template(
        "reports.html",
        total_employees=total_employees,
        total_departments=total_departments,
        present_today=present_today,
        total_payroll=total_payroll,
        avg_salary=round(avg_salary, 2),
        max_salary=max_salary,
        min_salary=min_salary
    )

# ---------------- EXPORT EMPLOYEES TO EXCEL ----------------

@app.route("/export_excel")
def export_excel():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"

    ws.append([
        "ID",
        "Employee ID",
        "Name",
        "Email",
        "Phone",
        "Department",
        "Designation",
        "Salary",
        "Gender",
        "DOB",
        "Joining Date",
        "Address",
        "Manager",
        "Status"
    ])

    for emp in employees:
        ws.append([
            emp["id"],
            emp["employee_id"],
            emp["name"],
            emp["email"],
            emp["phone"],
            emp["department"],
            emp["designation"],
            emp["salary"],
            emp["gender"],
            emp["dob"],
            emp["joining_date"],
            emp["address"],
            emp["manager"],
            emp["status"]
        ])

    from io import BytesIO

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(
    output,
    as_attachment=True,
    download_name="employees.xlsx",
    mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

# ---------------- EXPORT EMPLOYEES TO PDF ----------------

@app.route("/export_pdf")
def export_pdf():

    if "user" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    conn.close()

    output = BytesIO()

    pdf = SimpleDocTemplate(output)

    data = [[
        "ID",
        "Employee ID",
        "Name",
        "Department",
        "Designation",
        "Salary",
        "Status"
    ]]

    for emp in employees:
        data.append([
            emp["id"],
            emp["employee_id"],
            emp["name"],
            emp["department"],
            emp["designation"],
            emp["salary"],
            emp["status"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("BOTTOMPADDING", (0,0), (-1,0), 10)
    ]))

    pdf.build([table])

    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="employees.pdf",
        mimetype="application/pdf"
    )

@app.route('/employee/<int:id>')
def employee_profile(id):

    conn = get_connection()

    employee = conn.execute(
        "SELECT * FROM employees WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    if employee is None:
        return "Employee not found"

    return render_template(
        "employee_profile.html",
        employee=employee
    )

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404



@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500

# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True)