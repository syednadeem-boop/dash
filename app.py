"""
Warehouse Leadership Dashboard — Main Entry Point
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from utils.theme import get_global_css

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KAIZEN DASHBOARD",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject CSS ────────────────────────────────────────────────────────────────
st.markdown(get_global_css(), unsafe_allow_html=True)

# ── Data loading (cached) ────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_all_data():
    t1 = pd.read_excel(DATA_DIR / "table1_shift_level.xlsx",    parse_dates=["Date"])
    t2 = pd.read_excel(DATA_DIR / "table2_worker_level.xlsx",   parse_dates=["Date"])
    t3 = pd.read_excel(DATA_DIR / "table3_weekly_warehouse.xlsx")
    t4 = pd.read_excel(DATA_DIR / "table4_cwm_cluster.xlsx")
    for df in [t1, t2, t3, t4]:
        df.columns = df.columns.str.strip()
    return t1, t2, t3, t4

try:
    t1, t2, t3, t4 = load_all_data()
except FileNotFoundError as e:
    st.error(f"❌ Data file not found: {e}\n\nMake sure all 4 Excel files are inside the `data/` folder.")
    st.stop()

# ── Dashboard header ──────────────────────────────────────────────────────────
st.markdown("""
<div class='dash-header'>
    <div class='dash-title'>🏭 KAIZEN DASHBOARD</div>
    <div class='dash-subtitle'>Multi-Level Intelligence &nbsp;·&nbsp; Shift → Warehouse → Cluster</div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "⬡  SHIFT INCHARGE",
    "⬡  WAREHOUSE MANAGER",
    "⬡  CLUSTER MANAGER",
    "⬡  ABOUT & METHODOLOGY",
])

from tabs.shift_incharge    import render as render_shift
from tabs.warehouse_manager import render as render_wm
from tabs.cwm               import render as render_cwm
from tabs.about             import render as render_about

with tab1:
    render_shift(t1, t2)

with tab2:
    render_wm(t3)

with tab3:
    render_cwm(t4)

with tab4:
    render_about()