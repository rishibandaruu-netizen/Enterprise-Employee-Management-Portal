from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "employee_portal_secret_key"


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

    cursor.execute("SELECT COUNT(*) FROM employees")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT department) FROM employees")
    departments = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(salary) FROM employees")
    avg_salary = cursor.fetchone()[0]

    if avg_salary is None:
        avg_salary = 0

    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        departments=departments,
        avg_salary=round(avg_salary, 2)
    )


# ---------------- ADD EMPLOYEE ----------------

@app.route("/add", methods=["GET", "POST"])
def add_employee():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO employees(name,email,department,salary)
        VALUES(?,?,?,?)
        """, (name, email, department, salary))

        conn.commit()
        conn.close()

        return redirect("/employees")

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


# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True)