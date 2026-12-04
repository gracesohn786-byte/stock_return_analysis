import streamlit as st
import pandas as pd
import altair as alt
from common import data_cached, company_picker, company_key

df = data_cached()
st.title("Exploratory Analysis")
choice = company_picker()
if choice == "Compare":
    selected = df.copy()
else:
    selected = df[df.Company == company_key(choice)].copy()

# Summary statistics
st.markdown("### Descriptive statistics")
summary_vars = ["StockReturn", "Corn", "Soybean", "Rate", "SPX"]
summary_rows=[]
for comp, d in selected.groupby("Company", observed=True):
    for v in summary_vars:
        x=d[v].dropna()
        summary_rows.append({"Company":comp,"Variable":v,"Mean":x.mean(),"Median":x.median(),"SD":x.std(),"Minimum":x.min(),"Maximum":x.max()})
st.dataframe(pd.DataFrame(summary_rows).round(4), use_container_width=True, hide_index=True)

st.markdown("### Closing-price trends")
price_options={"Deere close":"DE Close", "AGCO close":"AGCO Close", "Corn futures":"Corn Close", "Soybean futures":"Soybean Close", "S&P 500":"SPX Close", "10-year Treasury yield":"DGS10"}
price_label=st.selectbox("Select price or yield series", list(price_options))
price_col=price_options[price_label]
price_df=df.drop_duplicates("Date")[["Date",price_col]].dropna()
line=alt.Chart(price_df).mark_line().encode(x=alt.X("Date:T", title="Date"), y=alt.Y(f"{price_col}:Q", title=price_label), tooltip=["Date:T",alt.Tooltip(f"{price_col}:Q",format=".3f")]).properties(height=300)
marker=alt.Chart(pd.DataFrame({"Date":[pd.Timestamp("2020-01-01")]})).mark_rule(color="red",strokeDash=[5,4]).encode(x="Date:T")
st.altair_chart(line+marker, use_container_width=True)

st.markdown("### Stock-return distributions")
hist_data=selected[["Company","StockReturn"]].copy()
hist=alt.Chart(hist_data).mark_bar(opacity=.7).encode(x=alt.X("StockReturn:Q",bin=alt.Bin(maxbins=50),title="Daily return (%)"),y=alt.Y("count()",title="Frequency"),color=alt.Color("Company:N"),tooltip=["Company:N","count()"] ).properties(height=280)
st.altair_chart(hist, use_container_width=True)

st.markdown("### Return relationships")
predictor=st.selectbox("Compare stock return with", ["Corn","Soybean","Rate","SPX"])
sc=alt.Chart(selected).mark_circle(size=22,opacity=.35).encode(x=alt.X(f"{predictor}:Q",title=f"{predictor}"),y=alt.Y("StockReturn:Q",title="Stock return (%)"),color="Company:N",tooltip=["Date:T","Company:N",predictor,"StockReturn"]).properties(height=320)
st.altair_chart(sc, use_container_width=True)

st.markdown("### Correlation matrices")
for comp, d in selected.groupby("Company", observed=True):
    corr=d[["StockReturn","Corn","Soybean","Rate","SPX"]].corr().stack().reset_index()
    corr.columns=["Variable 1","Variable 2","Correlation"]
    heat=alt.Chart(corr).mark_rect().encode(x="Variable 1:N",y="Variable 2:N",color=alt.Color("Correlation:Q",scale=alt.Scale(scheme="redblue",domain=[-1,1])),tooltip=["Variable 1","Variable 2",alt.Tooltip("Correlation:Q",format=".3f")]).properties(title=f"{comp} correlation matrix",height=250)
    st.altair_chart(heat, use_container_width=True)
