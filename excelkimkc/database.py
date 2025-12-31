import sqlite3
import bcrypt
import os
from datetime import datetime, timedelta
import json

DB_FILE = "excel_ai_saas.db"

def init_db():
    """Initialize database with all tables"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        plan TEXT DEFAULT 'free',
        daily_usage INTEGER DEFAULT 0,
        reset_time DATETIME DEFAULT CURRENT_TIMESTAMP,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Usage logs
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usage_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Reports
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        file_name TEXT,
        data_type TEXT,
        insights TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create default admin
    cursor.execute("SELECT COUNT(*) FROM users WHERE email='admin@excelai.com'")
    if cursor.fetchone()[0] == 0:
        admin_pass = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (name, email, password, role, plan) VALUES (?, ?, ?, 'admin', 'premium')",
            ("Admin", "admin@excelai.com", admin_pass)
        )
    
    conn.commit()
    conn.close()

def create_user(name, email, password):
    """Create new user"""
    try:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed)
        )
        conn.commit()
        conn.close()
        return True
    except:
        return False

def get_user(user_id):
    """Get user by ID"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return {
            'id': user[0], 'name': user[1], 'email': user[2],
            'role': user[4], 'plan': user[5], 'daily_usage': user[6]
        }
    return None

def get_user_by_email(email):
    """Get user by email"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return {
            'id': user[0], 'name': user[1], 'email': user[2],
            'password': user[3], 'role': user[4], 'plan': user[5],
            'daily_usage': user[6]
        }
    return None

def update_usage(user_id):
    """Update user daily usage"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET daily_usage = daily_usage + 1 WHERE id=?",
        (user_id,)
    )
    conn.commit()
    conn.close()

def reset_daily_usage(user_id):
    """Reset daily usage at midnight"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET daily_usage = 0, reset_time = CURRENT_TIMESTAMP WHERE id=?",
        (user_id,)
    )
    conn.commit()
    conn.close()

def is_premium_user(user_id):
    """Check if user is premium"""
    user = get_user(user_id)
    return user and user['plan'] == 'premium'

# Admin functions
def get_all_users():
    """Get all users for admin"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, plan, daily_usage, created_at FROM users")
    users = cursor.fetchall()
    conn.close()
    return [
        {'id': u[0], 'name': u[1], 'email': u[2], 'plan': u[3], 
         'usage': u[4], 'created': u[5]} for u in users
    ]

def set_user_plan(user_id, plan):
    """Admin set user plan"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET plan=? WHERE id=?", (plan, user_id))
    conn.commit()
    conn.close()
