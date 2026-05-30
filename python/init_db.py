import sqlite3
import os

# Resolve paths relative to this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "upchar_setu.db")

def initialize_database():
    # Connect to SQLite Database (It will create the file if it doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. Create Hospitals Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS hospitals (
            hospital_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            x REAL NOT NULL,
            y REAL NOT NULL,
            total_beds INTEGER NOT NULL
        )
    ''')

    # 2. Insert Mock Hospital Data (Clear old data first to avoid duplicates)
    cursor.execute("DELETE FROM hospitals")
    
    mock_hospitals = [
        (1, "AIIMS Delhi", 10.0, 12.0, 500),
        (2, "Safdarjung Hospital", 11.0, 11.5, 400),
        (3, "Noida CHC", 25.0, 18.0, 150)
    ]
    
    cursor.executemany('''
        INSERT INTO hospitals (hospital_id, name, x, y, total_beds)
        VALUES (?, ?, ?, ?, ?)
    ''', mock_hospitals)

    # Commit changes and close connection
    conn.commit()
    conn.close()
    print(f"🎯 Success! Database initialized and saved at: {db_path}")

if __name__ == "__main__":
    initialize_database()