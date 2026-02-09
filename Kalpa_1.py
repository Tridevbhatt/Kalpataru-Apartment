import streamlit as st
import requests
import time

# --- CONFIGURATION ---
API_URL = "https://script.google.com/macros/s/AKfycbxCPR7EbEdm8PGVO5phLTkLBh3m2CJBN6X8T5iZ8fTVYSBwHdI_h7yOpyK2OZt419u4/exec"
MNT_AMT = 200

st.set_page_config(page_title="Kalpa Society Dashboard", page_icon="🏢", layout="wide")

# Custom CSS for a professional look
st.markdown("""
    <style>
    div[data-testid="stMetricValue"] { font-size: 1.8rem; color: #2E7D32; }
    .flat-row { border-bottom: 1px solid #eee; padding: 10px 0; }
    .stTabs [data-baseweb="tab-list"] { gap: 24px; }
    .stTabs [data-baseweb="tab"] { height: 50px; white-space: pre-wrap; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

st.title("🏢 Kalpataru Apartment Flat Manager 2026")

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

# Load Data
payments = get_sheet_data("Payments_2026")
expenses = get_sheet_data("Expenses")
balance = get_sheet_data("Residual Balance")

if payments and expenses and balance:
    # 1. Financial Calculations
    prev_bal = float(balance[1][0]) if len(balance) > 1 else 0
    
    total_2026 = 0
    for row in payments[1:]:
        for cell in row[3:15]:
            if "Paid" in str(cell): 
                total_2026 += MNT_AMT
            
    total_exp = 0
    for row in expenses[1:]:
        try:
            if len(row) > 3: total_exp += float(row[3])
        except:
            continue
    
    # 2. Summary Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Net Cash Available", f"₹{prev_bal + total_2026 - total_exp:,.2f}")
    m2.metric("2026 Collection", f"₹{total_2026:,.2f}")
    m3.metric("Total Expenses", f"₹{total_exp:,.2f}")

    st.divider()

    # 3. Content Tabs
    tab_pay, tab_exp = st.tabs(["📊 Maintenance Collection Status", "💸 Expense Tracker"])

    with tab_pay:
        c1, c2 = st.columns([1, 2])
        months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
        sel_month = c1.selectbox("Choose Month", months)
        search = c2.text_input("Search Flat No or Name", "").lower()
        
        m_idx = months.index(sel_month) + 3
        st.write(f"### Status for {sel_month} 2026")
        
        h1, h2, h3 = st.columns([1, 2, 2])
        h1.write("**Flat**")
        h2.write("**Resident**")
        h3.write("**Status**")
        st.write("---")
        
        for row in payments[1:]:
            f_no, name = str(row[0]), str(row[1])
            status_text = str(row[m_idx]).strip()
            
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
            # FIX: Adjusting the slice to ensure Newest to Oldest display
            # If your sheet has newest at bottom, [::-1] puts them at top
            display_data = expenses[1:][::-1] 
            
            exp_list = []
            for r in display_data:
                if len(r) >= 4:
                    exp_list.append({
                        "Date": str(r[0]).strip(), # Preserves exact formatting
                        "Description": r[2],
                        "Amount": f"₹{float(r[3]):,.2f}"
                    })
            st.table(exp_list)
        else:
            st.info("No expenses found.")
else:
    st.warning("Connecting to Google Sheets... Please wait.")
    time.sleep(2)
    st.rerun()