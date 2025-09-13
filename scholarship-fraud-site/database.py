import sqlite3

def create_db():
    conn = sqlite3.connect("scholarship.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS applications
                 (id INTEGER PRIMARY KEY, name TEXT, aadhaar TEXT, income TEXT, marks TEXT, status TEXT)''')
    conn.commit()
    conn.close()
