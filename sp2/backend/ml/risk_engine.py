"""
SurakshaPay Phase 2 - Enhanced AI Risk Engine
Hyper-local ML-style dynamic premium pricing with waterlogging discount
"""
from __future__ import annotations
import math, datetime, random

CITY_RISK: dict[str, float] = {
    'mumbai':0.90,'delhi':0.85,'kolkata':0.80,'chennai':0.75,
    'bangalore':0.60,'hyderabad':0.65,'pune':0.55,'ahmedabad':0.50,
    'surat':0.55,'jaipur':0.45,'lucknow':0.50,'nagpur':0.45,
    'coimbatore':0.40,'kochi':0.70,'vizag':0.60,'default':0.55,
}

ZONE_WATERLOG_RISK: dict[str, float] = {
    'zone_a_central':0.85,'zone_b_east':0.70,'zone_c_west':0.40,
    'zone_d_north':0.30,'zone_e_south':0.25,'zone_f_outskirts':0.15,
    'urban':0.60,'semi-urban':0.45,'rural':0.30,'default':0.50,
}

CITY_CLAIM_RATE: dict[str, float] = {
    'mumbai':0.42,'kolkata':0.35,'chennai':0.30,'delhi':0.28,
    'kochi':0.32,'hyderabad':0.20,'bangalore':0.18,'pune':0.15,'default':0.20,
}

MONSOON_MONTHS = {6,7,8,9}

PLANS = {
    'basic':   {'name':'Basic Shield',  'premium_base':30,'coverage_days':2,
                'triggers':['heavy_rain'],'color':'#6B7280'},
    'standard':{'name':'Standard Guard','premium_base':50,'coverage_days':3,
                'triggers':['heavy_rain','flood','high_aqi'],'color':'#3B82F6'},
    'premium': {'name':'Premium Armor', 'premium_base':80,'coverage_days':5,
                'triggers':['heavy_rain','flood','high_aqi','curfew','app_downtime'],
                'color':'#8B5CF6'},
}


def compute_risk_score(city, zone, work_hours, avg_daily_income):
    city_key = city.lower().strip()
    zone_key = zone.lower().strip()
    city_r   = CITY_RISK.get(city_key, CITY_RISK['default'])
    zone_wl  = ZONE_WATERLOG_RISK.get(zone_key, ZONE_WATERLOG_RISK['default'])
    hours_r  = min(work_hours/12, 1.0)
    income_r = min(avg_daily_income/2000, 1.0)
    base     = city_r*50 + zone_wl*15 + hours_r*20 + income_r*15
    month    = datetime.date.today().month
    monsoon_adj = 8.0 if month in MONSOON_MONTHS else 0.0
    claim_r  = CITY_CLAIM_RATE.get(city_key, CITY_CLAIM_RATE['default'])*10
    final    = min(base+monsoon_adj+claim_r, 100)
    return {
        'score':round(final,2),'city_component':round(city_r*50,2),
        'zone_component':round(zone_wl*15,2),'hours_component':round(hours_r*20,2),
        'income_component':round(income_r*15,2),'monsoon_adj':monsoon_adj,
        'claim_rate_adj':round(claim_r,2),'waterlog_risk':zone_wl,
        'is_safe_zone':zone_wl<0.35,'level':_risk_level(final),
        'in_monsoon':month in MONSOON_MONTHS,
    }


def compute_premium_and_coverage(plan, city, zone, work_hours, avg_daily_income):
    risk       = compute_risk_score(city, zone, work_hours, avg_daily_income)
    risk_score = risk['score']
    plan_cfg   = PLANS.get(plan, PLANS['standard'])
    risk_mult  = 0.6 + (risk_score/100)*0.8
    premium    = plan_cfg['premium_base'] * risk_mult
    discounts, surcharges = [], []
    if risk['is_safe_zone']:
        premium -= 2
        discounts.append({'reason':'Safe waterlogging zone (hyper-local discount)','amount':2})
    if risk['in_monsoon']:
        premium += 5
        surcharges.append({'reason':'Monsoon season surcharge','amount':5})
    premium  = max(round(premium,2), plan_cfg['premium_base']*0.5)
    hourly   = avg_daily_income/max(work_hours,1)
    base_cov = hourly*work_hours*plan_cfg['coverage_days']
    pred_boost = round(base_cov*0.10,2) if risk_score>70 else 0
    coverage = round(base_cov+pred_boost,2)
    return {
        'plan':plan_cfg['name'],'plan_key':plan,'premium':premium,
        'coverage':coverage,'risk_score':risk_score,'risk_breakdown':risk,
        'risk_level':risk['level'],'coverage_days':plan_cfg['coverage_days'],
        'hourly_income':round(hourly,2),'triggers':plan_cfg['triggers'],
        'color':plan_cfg['color'],'discounts':discounts,'surcharges':surcharges,
        'predictive_coverage_boost':pred_boost,
        'savings':round(sum(d['amount'] for d in discounts),2),
    }


def compute_payout(avg_daily_income, work_hours, lost_hours, coverage):
    hourly = avg_daily_income/max(work_hours,1)
    return round(min(hourly*lost_hours, coverage),2)


def _risk_level(score):
    if score<35: return 'Low'
    if score<60: return 'Medium'
    if score<80: return 'High'
    return 'Very High'


def generate_alerts(city):
    random.seed(city.lower()+str(datetime.date.today()))
    city_risk  = CITY_RISK.get(city.lower(), CITY_RISK['default'])
    month      = datetime.date.today().month
    is_monsoon = month in MONSOON_MONTHS
    alerts = []
    for i in range(1,4):
        day   = datetime.date.today()+datetime.timedelta(days=i)
        base  = int(city_risk*100+random.randint(-20,20))
        rain  = min(base+20,95) if is_monsoon else base
        aqi   = int(150+city_risk*200+random.randint(-50,50))
        flood = max(0,rain-40) if rain>60 else 0
        lbl   = ['Tomorrow','Day after','In 3 days'][i-1]
        if rain>55:
            lvl = 'Critical' if rain>85 else ('High' if rain>70 else 'Medium')
            alerts.append({'date':str(day),'day_label':lbl,'type':'Heavy Rain','icon':'🌧️',
                'probability':rain,'level':lvl,'confidence':min(rain+random.randint(-5,5),99),
                'action':'Ensure policy active before 6 AM',
                'income_at_risk':f'₹{random.randint(200,600)}'})
        if flood>20:
            alerts.append({'date':str(day),'day_label':lbl,'type':'Flood Risk','icon':'🌊',
                'probability':flood,'level':'High','confidence':flood-10,
                'action':'Avoid low-lying delivery zones',
                'income_at_risk':f'₹{random.randint(400,800)}'})
        if aqi>260:
            alerts.append({'date':str(day),'day_label':lbl,'type':'Poor AQI','icon':'😷',
                'aqi_estimate':aqi,'level':'High' if aqi>350 else 'Medium',
                'confidence':random.randint(70,90),
                'action':'AQI auto-claims at 300+. Stay covered.',
                'income_at_risk':f'₹{random.randint(250,500)}'})
    return alerts[:5]
