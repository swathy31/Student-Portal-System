from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecret"

# ---------- DB Setup ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        rollno TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        course TEXT NOT NULL,
        skills TEXT,
        city TEXT
    )
    """)
    conn.commit()
    conn.close()

# ---------- Home (Student Login Page) ----------
@app.route("/")
def home():
    return render_template("index.html")

# ---------- Register ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        rollno = request.form["rollno"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])
        course = request.form["course"]
        skills = request.form["skills"]
        city = request.form["city"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO students (name, rollno, email, password, course, skills, city) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (name, rollno, email, password, course, skills, city))
            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("home"))
        except sqlite3.IntegrityError:
            flash("Email already exists! Try another.", "danger")
        finally:
            conn.close()
    return render_template("register.html")

# ---------- Student Login ----------
@app.route("/student_login", methods=["POST"])
def student_login():
    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM students WHERE email=?", (email,))
    student = cur.fetchone()
    conn.close()

    if student and check_password_hash(student[4], password):
        flash(f"Welcome {student[1]}!", "success")
        return f"""
        <h1>Welcome, {student[1]} ({student[2]})</h1>
        <p>Email: {student[3]}</p>
        <p>Course: {student[5]}</p>
        <p>Skills: {student[6]}</p>
        <p>City: {student[7]}</p>
        <a href='/'>Logout</a>
        """
    else:
        flash("Invalid student login!", "danger")
        return redirect(url_for("home"))

# ---------- Admin Login Page ----------
@app.route("/admin")
def admin_page():
    return render_template("admin.html")

# ---------- Admin Login ----------
@app.route("/admin_login", methods=["POST"])
def admin_login():
    username = request.form["username"]
    password = request.form["password"]

    # Hardcoded admin credentials
    if username == "admin" and password == "admin123":
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT name, rollno, email, course, skills, city FROM students")
        students = cur.fetchall()
        conn.close()
        return render_template("admin_dashboard.html", students=students)
    else:
        flash("Invalid admin credentials!", "danger")
        return redirect(url_for("admin_page"))

# ---------- Run ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
