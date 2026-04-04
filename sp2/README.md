# ⚡ SurakshaPay — Phase 2
### AI-Powered Parametric Insurance for Gig Workers
**Theme: Protect Your Worker**

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+

### Run (Linux/Mac)
```bash
chmod +x run.sh
./run.sh
```

### Run (Windows)
```
run.bat
```

### Manual
```bash
cd backend
pip install -r ../requirements.txt
python app.py
```

Open **http://localhost:5000**

---

## 🎬 Demo

**Step 1 — Seed demo users:**
```bash
python seed_demo.py
```

**Step 2 — Run end-to-end demo script:**
```bash
python scripts/demo_simulate.py
```

---

## 📦 Phase 2 Deliverables

### ✅ 1. Registration Process
- Worker registers with: name, phone, city, zone, income, hours, vehicle type
- AI instantly computes a personalised risk score (0–100) with full breakdown
- Live preview of premium before signup

### ✅ 2. Insurance Policy Management
- 3 weekly plans: Basic Shield (₹30), Standard Guard (₹50), Premium Armor (₹80)
- Policy activation, expiry, history — all tracked
- Plans show triggers covered, coverage amount, discount/surcharge breakdown

### ✅ 3. Dynamic Premium Calculation (ML Pricing)
**Hyper-local risk factors:**
- **City risk index** — Mumbai 0.90, Bangalore 0.60, Coimbatore 0.40
- **Zone waterlogging history** — Zone F Outskirts (0.15) vs Zone A Central (0.85)
- **Safe zone ₹2 discount** — applied if waterlogging risk < 0.35
- **Monsoon season surcharge** — +₹5 (June–September)
- **Historical claim rate** — per-city actuarial adjustment
- **Predictive coverage boost** — +10% if risk score > 70

### ✅ 4. Claims Management — 5 Automated Triggers

| Trigger | Threshold | Mock API | Lost Hours |
|---|---|---|---|
| 🌧️ Heavy Rain | > 15 mm/hr | OpenWeatherMap API | 3h |
| 🌊 Flood | > 40 mm/hr | IMD Flood Monitoring API | 6h |
| 😷 High AQI | > 300 | CPCB AQI API | 4h |
| 🚫 Curfew | Active | Govt Notification API | 5h |
| 📱 App Downtime | Platform down | Platform Status API | 2h |

**Zero-Touch Claim Flow:**
```
API detects threshold breach
       ↓
Trigger engine evaluates (< 1ms)
       ↓
7-signal fraud check runs
       ↓
Payout = (daily_income / work_hours) × lost_hours
       ↓
UPI-SP-XXXXXXXXXX reference generated
       ↓
Worker notified instantly
```

---

## 🏗️ Project Structure

```
surakshapay_phase2/
├── backend/
│   ├── app.py                    # Flask app factory
│   ├── database.py               # SQLite schema
│   ├── ml/
│   │   ├── risk_engine.py        # ML dynamic pricing engine
│   │   └── fraud_detector.py     # 7-signal fraud detection
│   ├── routes/
│   │   ├── auth.py               # Register / Login / Logout
│   │   ├── policy.py             # Plans, subscribe, history
│   │   ├── claims.py             # Claim history
│   │   ├── triggers.py           # Parametric trigger API
│   │   ├── dashboard.py          # Worker summary
│   │   └── admin.py              # Admin analytics
│   └── services/
│       └── trigger_engine.py     # Auto-claim engine
├── frontend/templates/
│   ├── index.html                # Landing + Registration
│   ├── dashboard.html            # Worker dashboard
│   └── admin.html                # Admin analytics panel
├── scripts/
│   └── demo_simulate.py          # End-to-end demo
├── data/                         # SQLite DB (auto-created)
├── seed_demo.py                  # Quick demo data seeder
├── requirements.txt
├── run.sh                        # Linux/Mac launcher
├── run.bat                       # Windows launcher
└── README.md
```

---

## 🧠 AI Risk Engine

**Risk Score Formula (0–100):**
```
score = city_risk×50 + zone_waterlog×15 + hours_exposure×20 + income_level×15
      + monsoon_adj(+8 Jun–Sep) + claim_rate_adj(city actuarial)
```

**Dynamic Premium:**
```
premium = base × (0.6 + risk_score/100 × 0.8)
         − ₹2 if safe waterlogging zone
         + ₹5 if monsoon season
```

---

## 🕵️ 7-Signal Fraud Detection

| Signal | Score | Logic |
|---|---|---|
| GPS mismatch | +35 | User city ≠ event city |
| Duplicate claim | +40 | Same event < 24h |
| No activity | +30 | Zero deliveries in 6h |
| Late filing | +20 | > 6h after event |
| Income mismatch | +25 | Claimed > 1.5× daily avg |
| Rapid enroll | +15 | Policy < 1h old |
| Velocity abuse | +20 | > 2 claims in 7 days |

**Score ≥ 70 → AUTO REJECTED**

---

## 🌐 API Endpoints

```
POST /api/auth/register      Register worker
POST /api/auth/login         Login
GET  /api/policy/plans       AI-priced plans
POST /api/policy/subscribe   Activate plan
GET  /api/claims/history     Claim history
POST /api/triggers/simulate  Force trigger (demo)
GET  /api/triggers/status    Live conditions
GET  /api/admin/stats        Admin analytics
```

---

*⚡ SurakshaPay Phase 2 — Hackathon 2024*
