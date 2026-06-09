import sqlite3
import os

DB_NAME = "patients.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    # Patients Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            phone TEXT NOT NULL,
            city TEXT,
            caregiver_email TEXT,
            conditions TEXT
        )
    ''')
    # Vitals Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS vitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            temperature REAL NOT NULL,
            pulse INTEGER NOT NULL,
            blood_pressure TEXT NOT NULL,
            blood_sugar REAL,
            record_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (id)
        )
    ''')
    # Add blood_sugar column if it doesn't exist (for existing databases)
    try:
        c.execute("ALTER TABLE vitals ADD COLUMN blood_sugar REAL")
    except sqlite3.OperationalError:
        pass  # Column already exists
    conn.commit()
    conn.close()

def add_patient(name, age, phone, city, caregiver_email, conditions):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO patients (name, age, phone, city, caregiver_email, conditions)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, age, phone, city, caregiver_email, conditions))
    conn.commit()
    patient_id = c.lastrowid
    conn.close()
    return patient_id

def get_all_patients():
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT * FROM patients ORDER BY id DESC')
    rows = c.fetchall()
    conn.close()
    return rows

def add_vitals(patient_id, temperature, pulse, blood_pressure, blood_sugar=None):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO vitals (patient_id, temperature, pulse, blood_pressure, blood_sugar)
        VALUES (?, ?, ?, ?, ?)
    ''', (patient_id, temperature, pulse, blood_pressure, blood_sugar))
    conn.commit()
    conn.close()

def get_vitals(patient_id, limit=7):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        SELECT temperature, pulse, blood_pressure, blood_sugar, record_date 
        FROM vitals 
        WHERE patient_id = ? 
        ORDER BY record_date DESC LIMIT ?
    ''', (patient_id, limit))
    rows = c.fetchall()
    conn.close()
    return rows

