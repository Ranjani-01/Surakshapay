"""Admin analytics"""
from flask import Blueprint, jsonify
from database import get_db
admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/stats', methods=['GET'])
def stats():
    db = get_db()
    tu  = db.execute('SELECT COUNT(*) FROM users WHERE is_admin=0').fetchone()[0]
    ap  = db.execute('SELECT COUNT(*) FROM policies WHERE status="active"').fetchone()[0]
    tc  = db.execute('SELECT COUNT(*) FROM claims').fetchone()[0]
    appr= db.execute('SELECT COUNT(*) FROM claims WHERE status="approved"').fetchone()[0]
    rej = db.execute('SELECT COUNT(*) FROM claims WHERE status="rejected"').fetchone()[0]
    tp  = db.execute('SELECT COALESCE(SUM(payout_amount),0) FROM claims WHERE status="approved"').fetchone()[0]
    tpr = db.execute('SELECT COALESCE(SUM(premium),0) FROM policies').fetchone()[0]
    bev = db.execute('SELECT event_type,COUNT(*) cnt,COALESCE(SUM(payout_amount),0) total FROM claims GROUP BY event_type').fetchall()
    fa  = db.execute('SELECT f.*,u.name,u.city FROM fraud_log f JOIN users u ON f.user_id=u.id ORDER BY f.flagged_at DESC LIMIT 10').fetchall()
    cs  = db.execute('SELECT u.city,COUNT(DISTINCT u.id) workers,COUNT(p.id) policies,AVG(p.risk_score) avg_risk FROM users u LEFT JOIN policies p ON p.user_id=u.id WHERE u.is_admin=0 GROUP BY u.city').fetchall()
    return jsonify({
        'overview':{'total_users':tu,'active_policies':ap,'total_claims':tc,
            'approved_claims':appr,'rejected_claims':rej,
            'total_payout':round(tp,2),'total_premium':round(tpr,2),
            'loss_ratio':round(min(tp/tpr*100,999.9),1) if tpr else 0},
        'claims_by_event':[dict(r) for r in bev],
        'fraud_alerts':[dict(r) for r in fa],
        'city_stats':[dict(r) for r in cs],
    }),200

@admin_bp.route('/claims', methods=['GET'])
def all_claims():
    rows = get_db().execute('SELECT c.*,u.name,u.city,u.phone FROM claims c JOIN users u ON c.user_id=u.id ORDER BY c.created_at DESC LIMIT 50').fetchall()
    return jsonify({'claims':[dict(r) for r in rows]}),200
