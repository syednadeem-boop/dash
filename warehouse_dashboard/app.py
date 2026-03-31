"""
Warehouse Leadership Dashboard — Main Entry Point
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from pathlib import Path

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Warehouse Leadership Dashboard",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp { background-color: #0f1117; }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #1a1d27;
        padding: 8px;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #252836;
        border-radius: 8px;
        color: #8b92a5;
        font-weight: 600;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #3b82f6 !important;
        color: white !important;
    }

    /* KPI Cards */
    .kpi-card {
        background: linear-gradient(135deg, #1e2130 0%, #252836 100%);
        border: 1px solid #2d3348;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        margin-bottom: 8px;
    }
    .kpi-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: #6b7280;
        margin-bottom: 6px;
        font-weight: 700;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 800;
        margin-bottom: 2px;
    }
    .kpi-sub {
        font-size: 11px;
        color: #6b7280;
    }
    .green  { color: #22c55e; }
    .amber  { color: #f59e0b; }
    .red    { color: #ef4444; }
    .blue   { color: #3b82f6; }

    /* Section headers */
    .section-header {
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #6b7280;
        font-weight: 700;
        border-bottom: 1px solid #2d3348;
        padding-bottom: 6px;
        margin: 20px 0 12px 0;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #1a1d27;
        border-right: 1px solid #2d3348;
    }

    /* Hide default streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Data loading (cached) ────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_all_data():
    """Load and lightly clean all four source tables."""
    t1 = pd.read_excel(DATA_DIR / "table1_shift_level.xlsx", parse_dates=["Date"])
    t2 = pd.read_excel(DATA_DIR / "table2_worker_level.xlsx", parse_dates=["Date"])
    t3 = pd.read_excel(DATA_DIR / "table3_weekly_warehouse.xlsx")
    t4 = pd.read_excel(DATA_DIR / "table4_cwm_cluster.xlsx")

    # Normalise column names — strip whitespace
    for df in [t1, t2, t3, t4]:
        df.columns = df.columns.str.strip()

    return t1, t2, t3, t4


# ── Load data ────────────────────────────────────────────────────────────────
try:
    t1, t2, t3, t4 = load_all_data()
    data_ok = True
except FileNotFoundError as e:
    st.error(f"❌ Data file not found: {e}\n\nMake sure all 4 Excel files are inside the `data/` folder.")
    data_ok = False
    st.stop()


# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding: 20px 0 10px 0;'>
    <h1 style='color: white; font-size: 28px; margin: 0; font-weight: 800;'>
        🏭 Warehouse Leadership Dashboard
    </h1>
    <p style='color: #6b7280; margin: 4px 0 0 0; font-size: 14px;'>
        Multi-level operational intelligence · Shift → Warehouse → Cluster
    </p>
</div>
""", unsafe_allow_html=True)


# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "🔵 Shift Incharge",
    "🟢 Warehouse Manager",
    "🟣 Cluster Warehouse Manager",
])

from tabs.shift_incharge     import render as render_shift
from tabs.warehouse_manager  import render as render_wm
from tabs.cwm                import render as render_cwm

with tab1:
    render_shift(t1, t2)

with tab2:
    render_wm(t3)

with tab3:
    render_cwm(t4)
