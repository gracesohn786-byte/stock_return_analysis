import streamlit as st
st.title("Introduction")
st.markdown("""
### Industry context
Agricultural equipment manufacturers are exposed to conditions in the farm economy. Commodity prices can influence farm revenue and investment capacity, while borrowing costs affect equipment financing. Broad equity-market movements may also influence individual stock returns.

### Why these predictors?
- **Corn and Soybean:** indicators of agricultural commodity-market conditions and potential farm revenue.
- **10-year Treasury yield change (Rate):** a proxy for changes in the interest-rate environment.
- **S&P 500 return (SPX):** a measure of broad market performance.
- **Period:** distinguishes observations before 2020 from those beginning January 1, 2020.

### Study objective
The study evaluates the association between these variables and the daily stock returns of Deere & Company and AGCO Corporation from January 2015 through October 2026. It also compares the two firms and tests whether their relationships changed after 2020.

### Expected relationships
The report hypothesizes positive associations for Corn, Soybean, and SPX, and a negative association for increases in interest rates. These are empirical hypotheses; the direction and statistical significance are evaluated using the fitted models.
""")
st.caption("The analysis is associational and does not establish that movements in commodity prices or interest rates cause stock returns.")
