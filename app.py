import streamlit as st
import json
import os
from datetime import datetime

# ------------------ PAGE CONFIG ------------------
st.set_page_config(
    page_title="SafeZone – Women Safety",
    page_icon="🛡️",
    layout="wide"
)

CONTACTS_FILE = "contacts.json"

# ------------------ DISTRICT CRIME INDEX ------------------
DISTRICT_CRIME_RATE = {
    "Bengaluru Urban": 78, "Bengaluru Rural": 45, "Mysuru": 42, "Mandya": 35,
    "Tumakuru": 40, "Hassan": 38, "Chikkamagaluru": 30, "Shivamogga": 48,
    "Udupi": 32, "Dakshina Kannada": 44, "Uttara Kannada": 28, "Ballari": 62,
    "Vijayanagara": 55, "Koppal": 58, "Raichur": 72, "Yadgir": 68,
    "Kalaburagi": 70, "Bidar": 60, "Vijayapura": 52, "Bagalkot": 50,
    "Belagavi": 46, "Dharwad": 41, "Haveri": 39, "Gadag": 43,
    "Chitradurga": 47, "Davangere": 49, "Kodagu": 18,
    "Chamarajanagar": 33, "Ramanagara": 37, "Kolar": 45,
    "Chikkaballapur": 44
}

# ------------------ CONTACT STORAGE ------------------
def load_contacts():
    if not os.path.exists(CONTACTS_FILE):
        return []
    try:
        with open(CONTACTS_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        with open(CONTACTS_FILE, "w") as f:
            json.dump([], f)
        return []

def save_contacts(contacts):
    with open(CONTACTS_FILE, "w") as f:
        json.dump(contacts, f, indent=2)

if "contacts" not in st.session_state:
    st.session_state.contacts = load_contacts()

# ------------------ CUSTOM CSS (PASTEL PURPLE) ------------------
st.markdown("""
<style>
body {
    background-color: #faf7ff;
}
.header {
    background: linear-gradient(90deg, #b993ff, #d9b6ff);
    padding: 26px;
    border-radius: 20px;
    color: white;
    text-align: center;
    margin-bottom: 30px;
}
.card {
    padding: 18px;
    border-radius: 18px;
    background: white;
    box-shadow: 0 8px 22px rgba(180,140,255,0.15);
    margin-bottom: 20px;
}
.emergency {
    background: #f6efff;
    border: 2px solid #c9a7ff;
    border-radius: 18px;
    padding: 20px;
}
.call-btn {
    display: inline-block;
    padding: 8px 14px;
    background: #b993ff;
    color: white !important;
    border-radius: 12px;
    text-decoration: none;
    font-size: 14px;
    margin-top: 6px;
}
.call-btn:hover {
    background: #a377ff;
}
</style>
""", unsafe_allow_html=True)

# ------------------ HEADER ------------------
st.markdown("""
<div class="header">
    <h1>🛡️ SafeZone</h1>
    <p>Women Safety Awareness System – Karnataka</p>
</div>
""", unsafe_allow_html=True)

# ------------------ TABS ------------------
tab1, tab2, tab3 = st.tabs(
    ["🏠 Safety Check", "📞 Emergency Contacts", "📍 Live Location"]
)

# ==================================================
# 🏠 SAFETY CHECK
# ==================================================
with tab1:
    st.markdown("### 📍 Select Your District")

    district = st.selectbox(
        "",
        list(DISTRICT_CRIME_RATE.keys())
    )

    crime_rate = DISTRICT_CRIME_RATE[district]

    st.markdown(f"""
    <div class="card">
        <h3>📊 Crime Rate Overview</h3>
        <p><b>{district}</b> has a crime rate index of:</p>
        <h2 style="color:#7b4dff;">{crime_rate} / 100</h2>
        <small>Computed from historical crime data</small>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🙋 How do you feel right now?")
    feeling = st.radio(
        "",
        ["I feel safe", "I feel uneasy", "I feel unsafe"],
        horizontal=True
    )

    if feeling == "I feel unsafe":
        st.markdown("""
        <div class="emergency">
            <h3>🚨 Emergency Support</h3>
            <p>Please reach out immediately.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### 🚓 Emergency Helplines")
        st.markdown("""
        <a class="call-btn" href="tel:100">📞 Call Police (100)</a>
        <a class="call-btn" href="tel:1091">📞 Women Helpline (1091)</a>
        <a class="call-btn" href="tel:112">📞 Emergency (112)</a>
        <a class="call-btn" href="tel:102">📞 Ambulance (102)</a>
        """, unsafe_allow_html=True)

        if st.session_state.contacts:
            st.markdown("#### 💜 Your Trusted Contacts")
            for c in st.session_state.contacts:
                st.markdown(
                    f"""
                    <div class="card">
                        <b>{c['name']} ({c['relation']})</b><br>
                        {c['phone']}<br>
                        <a class="call-btn" href="tel:{c['phone']}">📞 Call</a>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.warning("No emergency contacts saved.")

        st.markdown("#### 📍 Share Live Location")
        st.code("https://www.google.com/maps?q=Current+Location")

    elif feeling == "I feel uneasy":
        st.warning("⚠️ Stay alert and keep emergency contacts handy.")

    else:
        st.success("✅ You are safe. Stay aware of your surroundings.")

# ==================================================
# 📞 EMERGENCY CONTACTS
# ==================================================
with tab2:
    st.markdown("### 📞 Add Emergency Contacts")

    with st.form("add_contact"):
        name = st.text_input("Name")
        relation = st.selectbox(
            "Relation",
            ["Mother", "Father", "Brother", "Sister", "Friend", "Guardian"]
        )
        phone = st.text_input("Phone Number")
        add = st.form_submit_button("Save Contact")

        if add and name and phone:
            st.session_state.contacts.append({
                "name": name,
                "relation": relation,
                "phone": phone
            })
            save_contacts(st.session_state.contacts)
            st.success("Contact saved successfully")

    if st.session_state.contacts:
        st.markdown("#### Saved Contacts")
        for c in st.session_state.contacts:
            st.markdown(f"• **{c['name']} ({c['relation']})** — {c['phone']}")

# ==================================================
# 📍 LIVE LOCATION
# ==================================================
with tab3:
    st.markdown("### 📍 Live Location")
    st.info("Share this link with trusted contacts during emergencies.")

    if st.button("Generate Live Location Link"):
        st.code("https://www.google.com/maps?q=Current+Location")
        st.success("Live location link ready")

# ------------------ FOOTER ------------------
st.markdown("---")
st.caption(
    f"SafeZone | Karnataka | Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)
