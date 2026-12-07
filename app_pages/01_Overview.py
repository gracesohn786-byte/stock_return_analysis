import streamlit as st
from common import data_cached, models_cached

df = data_cached(); models = models_cached()
st.title("Data Analysis on Stock Returns of Deere & AGCO")
st.subheader("A Multiple Regression Analysis")
st.caption("Caleb Perron · Dhruv Patel · Natalie da Cunha · Grace Sohn | MATH 350 | Bridgewater State University")
st.markdown("This project examines whether agricultural commodity returns, interest-rate changes, and broader market performance help explain daily stock returns for Deere & Company (DE) and AGCO Corporation, and whether these relationships changed after 2020.")
cols = st.columns(4)
for col, label, value in zip(cols, ["Trading dates", "Companies", "Study start", "Study end"], [f"{df.Date.nunique():,}", "2", df.Date.min().strftime("%b %Y"), df.Date.max().strftime("%b %Y")]):
    col.metric(label, value)
st.divider()
st.markdown("### Research questions")
questions = [
    "How are Corn and Soybean prices associated with each company's daily stock returns?",
    "Are the Corn and Soybean coefficients statistically different within each company?",
    "Do Deere and AGCO have different sensitivities to the same economic predictors?",
    "How is Interest Rate associated with each company's daily stock returns?",
    "How is SPX associated with each company's daily stock returns?",
    "Did the predictor-return relationships change after 2020?",
]
for i, q in enumerate(questions, 1): st.markdown(f"**{i}.** {q}")
st.info("Navigate through the sections using the menu on the left. All statistical tables and figures are computed from the supplied Excel workbook in Python.")
