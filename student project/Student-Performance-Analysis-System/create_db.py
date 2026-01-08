import sqlite3

# Connect to the SQLite database (creates database.db if not exists)
with sqlite3.connect('database.db') as conn:
    c = conn.cursor()

    # Drop existing tables if they exist
    c.execute("DROP TABLE IF EXISTS students")
    c.execute("DROP TABLE IF EXISTS stud_login")
    c.execute("DROP TABLE IF EXISTS teachers")

    # Create 'students' table
    c.execute('''
        CREATE TABLE students (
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

    # Create 'stud_login' table
    c.execute('''
        CREATE TABLE stud_login (
            id TEXT PRIMARY KEY,
            password TEXT
        )
    ''')

    # Create 'teachers' table
    c.execute('''
        CREATE TABLE teachers (
            username TEXT PRIMARY KEY,
            password TEXT NOT NULL
        )
    ''')

    # Insert sample student login
    c.execute("INSERT INTO stud_login (id, password) VALUES (?, ?)", ('S001', '1234'))

    # Insert sample teacher login
    c.execute("INSERT INTO teachers (username, password) VALUES (?, ?)", ('admin', 'admin123'))

    # Commit changes (automatically handled with 'with' block)
    print("Database has been reset and initialized successfully.")
