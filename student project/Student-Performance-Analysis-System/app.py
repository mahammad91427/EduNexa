from flask import Flask, render_template, request, redirect, session,url_for,g
import pandas as pd
import sqlite3
from flask import send_file
import os

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect("database.db", check_same_thread=False)  # ✅ FIX
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()
        
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/student/option')
def student_option_page():  # ✅ different function name
    return render_template('student_options.html')


@app.route('/student')
def student_page():
    return render_template('student_options.html')

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        student_id = request.form.get('id')

        try:
            conn = get_db()
            student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()

            if student:
                session['student'] = student_id  # Store in session
                return redirect('/student/dashboard')
            else:
                return render_template('student_login.html', error="Invalid Student ID.")

        except Exception as e:
            return f"Login failed: {e}"

    return render_template('student_login.html')
# Student Dashboard
@app.route('/student/dashboard')
def student_dashboard():
    student_id = session.get('student')
    if not student_id:
        return redirect('/student/login')

    try:
        conn = get_db()
        student_data = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()

        if not student_data:
            return render_template('student_dashboard.html', error="No data found for this Student ID.")

        # 🎯 Feedback logic
        avg = student_data['average']
        if avg >= 90:
            feedback = "Excellent! Keep it up!"
        elif avg >= 75:
            feedback = "Very Good. Aim for excellence!"
        elif avg >= 60:
            feedback = "Good. Keep improving."
        elif avg >= 40:
            feedback = "Fair. Try harder next time."
        else:
            feedback = "Needs Improvement. Don't give up!"

        return render_template('student_dashboard.html', student=student_data, feedback=feedback)

    except Exception as e:
        return f"Error retrieving student data: {e}"

@app.route('/teacher')
def teacher_page():
    return render_template('teacher_options.html')

@app.route('/teacher/register', methods=['GET', 'POST'])
def teacher_register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        try:
            conn = get_db()
            conn.execute("INSERT INTO teachers (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            return redirect('/teacher/dashboard')  # ✅ Correct path

        except sqlite3.IntegrityError:
            return render_template('teacher_register.html', error="Username already taken.")

        except Exception as e:
            return f"An error occurred: {e}"

    return render_template('teacher_register.html')



# --- Teacher Login Route ---
@app.route('/teacher/login', methods=['GET', 'POST'])
def teacher_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return render_template('teacher_login.html', error="Please fill all fields.")

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM teachers WHERE username = ? AND password = ?", (username, password))
        teacher = cursor.fetchone()
        conn.close()

        if teacher:
            print("Login successful")  # Debug line
            return redirect('/teacher/dashboard')
        else:
            return render_template('teacher_login.html', error="Invalid credentials")

    return render_template('teacher_login.html')


# --- Teacher Dashboard Route ---
@app.route('/teacher/dashboard')
def teacher_dashboard():
    return render_template('teacher_dashboard.html')
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        student_id = request.form.get('id')
        name = request.form.get('name')
        regno = request.form.get('regno')
        tamil = int(request.form.get('tamil'))
        english = int(request.form.get('english'))
        maths = int(request.form.get('maths'))
        science = int(request.form.get('science'))
        social = int(request.form.get('social'))

        total = tamil + english + maths + science + social
        average = round(total / 5, 2)

        result = "Fail" if min(tamil, english, maths, science, social) < 35 else "Pass"

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        # Add regno and total if not already added
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                name TEXT,
                regno TEXT,
                tamil INTEGER,
                english INTEGER,
                maths INTEGER,
                science INTEGER,
                social INTEGER,
                total INTEGER,
                average REAL,
                result TEXT
            )
        ''')

        cursor.execute('''
            INSERT INTO students (id, name, regno, tamil, english, maths, science, social, total, average, result)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (student_id, name, regno, tamil, english, maths, science, social, total, average, result))

        conn.commit()
        conn.close()
        return redirect(url_for('all_students'))

    return render_template('add.html')


# Show all students
@app.route('/all', methods=['GET', 'POST'])
def all_students():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        if student_id:
            cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        else:
            cursor.execute("SELECT * FROM students")
    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()
    conn.close()
    return render_template('all.html', students=students)



# ---------- Edit Student ----------
@app.route('/edit/<id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        student_id = request.form['id']
        name = request.form['name']
        regno = request.form['regno']
        tamil = int(request.form['tamil'])
        english = int(request.form['english'])
        maths = int(request.form['maths'])
        science = int(request.form['science'])
        social = int(request.form['social'])

        cursor.execute("""
            UPDATE students
            SET id=?, name=?, regno=?, tamil=?, english=?, maths=?, science=?, social=?
            WHERE id=?
        """, (id, name, regno, tamil, english, maths, science, social, id))

        conn.commit()
        conn.close()
        return redirect('/all')
    else:
        cursor.execute("SELECT * FROM students WHERE id=?", (id,))
        student = cursor.fetchone()
        conn.close()
        return render_template('edit.html', student=student)


# ---------- Delete Student ----------
@app.route('/delete/<id>')
def delete_student(id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    return redirect('/all')
@app.route('/bar-chart')
def bar_chart():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Get sum of each subject across all students
    cursor.execute('''
        SELECT 
            SUM(tamil), 
            SUM(english), 
            SUM(maths), 
            SUM(science), 
            SUM(social) 
        FROM students
    ''')
    data = cursor.fetchone()
    conn.close()

    subjects = ['Tamil', 'English', 'Maths', 'Science', 'Social']
    subject_totals = list(data)

    return render_template('bar_chart.html', subjects=subjects, totals=subject_totals)


@app.route('/download-excel')
def download_excel():
    # Connect to the database
    conn = sqlite3.connect('database.db')
    query = "SELECT * FROM students"
    df = pd.read_sql_query(query, conn)
    conn.close()

    # Save to Excel
    file_path = "students_data.xlsx"
    df.to_excel(file_path, index=False, engine='openpyxl')

    # Send file to user
    return send_file(
        file_path,
        as_attachment=True,
        download_name='All_Student_Records.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
if __name__ == '__main__':
    app.run(debug=True)
