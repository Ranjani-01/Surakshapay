"""Policy management routes"""
from flask import Blueprint, request, jsonify, session
import datetime
from database import get_db
from ml.risk_engine import compute_premium_and_coverage, generate_alerts, PLANS
policy_bp = Blueprint('policy', __name__)

@policy_bp.route('/plans', methods=['GET'])
def list_plans():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    plans = [compute_premium_and_coverage(k,user['city'],user['zone'],
             user['work_hours_per_day'],user['avg_daily_income']) for k in PLANS]
    return jsonify({'plans':plans}),200

@policy_bp.route('/subscribe', methods=['POST'])
def subscribe():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    data = request.get_json()
    plan_key = data.get('plan','standard')
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    db.execute('UPDATE policies SET status="expired" WHERE user_id=? AND status="active"',(uid,))
    info = compute_premium_and_coverage(plan_key,user['city'],user['zone'],
           user['work_hours_per_day'],user['avg_daily_income'])
    start = str(datetime.date.today())
    end   = str(datetime.date.today()+datetime.timedelta(days=7))
    cur = db.execute('''INSERT INTO policies (user_id,plan_name,plan_key,premium,coverage,
        risk_score,start_date,end_date,status) VALUES (?,?,?,?,?,?,?,?,"active")''',
        (uid,info['plan'],plan_key,info['premium'],info['coverage'],
         info['risk_score'],start,end))
    db.commit()
    policy = db.execute('SELECT * FROM policies WHERE id=?',(cur.lastrowid,)).fetchone()
    return jsonify({'message':'Policy activated!','policy':_pd(policy),'details':info}),201

@policy_bp.route('/active', methods=['GET'])
def active_policy():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    policy = get_db().execute(
        'SELECT * FROM policies WHERE user_id=? AND status="active" ORDER BY id DESC LIMIT 1',(uid,)).fetchone()
    return jsonify({'policy':_pd(policy) if policy else None}),200

@policy_bp.route('/alerts', methods=['GET'])
def alerts():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    user = get_db().execute('SELECT city FROM users WHERE id=?',(uid,)).fetchone()
    return jsonify({'alerts':generate_alerts(user['city'])}),200

@policy_bp.route('/history', methods=['GET'])
def history():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    rows = get_db().execute('SELECT * FROM policies WHERE user_id=? ORDER BY id DESC',(uid,)).fetchall()
    return jsonify({'policies':[_pd(r) for r in rows]}),200

def _pd(r):
    return {'id':r['id'],'plan_name':r['plan_name'],'plan_key':r['plan_key'],
            'premium':r['premium'],'coverage':r['coverage'],'risk_score':r['risk_score'],
            'start_date':r['start_date'],'end_date':r['end_date'],'status':r['status']}
