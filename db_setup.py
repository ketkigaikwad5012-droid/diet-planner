# db_setup.py (ALTER TABLE version - keeps existing data)
import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

HOST = os.getenv("DB_HOST", "localhost")
USER = os.getenv("DB_USER", "root")
PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "diet_planner")

# Connect without database to create it if needed
conn = mysql.connector.connect(host=HOST, user=USER, password=PASSWORD)
cursor = conn.cursor()
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
cursor.close()
conn.close()

# Connect to the DB
conn = mysql.connector.connect(host=HOST, user=USER, password=PASSWORD, database=DB_NAME)
cursor = conn.cursor()

# Check and add missing columns to users table
try:
    cursor.execute("ALTER TABLE users ADD COLUMN age INT AFTER email")
    print("[OK] Added age column")
except mysql.connector.Error as e:
    if "Duplicate column name" not in str(e):
        print(f"Note: {e}")

try:
    cursor.execute("ALTER TABLE users ADD COLUMN diet_type VARCHAR(50) AFTER age")
    print("[OK] Added diet_type column")
except mysql.connector.Error as e:
    if "Duplicate column name" not in str(e):
        print(f"Note: {e}")

# Update existing diet_type column to allow Vegan option
try:
    cursor.execute("ALTER TABLE users MODIFY COLUMN diet_type VARCHAR(50) DEFAULT 'Veg'")
    print("[OK] Updated diet_type column to support Vegan option")
except mysql.connector.Error as e:
    print(f"Note: {e}")

try:
    cursor.execute("ALTER TABLE users ADD COLUMN medical_history TEXT AFTER diet_type")
    print("[OK] Added medical_history column")
except mysql.connector.Error as e:
    if "Duplicate column name" not in str(e):
        print(f"Note: {e}")

# Create other tables if they don't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS meal_plan_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  date_generated DATE NOT NULL,
  weight FLOAT NOT NULL,
  height FLOAT NOT NULL,
  age INT NOT NULL,
  activity_level FLOAT NOT NULL,
  bmi FLOAT NOT NULL,
  daily_calories INT NOT NULL,
  meal_plan_json JSON,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS user_progress (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  date DATE NOT NULL,
  bmi FLOAT,
  calories INT,
  target_calories INT,
  meals_completed INT DEFAULT 0,
  meals_skipped INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  UNIQUE KEY unique_user_date (user_id, date)
)
""")

conn.commit()
cursor.close()
conn.close()
print("Database updated successfully!")