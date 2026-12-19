import os
import sys
import joblib
import pandas as pd
import streamlit as st
import sqlite3
import hashlib
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, "src"))

from recommend import get_recommendations
from explain import plot_feature_importance


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Based Personalized Carbon Footprint Predictor ",
    page_icon="🌍",
    layout="wide"
 )

# =========================================================
# AUTHENTICATION + DATABASE
# =========================================================

DB_PATH = os.path.join(BASE_DIR, "carbon_users.db")

def db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    c=db(); cur=c.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL, created_at TEXT NOT NULL)")
    cur.execute("CREATE TABLE IF NOT EXISTS login_activity (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, login_time TEXT NOT NULL)")
    cur.execute("CREATE TABLE IF NOT EXISTS predictions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, saved_at TEXT NOT NULL, prediction REAL, category TEXT)")
    c.commit(); c.close()

def ph(p): return hashlib.sha256(p.encode()).hexdigest()

def register(name,email,password):
    c=db()
    try:
        c.execute("INSERT INTO users(name,email,password,created_at) VALUES(?,?,?,?)",(name.strip(),email.strip().lower(),ph(password),datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        c.commit(); return True
    except sqlite3.IntegrityError: return False
    finally: c.close()

def login(email,password):
    c=db(); u=c.execute("SELECT id,name,email FROM users WHERE email=? AND password=?",(email.strip().lower(),ph(password))).fetchone(); c.close(); return u

def log_login(uid):
    c=db(); c.execute("INSERT INTO login_activity(user_id,login_time) VALUES(?,?)",(uid,datetime.now().strftime("%Y-%m-%d %H:%M:%S"))); c.commit(); c.close()

def save_pred(uid,pred,cat):
    c=db(); c.execute("INSERT INTO predictions(user_id,saved_at,prediction,category) VALUES(?,?,?,?)",(uid,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),pred,cat)); c.commit(); c.close()

def q(sql,params=()):
    c=db(); df=pd.read_sql_query(sql,c,params=params); c.close(); return df

init_db()

if "logged_in" not in st.session_state: st.session_state.logged_in=False
if "user_id" not in st.session_state: st.session_state.user_id=None
if "user_name" not in st.session_state: st.session_state.user_name=""

if not st.session_state.logged_in:
    st.title("🌍 AI-Based Personalized Carbon Footprint System")
    st.caption("Login/Register to use the Carbon Footprint Calculator")
    lt, rt = st.tabs(["🔐 Login","📝 Register"])
    with lt:
        with st.form("login_form"):
            email=st.text_input("📧 Email")
            password=st.text_input("🔑 Password",type="password")
            submit=st.form_submit_button("LOGIN",use_container_width=True)
        if submit:
            if not email or not password: st.error("Please enter email and password.")
            else:
                u=login(email,password)
                if u:
                    st.session_state.logged_in=True; st.session_state.user_id=u[0]; st.session_state.user_name=u[1]
                    log_login(u[0]); st.success(f"Welcome {u[1]}!"); st.rerun()
                else: st.error("❌ Invalid email or password.")
    with rt:
        with st.form("register_form"):
            name=st.text_input("👤 Full Name")
            email=st.text_input("📧 Email",key="reg_email")
            password=st.text_input("🔑 Password",type="password",key="reg_pass")
            confirm=st.text_input("🔑 Confirm Password",type="password")
            submit=st.form_submit_button("CREATE ACCOUNT",use_container_width=True)
        if submit:
            if not name or not email or not password: st.error("Please fill all fields.")
            elif len(password)<6: st.error("Password must contain at least 6 characters.")
            elif password!=confirm: st.error("Passwords do not match.")
            elif register(name,email,password): st.success("✅ Account created. Now login.")
            else: st.error("❌ Email already registered.")
    st.stop()

with st.sidebar:
    st.success(f"👤 {st.session_state.user_name}")
    page=st.radio("Navigation",["🧮 Carbon Calculator","📊 Dashboard"])
    if st.button("🚪 Logout",use_container_width=True):
        st.session_state.logged_in=False; st.session_state.user_id=None; st.session_state.user_name=""; st.rerun()

if page=="📊 Dashboard":
    st.title("📊 User Dashboard")
    users=q("SELECT id AS User_ID,name AS Name,email AS Email,created_at AS Registered_Date FROM users ORDER BY id DESC")
    logins=q("SELECT l.id AS Login_ID,u.name AS Name,u.email AS Email,l.login_time AS Login_Time FROM login_activity l JOIN users u ON l.user_id=u.id ORDER BY l.id DESC")
    preds=q("SELECT p.id AS Prediction_ID,u.name AS User_Name,u.email AS Email,p.saved_at AS Saved_Time,p.prediction AS Carbon_kg_CO2,p.category AS Category FROM predictions p JOIN users u ON p.user_id=u.id ORDER BY p.id DESC")
    mine=q("SELECT saved_at AS Date,prediction AS Carbon_kg_CO2,category AS Category FROM predictions WHERE user_id=? ORDER BY id DESC",(st.session_state.user_id,))
    a,b,c,d=st.columns(4); a.metric("👥 Registered Users",len(users)); b.metric("🔐 Login Events",len(logins)); c.metric("🌍 Saved Predictions",len(preds)); d.metric("📁 My Predictions",len(mine))
    st.divider(); st.subheader("👤 My Prediction History"); st.dataframe(mine,use_container_width=True)
    st.subheader("🔐 Who Logged In?"); st.dataframe(logins,use_container_width=True)
    st.subheader("👥 Registered Users"); st.dataframe(users,use_container_width=True)
    st.subheader("🌍 Who Saved Predictions?"); st.dataframe(preds,use_container_width=True)
    if not preds.empty:
        st.subheader("📈 User-wise Prediction Count"); st.bar_chart(preds.groupby("User_Name").size())
    st.stop()

# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>

.main-title {
    font-size: 40px;
    font-weight: bold;
    text-align: center;
}

.subtitle {
    text-align: center;
    font-size: 18px;
    margin-bottom: 25px;
}

.info-box {
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #ddd;
    margin-top: 10px;
}

.result-box {
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #ddd;
    text-align: center;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# MODEL
# =========================================================

MODEL_PATH = os.path.join(
    BASE_DIR,
    "model",
    "carbon_model.pkl"
)

if not os.path.exists(MODEL_PATH):

    st.error("❌ ML model not found.")

    st.info(
        "First run: python src/train_model.py"
    )

    st.stop()

model = joblib.load(MODEL_PATH)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">🌍 AI-Based Personalized Carbon Footprint Predictor</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Calculate your monthly lifestyle usage and predict your carbon footprint.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# CALCULATOR INFORMATION
# =========================================================

with st.expander("ℹ️ How to calculate your values? Click here"):

    st.markdown("""
### ⚡ Electricity

Check your electricity bill.

**Formula:**

`Current meter reading - Previous meter reading = Monthly Units`

Example:

`1600 - 1250 = 350 kWh`

So enter **350 kWh/month**.

---

### 🥩 Meat Meals

Count how many meals containing chicken, mutton, fish etc.
you eat in one month.

Example:

Week 1 = 2 meals  
Week 2 = 3 meals  
Week 3 = 1 meal  
Week 4 = 2 meals  

**Total = 8 meat meals/month**

---

### 🚗 Private Vehicle

Calculate the total distance travelled by your own
bike/car during one month.

**Formula:**

`Daily km × Number of days = Monthly km`

Example:

`10 km × 25 days = 250 km`

If you have an odometer:

`End reading - Start reading = Monthly km`

Example:

`25800 - 25300 = 500 km`

---

### 🚌 Public Transport

Calculate the total distance travelled by bus/train/metro.

**Formula:**

`Daily distance × Travel days`

Example:

`8 km × 20 days = 160 km/month`

---

### ✈️ Flights

Count your flights and approximate flying hours.

Example:

`2 flights × 2 hours = 4 flight hours/month`

""")


# =========================================================
# PERSONAL CALCULATOR
# =========================================================

st.header("🧮 Personal Monthly Usage Calculator")



# =========================================================
# ELECTRICITY CALCULATOR
# =========================================================

st.subheader("⚡ Electricity Calculator")

e1, e2 = st.columns(2)

with e1:

    previous_reading = st.number_input(
        "Previous meter reading",
        min_value=0.0,
        value=1250.0,
        step=1.0
    )

with e2:

    current_reading = st.number_input(
        "Current meter reading",
        min_value=0.0,
        value=1600.0,
        step=1.0
    )


electricity = current_reading - previous_reading

if electricity < 0:

    st.error(
        "❌ Current reading previous reading"
    )

    electricity = 0


st.info(
    f"⚡ Monthly Electricity Usage = "
    f"**{electricity:.0f} kWh**"
)

st.caption(
    f"Calculation: {current_reading:.0f} - "
    f"{previous_reading:.0f} = {electricity:.0f} kWh"
)


# =========================================================
# MEAT MEAL CALCULATOR
# =========================================================

st.subheader("🥩 Meat Meal Calculator")

m1, m2, m3, m4 = st.columns(4)

with m1:
    week1 = st.number_input(
        "Week 1",
        min_value=0,
        max_value=50,
        value=2
    )

with m2:
    week2 = st.number_input(
        "Week 2",
        min_value=0,
        max_value=50,
        value=3
    )

with m3:
    week3 = st.number_input(
        "Week 3",
        min_value=0,
        max_value=50,
        value=1
    )

with m4:
    week4 = st.number_input(
        "Week 4",
        min_value=0,
        max_value=50,
        value=2
    )


meat = week1 + week2 + week3 + week4


st.info(
    f"🥩 Monthly Meat Meals = **{meat} meals**"
)

st.caption(
    f"Calculation: {week1} + {week2} + {week3} + {week4} = {meat} meals"
)


# =========================================================
# PRIVATE VEHICLE CALCULATOR
# =========================================================

st.subheader("🚗 Private Vehicle Calculator")

v1, v2 = st.columns(2)

with v1:

    daily_vehicle_km = st.number_input(
        "Average vehicle distance per day (km)",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

with v2:

    vehicle_days = st.number_input(
        "Vehicle usage days/month",
        min_value=0,
        max_value=31,
        value=25
    )


vehicle = daily_vehicle_km * vehicle_days


st.info(
    f"🚗 Monthly Private Vehicle Distance = "
    f"**{vehicle:.0f} km**"
)

st.caption(
    f"Calculation: {daily_vehicle_km:.0f} km × "
    f"{vehicle_days} days = {vehicle:.0f} km/month"
)


# =========================================================
# PUBLIC TRANSPORT CALCULATOR
# =========================================================

st.subheader("🚌 Public Transport Calculator")

p1, p2 = st.columns(2)

with p1:

    daily_public_km = st.number_input(
        "Average public transport distance/day (km)",
        min_value=0.0,
        value=8.0,
        step=1.0
    )

with p2:

    public_days = st.number_input(
        "Public transport days/month",
        min_value=0,
        max_value=31,
        value=20
    )


public_transport = daily_public_km * public_days


st.info(
    f"🚌 Monthly Public Transport Distance = "
    f"**{public_transport:.0f} km**"
)

st.caption(
    f"Calculation: {daily_public_km:.0f} km × "
    f"{public_days} days = {public_transport:.0f} km/month"
)


# =========================================================
# FLIGHT CALCULATOR
# =========================================================

st.subheader("✈️ Flight Calculator")

f1, f2 = st.columns(2)

with f1:

    number_of_flights = st.number_input(
        "Number of flights/month",
        min_value=0,
        max_value=30,
        value=1
    )

with f2:

    average_flight_hours = st.number_input(
        "Average hours per flight",
        min_value=0.0,
        max_value=30.0,
        value=2.0,
        step=0.5
    )


flights = number_of_flights * average_flight_hours


st.info(
    f"✈️ Monthly Flight Hours = "
    f"**{flights:.1f} hours**"
)

st.caption(
    f"Calculation: {number_of_flights} flights × "
    f"{average_flight_hours:.1f} hours = "
    f"{flights:.1f} hours"
)


# =========================================================
# OTHER INPUTS
# =========================================================

st.subheader("🍽️ Other Lifestyle Information")

c1, c2 = st.columns(2)

with c1:

    gas = st.number_input(
        "🔥 Gas Consumption (therms/month)",
        min_value=0.0,
        value=20.0,
        step=1.0
    )

with c2:

    shopping = st.number_input(
        "🛍️ Shopping Items/month",
        min_value=0,
        value=10,
        step=1
    )


# =========================================================
# SUMMARY
# =========================================================

st.divider()

st.header("📋 Your Monthly Usage Summary")

summary = pd.DataFrame({

    "Activity": [
        "⚡ Electricity",
        "🔥 Gas",
        "🚗 Private Vehicle",
        "🚌 Public Transport",
        "✈️ Flights",
        "🥩 Meat Meals",
        "🛍️ Shopping"
    ],

    "Monthly Usage": [
        f"{electricity:.0f} kWh",
        f"{gas:.0f} therms",
        f"{vehicle:.0f} km",
        f"{public_transport:.0f} km",
        f"{flights:.1f} hours",
        f"{meat} meals",
        f"{shopping} items"
    ]
})


st.table(summary)


# =========================================================
# PREDICTION
# =========================================================

st.divider()

if st.button(
    "🌍 Calculate My Carbon Footprint",
    type="primary",
    use_container_width=True
):

    features = [
        "electricity_kwh",
        "gas_therms",
        "vehicle_km",
        "public_transport_km",
        "flight_hours",
        "meat_meals",
        "shopping_items"
    ]


    input_data = pd.DataFrame(
        [[
            electricity,
            gas,
            vehicle,
            public_transport,
            flights,
            meat,
            shopping
        ]],
        columns=features
    )


    prediction = model.predict(
        input_data
    )[0]


    prediction = max(
        0,
        float(prediction)
    )


    # =====================================================
    # CATEGORY
    # =====================================================

    if prediction < 200:

        category = "LOW 🌱"

    elif prediction < 400:

        category = "MEDIUM ⚠️"

    else:

        category = "HIGH 🚨"


    # =====================================================
    # SAVE PREDICTION WITH LOGGED-IN USER
    # =====================================================
    save_pred(st.session_state.user_id, prediction, category)
    st.success(f"✅ Prediction saved for {st.session_state.user_name}")

    # =====================================================
    # RESULT
    # =====================================================

    st.header("🌍 Your Carbon Footprint Result")


    r1, r2, r3 = st.columns(3)


    with r1:

        st.metric(
            "Estimated Emission",
            f"{prediction:.2f} kg CO₂/month"
        )


    with r2:

        st.metric(
            "Carbon Level",
            category
        )


    with r3:

        st.metric(
            "Annual Estimate",
            f"{prediction * 12:.0f} kg CO₂"
        )


    # =====================================================
    # GRAPH
    # =====================================================

    st.subheader("📊 Your Lifestyle Usage")

    chart_data = pd.DataFrame({

        "Activity": [
            "Electricity",
            "Gas",
            "Vehicle",
            "Public Transport",
            "Flights",
            "Meat",
            "Shopping"
        ],

        "Usage": [
            electricity,
            gas,
            vehicle,
            public_transport,
            flights,
            meat,
            shopping
        ]
    })


    st.bar_chart(
        chart_data.set_index("Activity")
    )


    # =====================================================
    # RECOMMENDATIONS
    # =====================================================

    st.subheader(
        "💡 Personalized Recommendations"
    )


    recommendations = get_recommendations(
        electricity,
        gas,
        vehicle,
        public_transport,
        flights,
        meat,
        shopping
    )


    for recommendation in recommendations:

        st.info(
            recommendation
        )


    # =====================================================
    # AI EXPLANATION
    # =====================================================

    st.subheader(
        "🤖 AI Model Explanation"
    )


    try:

        fig = plot_feature_importance(
            model,
            features
        )

        st.pyplot(fig)

    except Exception as e:

        st.warning(
            f"Explanation unavailable: {e}"
        )


    # =====================================================
    # DOWNLOAD REPORT
    # =====================================================

    report = f"""
AI-Based Personalized Carbon Footprint Report

Monthly Carbon Footprint:
{prediction:.2f} kg CO2

Carbon Level:
{category}

MONTHLY USAGE

Electricity:
{electricity:.0f} kWh

Gas:
{gas:.0f} therms

Private Vehicle:
{vehicle:.0f} km

Public Transport:
{public_transport:.0f} km

Flights:
{flights:.1f} hours

Meat Meals:
{meat}

Shopping:
{shopping}

RECOMMENDATIONS

"""


    for recommendation in recommendations:

        report += (
            "- " +
            recommendation +
            "\n"
        )


    st.download_button(

        "📥 Download Carbon Report",

        report,

        file_name="carbon_footprint_report.txt",

        mime="text/plain"
    )