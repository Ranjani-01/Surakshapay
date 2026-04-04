"""Parametric trigger routes"""
from flask import Blueprint, request, jsonify, session
from database import get_db
from services.trigger_engine import evaluate_triggers, fire_auto_claims, get_mock_weather
triggers_bp = Blueprint('triggers', __name__)

@triggers_bp.route('/status', methods=['GET'])
def status():
    city = request.args.get('city','mumbai')
    return jsonify({'city':city,'conditions':get_mock_weather(city)}),200

@triggers_bp.route('/simulate', methods=['POST'])
def simulate():
    data  = request.get_json() or {}
    city  = data.pop('city','mumbai')
    triggered = evaluate_triggers(city, custom_values=data)
    claims    = fire_auto_claims(city, triggered)
    return jsonify({'city':city,'triggered':triggered,'claims_fired':claims}),200

@triggers_bp.route('/run', methods=['POST'])
def run_for_user():
    uid = session.get('user_id')
    if not uid: return jsonify({'error':'Not authenticated'}),401
    user = get_db().execute('SELECT city FROM users WHERE id=?',(uid,)).fetchone()
    triggered = evaluate_triggers(user['city'])
    claims    = fire_auto_claims(user['city'], triggered)
    return jsonify({'city':user['city'],'triggered':triggered,'claims_fired':claims}),200

@triggers_bp.route('/events', methods=['GET'])
def recent_events():
    rows = get_db().execute('SELECT * FROM trigger_events ORDER BY created_at DESC LIMIT 20').fetchall()
    return jsonify({'events':[dict(r) for r in rows]}),200
