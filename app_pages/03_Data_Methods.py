import streamlit as st
from common import data_cached

df = data_cached()
st.title("Data and Methods")
st.markdown("### Data preparation")
st.markdown("The workbook contains daily closing prices and precomputed percentage returns for Deere, AGCO, Corn, Soybean, and the S&P 500, along with the 10-year Treasury yield. Duplicate all-zero rows are removed by Date and Company, and the opening observation without a prior-day return is excluded.")
st.code("Return (%) = (Current Close / Previous Close - 1) × 100\nRate = Current 10-year Treasury yield - Previous day's yield", language="text")
st.markdown("### Variables")
st.dataframe([
    {"Variable":"StockReturn", "Definition":"Daily percentage return of DE or AGCO"},
    {"Variable":"Corn", "Definition":"Daily percentage return of corn futures"},
    {"Variable":"Soybean", "Definition":"Daily percentage return of soybean futures"},
    {"Variable":"Rate", "Definition":"Daily change in the 10-year Treasury yield"},
    {"Variable":"SPX", "Definition":"Daily percentage return of the S&P 500"},
    {"Variable":"Period", "Definition":"Before2020 or 2020Onward"},
], use_container_width=True, hide_index=True)
st.markdown("### Regression specifications")
st.latex(r"R_t = \beta_0+\beta_1Corn_t+\beta_2Soybean_t+\beta_3Rate_t+\beta_4SPX_t+\beta_5Period_t+\epsilon_t")
st.markdown("The interaction model adds period-specific slope changes:")
st.latex(r"R_t=\beta_0+\beta_1Period_t+\sum_{j=1}^{4}\beta_{j+1}X_{jt}+\sum_{j=1}^{4}\gamma_j(Period_t\times X_{jt})+\epsilon_t")
st.markdown("### Inference")
st.markdown("OLS estimates are reported with Newey–West heteroskedasticity- and autocorrelation-consistent (HAC) standard errors using a maximum lag of 5. The joint interaction test evaluates whether all four post-2020 slope changes are zero.")
st.markdown("### Cleaned data preview")
st.dataframe(df.head(12), use_container_width=True)
st.caption(f"{len(df):,} cleaned company-date observations across {df.Date.nunique():,} trading dates. The report's stated 2,946 observations per company differs from the deduplicated workbook count; the app uses the rows retained by the documented cleaning rule.")
