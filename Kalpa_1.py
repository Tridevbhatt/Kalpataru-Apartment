import streamlit as st
import requests
import time

# --- CONFIGURATION ---
API_URL = "https://script.google.com/macros/s/AKfycbxCPR7EbEdm8PGVO5phLTkLBh3m2CJBN6X8T5iZ8fTVYSBwHdI_h7yOpyK2OZt419u4/exec"

st.set_page_config(page_title="Kalpa Society Dashboard", page_icon="🏢", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    div[data-testid="stMetricValue"] { font-size: 1.8rem; color: #2E7D32; }
    .flat-row { border-bottom: 1px solid #eee; padding: 10px 0; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; white-space: pre-wrap; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏢 Kalpataru Apartment Flat Manager")

@st.cache_data(ttl=5)
def get_sheet_data(name):
    try:
        cb = int(time.time())
        r = requests.get(f"{API_URL}?sheet={name}&cb={cb}", timeout=10)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception as e:
        return None

# Load Data from Google Sheets
payments_2026 = get_sheet_data("Payments_2026")
payments_2027 = get_sheet_data("Payments_2027")
expenses = get_sheet_data("Expenses")
balance = get_sheet_data("Residual Balance")

if payments_2026 and expenses and balance:
    # 1. Financial Calculations
    prev_bal = float(balance[1][0]) if len(balance) > 1 else 0
    
    # Calculate 2026 Collections (Jan-Jul = ₹200, Aug-Dec = ₹300)
    total_2026 = 0
    for row in payments_2026[1:]:
        for col_idx, cell in enumerate(row[3:15], start=3):
            if "Paid" in str(cell):
                amt = 200 if col_idx < 10 else 300  # Index 10 is August
                total_2026 += amt

    # Calculate 2027 Collections (All months = ₹300)
    total_2027 = 0
    if payments_2027:
        for row in payments_2027[1:]:
            for cell in row[3:15]:
                if "Paid" in str(cell):
                    total_2027 += 300
            
    # Calculate Total Expenses
    total_exp = 0
    for row in expenses[1:]:
        try:
            if len(row) > 3: total_exp += float(row[3])
        except:
            continue
    
    # 2. Top Summary Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Net Cash Available", f"₹{prev_bal + total_2026 + total_2027 - total_exp:,.2f}")
    m2.metric("2026 Collection", f"₹{total_2026:,.2f}")
    m3.metric("2027 Collection", f"₹{total_2027:,.2f}")
    m4.metric("Total Expenses", f"₹{total_exp:,.2f}")

    st.divider()

    # 3. Content Tabs
    tab_pay, tab_exp = st.tabs(["📊 Maintenance Collection Status", "💸 Expense Tracker"])

    with tab_pay:
        # Year, Month, and Search Filter
        c1, c2, c3 = st.columns([1, 1, 2])
        sel_year = c1.selectbox("Choose Year", ["2026", "2027"])
        months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
        sel_month = c2.selectbox("Choose Month", months)
        search = c3.text_input("Search Flat No or Name", "").lower()
        
        m_idx = months.index(sel_month) + 3 # Column D is index 3
        active_payments = payments_2027 if sel_year == "2027" and payments_2027 else payments_2026
        
        st.write(f"### Status for {sel_month} {sel_year}")
        
        # Table Header
        h1, h2, h3 = st.columns([1, 2, 2])
        h1.write("**Flat**")
        h2.write("**Resident**")
        h3.write("**Status**")
        st.write("---")
        
        for row in active_payments[1:]:
            f_no = str(row[0])
            name = str(row[1])
            status_text = str(row[m_idx]).strip() if len(row) > m_idx else ""
            
            if search and search not in f_no.lower() and search not in name.lower():
                continue

            with st.container():
                col1, col2, col3 = st.columns([1, 2, 2])
                col1.write(f"**{f_no}**")
                col2.write(name)
                
                if "Paid" in status_text:
                    col3.success(f"✅ {status_text}")
                elif status_text.upper() in ["NA", "N/A"]:
                    col3.info("⚪ Not Applicable")
                elif not status_text or status_text.upper() == "PENDING":
                    col3.error("❌ Pending")
                else:
                    col3.warning(status_text)
            st.markdown('<div class="flat-row"></div>', unsafe_allow_html=True)

    with tab_exp:
        st.write("### Expense Details")
        if len(expenses) > 1:
            exp_list = []
            # Reverses list to show newest entries first
            for r in expenses[1:][::-1]:
                if len(r) >= 4:
                    exp_list.append({
                        "Date": str(r[0]),
                        "Description": r[2],
                        "Amount": f"₹{float(r[3]):,.2f}"
                    })
            st.table(exp_list)
        else:
            st.info("No expenses found in the 'Expenses' sheet.")

else:
    st.warning("Connecting to Google Sheets... If this takes too long, check your API URL.")
    time.sleep(2)
    st.rerun()