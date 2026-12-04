import streamlit as st
from analysis import load_data

st.set_page_config(page_title="Deere & AGCO | Stock Return Analysis", page_icon="📈", layout="wide")

@st.cache_data
def get_data():
    return load_data()

pages = [
    st.Page("app_pages/01_Overview.py", title="Overview", icon="🏠", default=True),
    st.Page("app_pages/02_Introduction.py", title="Introduction", icon="🌾"),
    st.Page("app_pages/03_Data_Methods.py", title="Data & Methods", icon="🧮"),
    st.Page("app_pages/04_Exploratory.py", title="Exploratory Analysis", icon="📊"),
    st.Page("app_pages/05_Regression.py", title="Regression Results", icon="📉"),
    st.Page("app_pages/06_Diagnostics_Conclusions.py", title="Diagnostics & Conclusions", icon="🔍"),
]
pg = st.navigation(pages)
st.sidebar.caption("MATH 350 · Bridgewater State University")
st.sidebar.caption("Daily data · January 2015–October 2026")
pg.run()
