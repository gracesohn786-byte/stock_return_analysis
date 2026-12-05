import streamlit as st
from analysis import load_data, fit_models

@st.cache_data
def data_cached():
    return load_data()

@st.cache_resource
def models_cached():
    return fit_models(data_cached())

def company_picker(key="company"):
    options = ["Deere (DE)", "AGCO", "Compare"]
    if key not in st.session_state:
        st.session_state[key] = "Compare"
    return st.segmented_control("Company", options, key=key, default=st.session_state[key],
                                selection_mode="single")

def company_key(choice):
    return {"Deere (DE)": "DE", "AGCO": "AGCO"}.get(choice)

def fmt_p(x):
    if x < 0.001:
        return "<0.001"
    return f"{x:.4f}"
