"""Claims routes"""
from flask import Blueprint, jsonify, session
from database import get_db
claims_bp = Blueprint('claims', __name__)

@claims_bp.route('/history', methods=['GET'])
def history():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    rows = get_db().execute('''SELECT c.*,te.description AS event_desc
        FROM claims c LEFT JOIN trigger_events te ON c.trigger_event_id=te.id
        WHERE c.user_id=? ORDER BY c.created_at DESC LIMIT 30''',(uid,)).fetchall()
    return jsonify({'claims':[_cd(r) for r in rows]}),200

@claims_bp.route('/<int:cid>', methods=['GET'])
def claim_detail(cid):
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    row = get_db().execute('SELECT * FROM claims WHERE id=? AND user_id=?',(cid,uid)).fetchone()
    if not row: return jsonify({'error':'Not found'}),404
    return jsonify({'claim':_cd(row)}),200

def _cd(r):
    return {'id':r['id'],'policy_id':r['policy_id'],'event_type':r['event_type'],
            'lost_hours':r['lost_hours'],'payout':r['payout_amount'],'status':r['status'],
            'fraud_score':r['fraud_score'],'fraud_reason':r['fraud_reason'],
            'payout_ref':r['payout_ref'],'created_at':r['created_at'],'processed_at':r['processed_at']}
