"""Auth routes – Register & Login"""
from flask import Blueprint, request, jsonify, session
import hashlib, re
from database import get_db
auth_bp = Blueprint('auth', __name__)

def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    for f in ['name','phone','password','city']:
        if not data.get(f): return jsonify({'error':f'{f} is required'}),400
    phone = data['phone'].strip()
    if not re.match(r'^[6-9]\d{9}$', phone):
        return jsonify({'error':'Invalid Indian phone number'}),400
    db = get_db()
    if db.execute('SELECT id FROM users WHERE phone=?',(phone,)).fetchone():
        return jsonify({'error':'Phone already registered'}),409
    db.execute('''INSERT INTO users (name,phone,email,password_hash,city,zone,
        avg_daily_income,work_hours_per_day,vehicle_type,years_experience)
        VALUES (?,?,?,?,?,?,?,?,?,?)''',(
        data['name'].strip(),phone,data.get('email',''),hash_pw(data['password']),
        data['city'].strip(),data.get('zone','urban'),
        float(data.get('avg_daily_income',600)),
        int(data.get('work_hours_per_day',8)),
        data.get('vehicle_type','bike'),
        int(data.get('years_experience',1)),))
    db.commit()
    user = db.execute('SELECT * FROM users WHERE phone=?',(phone,)).fetchone()
    session['user_id'] = user['id']
    return jsonify({'message':'Registered successfully','user':_ud(user)}),201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE phone=?',(data.get('phone','').strip(),)).fetchone()
    if not user or user['password_hash']!=hash_pw(data.get('password','')):
        return jsonify({'error':'Invalid credentials'}),401
    session['user_id'] = user['id']
    return jsonify({'message':'Login successful','user':_ud(user)}),200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message':'Logged out'}),200

@auth_bp.route('/me', methods=['GET'])
def me():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    user = get_db().execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    return jsonify({'user':_ud(user)}),200

def _ud(r):
    return {'id':r['id'],'name':r['name'],'phone':r['phone'],'email':r['email'],
            'city':r['city'],'zone':r['zone'],'avg_daily_income':r['avg_daily_income'],
            'work_hours':r['work_hours_per_day'],'vehicle_type':r['vehicle_type'],
            'years_experience':r['years_experience'],'is_admin':bool(r['is_admin'])}
