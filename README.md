# Deere & AGCO Stock Return Analysis — Streamlit

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app reads `stock_return.xlsx` from the project root. It cleans the duplicated all-zero rows, removes the opening observation without a prior-day return, builds the Before2020/2020Onward indicator, and refits the additive, interaction, and matched-date difference models in Python.

All coefficient inference uses Newey–West HAC covariance estimates with maxlags=5. The report's printed results are treated as reference values; displayed values are calculated from the workbook supplied with the project.
