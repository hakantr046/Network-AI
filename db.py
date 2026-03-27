import sqlite3
import json
import hashlib
import pandas as pd
from datetime import datetime

DB_FILE = "network_ai.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Kullanıcılar
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password_hash TEXT,
            created_at TEXT
        )
    ''')
    
    # Analizler
    c.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id TEXT PRIMARY KEY,
            user_id INTEGER,
            name TEXT,
            stats_json TEXT,
            risk INTEGER,
            created_at TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Mesajlar
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id TEXT,
            role TEXT,
            content TEXT,
            attachment_name TEXT,
            attachment_type TEXT,
            attachment_b64 TEXT,
            created_at TEXT,
            FOREIGN KEY(analysis_id) REFERENCES analyses(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                  (username, hash_password(password), datetime.now().isoformat()))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username = ? AND password_hash = ?", 
              (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user[0] if user else None

def save_analysis(user_id, analysis_id, name, stats, risk):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    stats_json = json.dumps(stats) if stats is not None else None
    
    # Insert or replace analysis
    c.execute('''
        INSERT OR REPLACE INTO analyses (id, user_id, name, stats_json, risk, created_at)
        VALUES (?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM analyses WHERE id=?), ?))
    ''', (analysis_id, user_id, name, stats_json, risk, analysis_id, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def save_messages(analysis_id, messages):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Mevcut mesajları sil (yenilerini ekleyeceğiz)
    c.execute("DELETE FROM messages WHERE analysis_id = ?", (analysis_id,))
    
    for msg in messages:
        c.execute('''
            INSERT INTO messages (analysis_id, role, content, attachment_name, attachment_type, attachment_b64, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            analysis_id, 
            msg["role"], 
            msg["content"], 
            msg.get("attachment_name"), 
            msg.get("attachment_type"), 
            msg.get("attachment_b64"), 
            datetime.now().isoformat()
        ))
        
    conn.commit()
    conn.close()

def load_user_analyses(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    sessions = {}
    
    c.execute("SELECT id, name, stats_json, risk FROM analyses WHERE user_id = ? ORDER BY created_at ASC", (user_id,))
    analyses = c.fetchall()
    
    for a in analyses:
        a_id, a_name, stats_json, risk = a
        
        # Mesajları al
        c.execute("SELECT role, content, attachment_name, attachment_type, attachment_b64 FROM messages WHERE analysis_id = ? ORDER BY id ASC", (a_id,))
        msgs = c.fetchall()
        
        messages = []
        for m in msgs:
            msg = {"role": m[0], "content": m[1]}
            if m[2]: msg["attachment_name"] = m[2]
            if m[3]: msg["attachment_type"] = m[3]
            if m[4]: msg["attachment_b64"] = m[4]
            messages.append(msg)
            
        sessions[a_name] = {
            "messages": messages,
            "stats": pd.DataFrame(json.loads(stats_json)) if stats_json else None,
            "risk": risk,
            "id": a_id # Gerçek ID'yi sakla
        }
        
    conn.close()
    
    if not sessions:
        import uuid
        first_id = str(uuid.uuid4())
        sessions = {"Yeni Analiz": {"messages": [], "stats": None, "risk": None, "id": first_id}}
        
    return sessions

def delete_analysis(analysis_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE analysis_id = ?", (analysis_id,))
    c.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    conn.commit()
    conn.close()

# Start DB init on correct loading
init_db()
