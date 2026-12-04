import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from scipy import stats
from common import models_cached
from analysis import diagnostics

models=models_cached()
st.title("Diagnostics and Conclusions")
st.markdown("### Regression diagnostics")
rows=[]
for comp in ["DE","AGCO"]:
    m=models[comp]["additive"]
    d=diagnostics(m,models[comp]["data"])
    for label,key in [("Breusch–Pagan (heteroskedasticity)","bp"),("Breusch–Godfrey, lag 5 (autocorrelation)","bg"),("Jarque–Bera (normality)","jb"),("Ramsey RESET (functional form)","reset")]:
        rows.append({"Company":comp,"Test":label,"Statistic":d[key]["Statistic"],"p-value":d[key]["p-value"]})
    with st.expander(f"{comp}: VIF and residual plots",expanded=(comp=="DE")):
        st.markdown("**Variance inflation factors**")
        st.dataframe(d["vif"].round(3),use_container_width=True,hide_index=True)
        resid_df=pd.DataFrame({"Fitted":d["fitted"],"Residual":d["resid"]})
        resid_chart=alt.Chart(resid_df).mark_circle(size=25,opacity=.55).encode(x=alt.X("Fitted:Q"),y=alt.Y("Residual:Q"),tooltip=["Fitted","Residual"]).properties(title=f"{comp}: residuals versus fitted",height=260)
        zero=alt.Chart(pd.DataFrame({"y":[0]})).mark_rule(color="red",strokeDash=[5,4]).encode(y="y:Q")
        st.altair_chart(resid_chart+zero,use_container_width=True)
        # Q-Q plot based on standardized residuals
        z=(d["resid"]-np.mean(d["resid"]))/np.std(d["resid"],ddof=1)
        theoretical=np.sort(stats.norm.ppf((np.arange(1,len(z)+1)-.5)/len(z)))
        sample=np.sort(z)
        qq=pd.DataFrame({"Theoretical quantile":theoretical,"Standardized residual":sample})
        qqchart=alt.Chart(qq).mark_circle(size=20,opacity=.6).encode(x="Theoretical quantile:Q",y="Standardized residual:Q").properties(title=f"{comp}: normal Q–Q plot",height=260)
        lo=min(theoretical.min(),sample.min()); hi=max(theoretical.max(),sample.max())
        ref=alt.Chart(pd.DataFrame({"x":[lo,hi],"y":[lo,hi]})).mark_line(color="red").encode(x="x:Q",y="y:Q")
        st.altair_chart(qqchart+ref,use_container_width=True)

st.dataframe(pd.DataFrame(rows).round(5),use_container_width=True,hide_index=True)
st.caption("At a 5% significance level, p-values below 0.05 indicate evidence against the corresponding diagnostic null hypothesis. Newey–West standard errors are used for coefficient inference; they do not remove heteroskedasticity or autocorrelation from the residuals.")

st.markdown("### Main conclusions")
st.markdown("""
- **Broad market performance is the dominant explanatory variable.** SPX has the largest incremental contribution to R-squared for both companies.
- **Commodity returns contribute less than SPX.** Corn and Soybean are positively associated with returns in the additive model; their coefficients are not statistically distinguishable from each other within either company based on the HAC tests.
- **Interest-rate changes are positively associated in the fitted additive models.** This is an empirical association and differs from the negative direction hypothesized in the report.
- **No overall post-2020 slope shift is established.** The four interaction terms are not jointly significant for either company using Newey–West covariance estimates.
- **The SPX sensitivity differs between the firms.** The direct Deere-minus-AGCO difference model identifies a statistically significant negative SPX coefficient.
- **Diagnostics motivate robust inference.** Heteroskedasticity and nonnormal residuals are present; AGCO also shows evidence of serial correlation in the reported Breusch–Godfrey test.
""")
st.warning("Corrections to the written report: the joint interaction-test p-values (0.1088 for DE and 0.2642 for AGCO) are not below 0.05, so the correct decision is to fail to reject the null. The Corn coefficient is significant in both additive models in the supplied R results. The app recomputes tests from the workbook rather than hard-coding report conclusions.")
