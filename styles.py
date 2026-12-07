
import streamlit as st


def apply_styles():

    st.markdown("""
    <style>

    /* Main application background */
    .stApp {
        background: linear-gradient(
            135deg, #0B1421, #101E2E
        );
    }

    /* Main page spacing */
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Main headings */
    h1 {
        font-size: 42px !important;
        font-weight: 800 !important;
        letter-spacing: -1.5px;
    }

    h2 {
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0D1928;
        border-right: 1px solid #26384A;
    }

    /* All buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        min-height: 52px;
        border-radius: 12px;
        font-weight: 600;
        border: 1px solid #34465A;
        transition: all 0.2s ease;
    }

    .stButton > button p,
    .stFormSubmitButton > button p {
        font-size: 16px;
    }

    /* Button hover effect */
    .stButton > button:hover {
        border-color: #34D399;
        color: #34D399;
        transform: translateY(-2px);
        box-shadow: 0 4px 15px #10B98120;
    }

    /* Primary buttons */
    button[kind="primary"] {
        background-color: #10B981;
        color: #071A13;
        border: none;
    }

    button[kind="primary"]:hover {
        background-color: #34D399;
        color: #071A13;
    }

    /* Disabled buttons */
    .stButton > button:disabled {
        opacity: 0.45;
        transform: none;
        box-shadow: none;
    }

    /* Input fields */
    .stTextInput input,
    .stNumberInput input {
        min-height: 48px;
        font-size: 16px;
    }

    /* Bordered containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #142233;
        border: 1px solid #26384A;
        border-radius: 14px;
        padding: 18px;
    }

    [data-testid="stMetricValue"] {
        font-weight: 700;
    }

    /* Progress bars */
    .stProgress > div > div > div > div {
        background-color: #10B981;
    }

    /* Notifications */
    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab"] {
        font-weight: 600;
        font-size: 16px;
        padding: 12px 20px;
    }

    /* Sidebar navigation */
    [data-testid="stSidebar"] .stRadio label {
        padding: 8px 10px;
        border-radius: 8px;
        transition: background-color 0.2s;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background-color: #1C3042;
    }

    </style>
    """, unsafe_allow_html=True)
