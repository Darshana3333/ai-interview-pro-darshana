import sqlite3
import os

db_path = "c:/Users/DARSHANA N.A/OneDrive/Desktop/project-internship/backend/interview.db"

if os.path.exists(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. Check users table
        cursor.execute("PRAGMA table_info(users)")
        columns_users = [column[1] for column in cursor.fetchall()]
        
        if "verification_expires_at" not in columns_users:
            print("Adding verification_expires_at column to users...")
            cursor.execute("ALTER TABLE users ADD COLUMN verification_expires_at DATETIME")
            conn.commit()
            print("Column added successfully.")
            
        # 2. Check session_responses table
        cursor.execute("PRAGMA table_info(session_responses)")
        columns_resp = [column[1] for column in cursor.fetchall()]
        
        needed_columns = {
            "detailed_feedback_json": "TEXT",
            "correct_solution": "TEXT",
            "improvement": "TEXT",
            "created_at": "DATETIME"
        }
        
        for col, col_type in needed_columns.items():
            if col not in columns_resp:
                print(f"Adding {col} column to session_responses...")
                cursor.execute(f"ALTER TABLE session_responses ADD COLUMN {col} {col_type}")
                conn.commit()
                print(f"Column {col} added successfully.")
        
        conn.close()
        print("Database migration completed.")
    except Exception as e:
        print(f"Error updating database: {e}")
else:
    print("Database file not found. It will be created with correct schema on next run.")
