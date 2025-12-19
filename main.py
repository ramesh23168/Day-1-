from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from werkzeug.security import generate_password_hash

app = FastAPI()

# ---------------- DB CONNECTION ----------------
def get_db():
    return sqlite3.connect("users.db")

# ---------------- CREATE TABLE ----------------
def create_table():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------------- REQUEST MODEL ----------------
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

# ---------------- REGISTER USER ----------------
@app.post("/register")
def register_user(user: UserRegister):
    hashed_password = generate_password_hash(user.password)

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (user.name, user.email, hashed_password)
        )
        conn.commit()
        return {"message": "User registered successfully"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")
    finally:
        conn.close()

# ---------------- GET ALL USERS ----------------
@app.get("/users")
def get_users():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()
    conn.close()

    result = []
    for user in users:
        result.append({
            "id": user[0],
            "name": user[1],
            "email": user[2]
        })

    return result

# ---------------- GET USER BY ID ----------------
@app.get("/users/{user_id}")
def get_user_by_id(user_id: int):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,)
    )
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user[0],
        "name": user[1],
        "email": user[2]
    }

# ---------------- HOME ----------------
@app.get("/")
def home():
    return {"message": "FastAPI backend is running 🚀"}