"""Dashboard summary"""
from flask import Blueprint, jsonify, session
from database import get_db
dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/summary', methods=['GET'])
def summary():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    db = get_db()
    user   = db.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    policy = db.execute('SELECT * FROM policies WHERE user_id=? AND status="active" ORDER BY id DESC LIMIT 1',(uid,)).fetchone()
    claims = db.execute('SELECT * FROM claims WHERE user_id=? ORDER BY created_at DESC LIMIT 5',(uid,)).fetchall()
    total_payout = db.execute('SELECT COALESCE(SUM(payout_amount),0) FROM claims WHERE user_id=? AND status="approved"',(uid,)).fetchone()[0]
    approved_cnt = db.execute('SELECT COUNT(*) FROM claims WHERE user_id=? AND status="approved"',(uid,)).fetchone()[0]
    return jsonify({
        'user':{'name':user['name'],'city':user['city'],'phone':user['phone']},
        'policy':dict(policy) if policy else None,
        'recent_claims':[dict(c) for c in claims],
        'stats':{'total_payout':round(total_payout,2),'approved_claims':approved_cnt}
    }),200
