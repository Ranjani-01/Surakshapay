"""Database initialisation – SQLite"""
import sqlite3, os
from flask import g

def get_db(app=None):
    from flask import current_app
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'], detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None: db.close()

def init_db(app):
    os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)
    con = sqlite3.connect(app.config['DATABASE'])
    cur = con.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL, email TEXT, password_hash TEXT NOT NULL,
        city TEXT NOT NULL, zone TEXT DEFAULT "urban",
        avg_daily_income REAL DEFAULT 600, work_hours_per_day INTEGER DEFAULT 8,
        vehicle_type TEXT DEFAULT "bike", years_experience INTEGER DEFAULT 1,
        is_admin INTEGER DEFAULT 0,
        created_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS policies (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        plan_name TEXT NOT NULL, plan_key TEXT DEFAULT "standard",
        premium REAL NOT NULL, coverage REAL NOT NULL,
        risk_score REAL DEFAULT 0, start_date TEXT NOT NULL,
        end_date TEXT NOT NULL, status TEXT DEFAULT "active",
        created_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')),
        FOREIGN KEY (user_id) REFERENCES users(id))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS trigger_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT NOT NULL,
        city TEXT NOT NULL, value REAL NOT NULL, threshold REAL NOT NULL,
        triggered INTEGER DEFAULT 0, description TEXT,
        created_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS claims (
        id INTEGER PRIMARY KEY AUTOINCREMENT, policy_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL, trigger_event_id INTEGER,
        event_type TEXT NOT NULL, lost_hours REAL NOT NULL,
        payout_amount REAL NOT NULL, status TEXT DEFAULT "pending",
        fraud_score REAL DEFAULT 0, fraud_reason TEXT,
        payout_ref TEXT, created_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')),
        processed_at TEXT,
        FOREIGN KEY (policy_id) REFERENCES policies(id),
        FOREIGN KEY (user_id) REFERENCES users(id))''')
    cur.execute('''CREATE TABLE IF NOT EXISTS fraud_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        claim_id INTEGER, reason TEXT NOT NULL, score REAL NOT NULL,
        flagged_at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')))''')
    con.commit(); con.close()
    app.teardown_appcontext(close_db)
    print("✅ Database initialised")
