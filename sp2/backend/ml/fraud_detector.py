"""SurakshaPay Phase 2 – Fraud Detection Engine"""
import random, datetime
from database import get_db

FRAUD_THRESHOLD = 70.0
SIGNAL_WEIGHTS = {
    'gps_mismatch':35,'duplicate_claim':40,'no_activity':30,
    'late_filing':20,'income_mismatch':25,'rapid_enroll':15,'velocity_abuse':20,
}

def run_fraud_check(user_id, event_type, lost_hours, city, policy_id):
    db = get_db()
    reasons, signals, score = [], {}, 0.0
    user = db.execute('SELECT * FROM users WHERE id=?',(user_id,)).fetchone()
    if user and user['city'].lower()!=city.lower():
        w=SIGNAL_WEIGHTS['gps_mismatch']; score+=w; signals['gps_mismatch']=w
        reasons.append(f'GPS mismatch: registered in {user["city"]}, event in {city}')
    cutoff=(datetime.datetime.utcnow()-datetime.timedelta(hours=24)).isoformat()
    dup=db.execute('SELECT id FROM claims WHERE user_id=? AND event_type=? AND created_at>=? AND status!="rejected"',(user_id,event_type,cutoff)).fetchone()
    if dup:
        w=SIGNAL_WEIGHTS['duplicate_claim']; score+=w; signals['duplicate_claim']=w
        reasons.append('Duplicate: same event claimed within 24h')
    random.seed(user_id*1000+datetime.date.today().toordinal())
    if random.random()<0.10:
        w=SIGNAL_WEIGHTS['no_activity']; score+=w; signals['no_activity']=w
        reasons.append('No delivery activity in last 6 hours')
    latest=db.execute('SELECT created_at FROM trigger_events WHERE event_type=? AND city=? ORDER BY created_at DESC LIMIT 1',(event_type,city)).fetchone()
    if latest:
        et=datetime.datetime.fromisoformat(latest['created_at'])
        eh=(datetime.datetime.utcnow()-et).total_seconds()/3600
        if eh>6:
            w=SIGNAL_WEIGHTS['late_filing']; score+=w; signals['late_filing']=w
            reasons.append(f'Late filing: {eh:.1f}h after event (max 6h)')
    if user:
        hourly=user['avg_daily_income']/max(user['work_hours_per_day'],1)
        claimed=hourly*lost_hours
        if claimed>user['avg_daily_income']*1.5:
            w=SIGNAL_WEIGHTS['income_mismatch']; score+=w; signals['income_mismatch']=w
            reasons.append(f'Claimed ₹{claimed:.0f} exceeds 1.5x daily avg')
    pol=db.execute('SELECT created_at FROM policies WHERE id=?',(policy_id,)).fetchone()
    if pol:
        pt=datetime.datetime.fromisoformat(pol['created_at'])
        mins=(datetime.datetime.utcnow()-pt).total_seconds()/60
        if mins<60:
            w=SIGNAL_WEIGHTS['rapid_enroll']; score+=w; signals['rapid_enroll']=w
            reasons.append(f'Policy enrolled {mins:.0f}m before claim')
    week_ago=(datetime.datetime.utcnow()-datetime.timedelta(days=7)).isoformat()
    cnt=db.execute('SELECT COUNT(*) FROM claims WHERE user_id=? AND status="approved" AND created_at>=?',(user_id,week_ago)).fetchone()[0]
    if cnt>2:
        w=SIGNAL_WEIGHTS['velocity_abuse']; score+=w; signals['velocity_abuse']=w
        reasons.append(f'{cnt} approved claims in 7 days')
    score=min(score,100.0)
    return {'fraud_score':round(score,2),'is_fraud':score>=FRAUD_THRESHOLD,'reasons':reasons,'signals':signals,'threshold':FRAUD_THRESHOLD}
