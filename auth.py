import bcrypt
import sqlite3

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def register_user(username, email, password):
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if cursor.fetchone():
            conn.close()
            return False, "Username or email already exists"
        
        # Hash password and insert user
        password_hash = hash_password(password)
        cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                      (username, email, password_hash))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return True, {"id": user_id, "username": username, "email": email}
    except Exception as e:
        return False, str(e)

def login_user(username, password):
    try:
        conn = sqlite3.connect('vidyanti.db')
        cursor = conn.cursor()
        
        # Fetch user by username
        cursor.execute("SELECT id, username, email, password_hash FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password(password, user[3]):
            return True, {"id": user[0], "username": user[1], "email": user[2]}
        return False, "Invalid username or password"
    except Exception as e:
        return False, str(e)
