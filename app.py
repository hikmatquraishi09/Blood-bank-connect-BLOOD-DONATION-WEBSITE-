import streamlit as st
import sqlite3
from pathlib import Path
from datetime import datetime
import re

# ------------------------------------------------------------
# BloodBank Connect | Class XII Python + Streamlit Capstone
# Prototype only: not a blood bank, medical service, or emergency
# matching system. Medical staff must confirm all eligibility and
# compatibility decisions.
# ------------------------------------------------------------

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "bloodbank_connect.db"

st.set_page_config(
    page_title="BloodBank Connect",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded",
)

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS volunteers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                display_name TEXT NOT NULL,
                age INTEGER NOT NULL,
                city TEXT NOT NULL,
                blood_group TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                blood_group TEXT NOT NULL,
                request_type TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rating INTEGER NOT NULL,
                comment TEXT,
                created_at TEXT NOT NULL
            )
        """)


def clean_text(value, max_length=60):
    value = re.sub(r"[^A-Za-z0-9 .,'-]", "", value or "").strip()
    return value[:max_length]


def add_volunteer(name, age, city, blood_group):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO volunteers
               (display_name, age, city, blood_group, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (name, age, city, blood_group, datetime.now().isoformat(timespec="seconds")),
        )


def add_request(city, blood_group, request_type):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO requests
               (city, blood_group, request_type, created_at)
               VALUES (?, ?, ?, ?)""",
            (city, blood_group, request_type, datetime.now().isoformat(timespec="seconds")),
        )


def exact_match_count(city, blood_group):
    # This is a simple database filter, not a medical compatibility engine.
    with get_connection() as conn:
        row = conn.execute(
            """SELECT COUNT(*) AS total FROM volunteers
               WHERE lower(city) = lower(?) AND blood_group = ?""",
            (city, blood_group),
        ).fetchone()
    return int(row["total"])


def get_stats():
    with get_connection() as conn:
        volunteers = conn.execute("SELECT COUNT(*) AS n FROM volunteers").fetchone()["n"]
        requests = conn.execute("SELECT COUNT(*) AS n FROM requests").fetchone()["n"]
        cities = conn.execute("SELECT COUNT(DISTINCT lower(city)) AS n FROM volunteers").fetchone()["n"]
    return volunteers, requests, cities


def save_feedback(rating, comment):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO feedback (rating, comment, created_at) VALUES (?, ?, ?)",
            (rating, comment[:300], datetime.now().isoformat(timespec="seconds")),
        )


init_db()

