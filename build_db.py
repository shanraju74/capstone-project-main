# build_db.py - To use schema.sql and build the care.db under data folder which is under root folder.
import os
import sqlite3

DB_PATH = os.path.join("data", "care.db")

def build_database():
    print("Initializing database tables from schema.sql...")
    os.makedirs("data", exist_ok=True)
    
    if not os.path.exists("schema.sql"):
        print("Error: schema.sql not found!")
        return
        
    with open("schema.sql", "r", encoding="utf-8") as f:
        sql_script = f.read()
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.executescript(sql_script)
        conn.commit()
        print("Database schemas compiled successfully in data/care.db.")
    except Exception as e:
        print(f"Database compilation failed: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    build_database()
