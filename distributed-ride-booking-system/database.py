import sqlite3
import os
import hashlib
import secrets
from datetime import datetime

class Database:
    def __init__(self):
        self.init_db()
    
    def init_db(self):
        DB_PATH = os.path.join(os.path.dirname(__file__), 'ride_system.db')
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Users table
        c.execute('''CREATE TABLE IF NOT EXISTS users
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                     username TEXT UNIQUE NOT NULL,
                     password_hash TEXT NOT NULL,
                     email TEXT UNIQUE NOT NULL,
                     role TEXT NOT NULL CHECK(role IN ('user', 'driver', 'admin')),
                     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
        
        # Rides table for persistence
        c.execute('''CREATE TABLE IF NOT EXISTS rides
                    (id TEXT PRIMARY KEY,
                     user_id INTEGER,
                     driver_id INTEGER,
                     status TEXT NOT NULL,
                     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                     accepted_at TIMESTAMP,
                     completed_at TIMESTAMP,
                     FOREIGN KEY(user_id) REFERENCES users(id),
                     FOREIGN KEY(driver_id) REFERENCES users(id))''')
        
        # Insert default admin if not exists
        c.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if c.fetchone()[0] == 0:
            admin_hash = hashlib.sha256('123'.encode()).hexdigest()
            c.execute("INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
                     ('admin', admin_hash, 'admin@rides.com', 'admin'))
        
        conn.commit()
        conn.close()
    
    def create_user(self, username, password, email, role):
        DB_PATH = os.path.join(os.path.dirname(__file__), 'ride_system.db')
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        try:
            c.execute("INSERT INTO users (username, password_hash, email, role) VALUES (?, ?, ?, ?)",
                     (username, password_hash, email, role))
            conn.commit()
            user_id = c.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def authenticate_user(self, username, password):
        DB_PATH = os.path.join(os.path.dirname(__file__), 'ride_system.db')
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        c.execute("SELECT id, username, role FROM users WHERE username=? AND password_hash=?", 
                 (username, password_hash))
        user = c.fetchone()
        conn.close()
        
        if user:
            return {'id': user[0], 'username': user[1], 'role': user[2]}
        return None
    
    def get_user_by_id(self, user_id):
        DB_PATH = os.path.join(os.path.dirname(__file__), 'ride_system.db')
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, email, role FROM users WHERE id=?", (user_id,))
        user = c.fetchone()
        conn.close()
        
        if user:
            return {'id': user[0], 'username': user[1], 'email': user[2], 'role': user[3]}
        return None

# Global database instance
db = Database()