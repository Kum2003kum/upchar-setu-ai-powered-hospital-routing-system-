import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "upchar_setu.db")

if not os.path.exists(db_path):
    print(f"❌ Error: Database file missing at {db_path}")
    exit(1)

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("Updating hospital coordinates in upchar_setu.db...")

# Correct Delhi-NCR Coordinates:
# AIIMS Delhi: Lat 28.5672, Lng 77.2100
# Safdarjung: Lat 28.5665, Lng 77.2066
# Noida CHC: Lat 28.5700, Lng 77.3200

try:
    # Update AIIMS Delhi (ID: 1)
    cursor.execute("UPDATE hospitals SET x = 28.5672, y = 77.2100 WHERE hospital_id = 1;")
    
    # Update Safdarjung Hospital (ID: 2)
    cursor.execute("UPDATE hospitals SET x = 28.5665, y = 77.2066 WHERE hospital_id = 2;")
    
    # Update Noida CHC (ID: 3)
    cursor.execute("UPDATE hospitals SET x = 28.5700, y = 77.3200 WHERE hospital_id = 3;")
    
    conn.commit()
    print("✅ Success! Database coordinates updated perfectly to Delhi-NCR region.")
    
    # Verify the update
    cursor.execute("SELECT hospital_id, name, x, y FROM hospitals;")
    rows = cursor.fetchall()
    print("\n--- Current Live DB Records ---")
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Lat (x): {row[2]} | Lng (y): {row[3]}")

except Exception as e:
    print(f"❌ Database update failed: {e}")
finally:
    conn.close()