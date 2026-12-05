import streamlit as st
from analysis import load_data

st.set_page_config(page_title="Deere & AGCO | Stock Return Analysis", page_icon="📈", layout="wide")

@st.cache_data
def get_data():
    return load_data()

pages = [
    st.Page("app_pages/01_Overview.py", title="Overview", default=True),
    st.Page("app_pages/02_Introduction.py", title="Introduction"),
    st.Page("app_pages/03_Data_Methods.py", title="Data & Methods"),
    st.Page("app_pages/04_Exploratory_Analysis.py", title="Exploratory Analysis"),
    st.Page("app_pages/05_Regression_Results.py", title="Regression Results"),
    st.Page("app_pages/06_Diagnostics_Conclusions.py", title="Diagnostics & Conclusions"),
]
pg = st.navigation(pages)
st.sidebar.caption("MATH 350 · Bridgewater State University")
st.sidebar.caption("Daily data · January 2015–October 2026")
pg.run()
