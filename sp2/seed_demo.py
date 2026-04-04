"""
Quick seed script: creates 3 demo workers + admin account
Run AFTER starting the server: python seed_demo.py
"""
import requests
S = requests.Session()
BASE = "http://localhost:5000"

workers = [
    {"name":"Ravi Kumar","phone":"9876543210","password":"demo1234","city":"mumbai","zone":"urban","avg_daily_income":700,"work_hours_per_day":9,"vehicle_type":"bike","years_experience":3},
    {"name":"Priya Sharma","phone":"9123456780","password":"demo1234","city":"delhi","zone":"semi-urban","avg_daily_income":550,"work_hours_per_day":8,"vehicle_type":"scooter","years_experience":1},
    {"name":"Arjun Nair","phone":"8765432109","password":"demo1234","city":"kochi","zone":"zone_e_south","avg_daily_income":480,"work_hours_per_day":7,"vehicle_type":"bicycle","years_experience":2},
]

print("🌱 Seeding demo data...")
for w in workers:
    r = S.post(f"{BASE}/api/auth/register", json=w)
    if r.ok:
        print(f"  ✅ {w['name']} ({w['city']})")
        S.post(f"{BASE}/api/policy/subscribe", json={"plan":"standard"})
        print(f"     Standard Guard policy activated")
    else:
        print(f"  ⚠️  {w['name']}: {r.json().get('error','already exists')}")
    S.post(f"{BASE}/api/auth/logout")

print("\n🎉 Demo data ready. Open http://localhost:5000")
print("   Login with any phone + password: demo1234")
