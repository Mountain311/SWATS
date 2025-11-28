import sqlite3
import os

# Try to find the DB file. It's usually swats.db or similar in the root or instance folder.
# Based on previous context, it might be 'swats.db' or defined in config.
# I'll check the current directory.

db_path = 'swats.db'
if not os.path.exists(db_path):
    print(f"DB file {db_path} not found in current directory.")
    # Try instance/swats.db
    db_path = 'instance/swats.db'
    if not os.path.exists(db_path):
        print(f"DB file {db_path} not found.")
        exit(1)

print(f"Inspecting DB at: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print("Columns in 'users' table:")
    found_names = []
    for col in columns:
        print(col)
        found_names.append(col[1])
    
    if 'first_name' in found_names and 'last_name' in found_names:
        print("\nSUCCESS: Name columns found.")
    else:
        print("\nFAILURE: Name columns MISSING.")
        
    # Check if data is populated
    cursor.execute("SELECT username, first_name, last_name FROM users WHERE roles LIKE '%STUDENT%' LIMIT 5")
    rows = cursor.fetchall()
    print("\nSample Student Data:")
    for row in rows:
        print(row)

except Exception as e:
    print(f"Error: {e}")
finally:
    print("\nColumns in 'courses' table:")
    cursor.execute("PRAGMA table_info(courses)")
    columns = cursor.fetchall()
    for col in columns:
        print(col)

    print("\nSample Course Data:")
    cursor.execute("SELECT * FROM courses")
    rows = cursor.fetchall()
    for row in rows:
        print(row)

    conn.close()
