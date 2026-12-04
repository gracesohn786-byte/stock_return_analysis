import streamlit as st
import pandas as pd
import altair as alt
from common import models_cached, company_picker, company_key, fmt_p
from analysis import coefficient_table, fit_statistics, partial_r2, joint_interaction_test, corn_soybean_test

models=models_cached()
st.title("Regression Results")
choice=company_picker()
companies=["DE","AGCO"] if choice=="Compare" else [company_key(choice)]

for comp in companies:
    m=models[comp]
    st.header("Deere (DE)" if comp=="DE" else "AGCO")
    st.markdown("#### Additive model — Newey–West inference")
    coef=coefficient_table(m["additive"],m["additive_hac"])
    st.dataframe(coef.round(5),use_container_width=True,hide_index=True)
    fit=fit_statistics(m["additive"])
    c=st.columns(5)
    for col,(k,v) in zip(c,[("Observations",fit["Observations"]),("R²",fit["R-squared"]),("Adjusted R²",fit["Adjusted R-squared"]),("F-statistic",fit["F-statistic"]),("Model p-value",fit["Model p-value"])]):
        col.metric(k, f"{v:,}" if k=="Observations" else (f"{v:.3f}" if k!="Model p-value" else fmt_p(v)))
    st.markdown("#### Interaction model — Newey–West inference")
    icoef=coefficient_table(m["interaction"],m["interaction_hac"])
    st.dataframe(icoef.round(5),use_container_width=True,hide_index=True)
    st.markdown("#### Incremental explanatory power")
    pr2=partial_r2(m["additive"],m["data"],comp)
    st.dataframe(pr2.round(6),use_container_width=True,hide_index=True)
    bar=alt.Chart(pr2).mark_bar().encode(x=alt.X("Incremental R-squared:Q",title="Decrease in R² when predictor is removed"),y=alt.Y("Predictor:N",sort="-x"),tooltip=["Predictor",alt.Tooltip("Incremental R-squared:Q",format=".6f")]).properties(height=190)
    st.altair_chart(bar,use_container_width=True)
    corn=corn_soybean_test(m["additive"],m["additive_hac"])
    joint=joint_interaction_test(m["interaction"],m["interaction_hac"])
    t1,t2=st.columns(2)
    t1.metric("Corn = Soybean: p-value",fmt_p(corn["p-value"]))
    t1.caption(f"F({corn['df_num']}, {corn['df_denom']}) = {corn['F-statistic']:.4f}")
    t2.metric("Joint post-2020 interactions: p-value",fmt_p(joint["p-value"]))
    t2.caption(f"F({joint['df_num']}, {joint['df_denom']}) = {joint['F-statistic']:.4f}")
    st.divider()

st.header("Direct comparison: Deere minus AGCO")
diff=models["comparison"]
diff_table=coefficient_table(diff["model"],diff["hac"])
st.dataframe(diff_table.round(5),use_container_width=True,hide_index=True)
st.caption("A coefficient in this model represents the difference between Deere's and AGCO's response to a one-unit change in the predictor, holding the other variables constant.")