# ----------------------------- Styling -----------------------------
st.markdown("""
<style>
    .stApp { background: #f7f8fc; }
    [data-testid="stSidebar"] { background: #fff1f2; }
    .hero {
        padding: 2rem 2.1rem; border-radius: 20px;
        background: linear-gradient(115deg, #8f1024, #d52b43);
        color: white; margin-bottom: 1.2rem;
    }
    .hero h1 { color: white; font-size: 2.45rem; margin-bottom: .35rem; }
    .hero p { color: #ffe9ec; font-size: 1.05rem; margin-bottom: 0; }
    .soft-card {
        background: white; padding: 1.1rem 1.2rem;
        border: 1px solid #f0dadd; border-radius: 15px;
        min-height: 118px;
    }
    .soft-card h3 { color: #94182b; margin: 0 0 .35rem 0; }
    .soft-card p { color: #4b5563; margin: 0; }
    .notice {
        background: #fff7e6; border-left: 5px solid #e6a23c;
        padding: .9rem 1rem; border-radius: 8px; color: #614a1d;
    }
    .small-muted { color: #667085; font-size: .88rem; }
    div.stButton > button[kind="primary"] {
        background: #b51f35; border-color: #b51f35;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🩸 BloodBank Connect")
    st.caption("Class XII Capstone Project")
    page = st.radio(
        "NAVIGATION",
        ["Home", "Register as Volunteer", "Find Blood Bank Help",
         "AI Help Assistant", "Donation Awareness", "Project Dashboard", "Feedback"],
    )
    st.divider()
    st.caption("A student-built educational prototype")
    st.caption("Not for emergency or clinical use.")

# ------------------------------- Home -------------------------------
if page == "Home":
    st.markdown("""
    <div class="hero">
      <h1>BloodBank Connect 🩸</h1>
      <p>Connect with blood donation awareness, volunteer registration,
      and trusted blood-bank information.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="soft-card"><h3>🤝 Volunteer</h3><p>Register your interest in helping your community.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="soft-card"><h3>📍 Find Help</h3><p>Learn how to contact an authorised blood bank.</p></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="soft-card"><h3>🤖 AI Assistant</h3><p>Get instant answers to common awareness questions.</p></div>', unsafe_allow_html=True)

    st.subheader("How the website works")
    steps = [
        ("01", "Explore", "Read blood donation awareness information."),
        ("02", "Volunteer", "Adults can submit a voluntary interest form."),
        ("03", "Ask", "Use the rule-based assistant for general FAQs."),
        ("04", "Get verified help", "Contact an authorised blood bank for real needs."),
    ]
    cols = st.columns(4)
    for col, (num, title, desc) in zip(cols, steps):
        with col:
            st.markdown(f"""<div class="soft-card"><h3>{num} · {title}</h3><p>{desc}</p></div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        '<div class="notice"><b>Important:</b> This website does not verify donor availability, '
        'determine blood-group compatibility, or provide emergency services. '
        'For an urgent requirement, contact a licensed blood bank or hospital directly.</div>',
        unsafe_allow_html=True,
    )

# ------------------------ Volunteer Registration --------------------
elif page == "Register as Volunteer":
    st.title("🤝 Volunteer Registration")
    st.write("Register interest in volunteering. This prototype stores only a display name, age, city and blood group.")
    st.markdown(
        '<div class="notice">Registration is for adults aged 18 or above only. '
        'Submitting this form does not confirm medical eligibility or guarantee that you can donate. '
        'A licensed blood bank/medical professional makes that decision.</div>',
        unsafe_allow_html=True,
    )
    with st.form("volunteer_form", clear_on_submit=True):
        name = st.text_input("Display name", max_chars=60)
        age = st.number_input("Age", min_value=13, max_value=100, value=18, step=1)
        city = st.text_input("City", max_chars=60)
        group = st.selectbox("Blood group (self-reported)", BLOOD_GROUPS)
        consent = st.checkbox("I am 18 or older and agree to submit this information for this project prototype.")
        submitted = st.form_submit_button("Submit volunteer interest", type="primary")

        if submitted:
            safe_name = clean_text(name)
            safe_city = clean_text(city)
            if not safe_name or not safe_city:
                st.error("Please enter a display name and city.")
            elif age < 18:
                st.error("This prototype accepts volunteer registrations only from adults aged 18 or above.")
            elif not consent:
                st.error("Please confirm the consent statement.")
            else:
                add_volunteer(safe_name, int(age), safe_city, group)
                st.success("Volunteer interest saved in this prototype. This is not a confirmed donation appointment.")
                st.info("For a real service, registration, identity checks and contact details must be handled securely by an authorised organisation.")

# --------------------------- Find Blood Bank Help --------------------
elif page == "Find Blood Bank Help":
    st.title("📍 Find Blood Bank Help")
    st.write("Use official services to locate authorised blood banks. This project does not publish private donor contact details.")
    city = st.text_input("Enter your city or district", placeholder="e.g. Lucknow")
    st.markdown("### Official information")
    st.write("For current blood-bank availability and verified information, use the Government of India's e-RaktKosh portal:")
    st.link_button("Open e-RaktKosh official portal", "https://eraktkosh.mohfw.gov.in/")
    st.caption("Availability can change. Call the listed blood bank or hospital to confirm directly.")
    if city.strip():
        st.info(f"Search for authorised blood banks serving **{clean_text(city)}** on the official portal. Confirm operating hours and stock directly.")
    st.markdown("---")
    st.markdown(
        '<div class="notice"><b>Emergency:</b> Do not wait for a website response. '
        'Contact the treating hospital, its blood bank, or local emergency services.</div>',
        unsafe_allow_html=True,
    )

# ----------------------------- AI Assistant --------------------------
elif page == "AI Help Assistant":
    st.title("🤖 Blood Donation Help Assistant")
    st.write("A simple automated FAQ assistant using Python keyword matching. It is not a medical chatbot.")
    faq = {
        "eligibility": "Basic eligibility rules vary by location and medical condition. A licensed blood bank's medical staff must assess each donor. This website cannot determine eligibility.",
        "age": "This project accepts volunteer-interest forms only from adults aged 18 or above. The blood bank will confirm the current donation criteria.",
        "frequency": "Donation intervals depend on the type of donation and applicable local rules. Ask an authorised blood bank for the correct interval.",
        "blood group": "Common blood groups are A+, A-, B+, B-, AB+, AB-, O+ and O-. A medical professional must confirm blood type and compatibility before transfusion.",
        "prepare": "Follow the instructions given by the blood bank. Tell its staff about medicines, recent illness, travel and relevant health history.",
        "after": "Follow the blood bank's after-donation instructions. If you feel unwell, tell the staff and seek appropriate medical help.",
        "emergency": "For an urgent blood requirement, contact the treating hospital or a licensed blood bank immediately. Do not rely on this student project for emergency matching.",
        "register": "Adults aged 18 or above can use the Volunteer Registration page to submit interest in this project prototype.",
    }

    question = st.text_input("Ask a general question", placeholder="Example: Who can register as a volunteer?")
    if st.button("Get answer", type="primary"):
        q = question.lower()
        matched = None
        for keyword, answer in faq.items():
            if keyword in q:
                matched = answer
                break
        if matched:
            st.success(matched)
        else:
            st.info("I could not match that question to my FAQ. Please contact a licensed blood bank or healthcare professional for accurate guidance.")
    with st.expander("Try a sample question"):
        st.write("• What are the blood groups?")
        st.write("• What is the minimum age to register?")
        st.write("• What should I do in an emergency?")
    st.caption("Automation note: This is a transparent rule-based FAQ system, not a trained AI model.")

# --------------------------- Awareness -------------------------------
elif page == "Donation Awareness":
    st.title("❤️ Blood Donation Awareness")
    st.write("Learn why voluntary blood donation matters.")
    with st.expander("Why is blood donation important?", expanded=True):
        st.write("Donated blood and blood components can support medical treatment, surgeries and emergency care. Safe donation depends on proper screening, testing, storage and transfusion practices.")
    with st.expander("What happens at a blood bank?"):
        st.write("Authorised staff register and assess the donor, conduct required checks, collect donation when appropriate, and test and process blood components under established procedures.")
    with st.expander("Can everyone donate?"):
        st.write("No. Eligibility depends on age, health, haemoglobin level, weight, medicines and other factors. Only trained staff at an authorised blood bank can make the decision.")
    with st.expander("What is blood-group compatibility?"):
        st.write("Compatibility is a clinical matter. ABO/Rh typing and additional laboratory testing, including crossmatching when required, must be performed by qualified professionals. Never use this website to decide who can receive whose blood.")
    st.markdown(
        '<div class="notice">Educational content only. Always follow the instructions of an authorised blood bank and qualified healthcare professionals.</div>',
        unsafe_allow_html=True,
    )

# ---------------------------- Dashboard ------------------------------
elif page == "Project Dashboard":
    st.title("📊 Project Dashboard")
    st.write("Aggregate statistics from this prototype's local database. No individual volunteer records are displayed.")
    volunteers, requests, cities = get_stats()
    x, y, z = st.columns(3)
    x.metric("Volunteer interest forms", volunteers)
    y.metric("Help requests logged", requests)
    z.metric("Cities represented", cities)
    st.markdown("---")
    st.subheader("Log a sample help request")
    st.caption("This only records a project demonstration request. It does not contact donors or hospitals.")
    with st.form("request_form", clear_on_submit=True):
        city = st.text_input("City", max_chars=60)
        group = st.selectbox("Blood group requested (as entered by user)", BLOOD_GROUPS, key="request_group")
        request_type = st.selectbox("Request category", ["General enquiry", "Hospital-directed requirement", "Project demonstration"])
        ok = st.checkbox("I understand this form does not arrange or guarantee blood supply.")
        send = st.form_submit_button("Log demo request")
        if send:
            safe_city = clean_text(city)
            if not safe_city:
                st.error("Please enter a city.")
            elif not ok:
                st.error("Please confirm the disclaimer.")
            else:
                add_request(safe_city, group, request_type)
                count = exact_match_count(safe_city, group)
                st.success("Demo request logged.")
                st.info(f"Prototype database contains {count} volunteer profile(s) with the same entered city and blood group. This is not a compatibility check and does not mean they are available or eligible.")
    st.caption("Deployment note: Streamlit Community Cloud local files may not provide durable storage. Use a properly secured managed database before any real-world use.")

# ------------------------------- Feedback ----------------------------
elif page == "Feedback":
    st.title("💬 Feedback")
    st.write("Share feedback about this Class XII capstone prototype.")
    with st.form("feedback_form", clear_on_submit=True):
        rating = st.slider("Rate the website", 1, 5, 4)
        comment = st.text_area("Your feedback (optional)", max_chars=300)
        send = st.form_submit_button("Submit feedback", type="primary")
        if send:
            save_feedback(rating, comment)
            st.success("Thank you! Your feedback has been saved in the local prototype database.")

# ------------------------------- Footer ------------------------------
st.markdown("---")
st.caption("BloodBank Connect · Class XII Capstone Project · Built with Python and Streamlit")
st.caption("Educational prototype only. Not a substitute for a licensed blood bank, hospital, or medical professional.")
