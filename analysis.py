"""Data preparation, regression models, robust inference, and diagnostics."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan, acorr_breusch_godfrey, het_white, linear_reset
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.stattools import jarque_bera

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "stock_return.xlsx"
PREDICTORS = ["Corn", "Soybean", "Rate", "SPX", "Period"]
NUMERIC = ["StockReturn", "Corn", "Soybean", "Rate", "SPX"]


def load_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Load the workbook and remove its all-zero duplicate rows.

    The supplied workbook has two rows for most Date/Company combinations:
    one populated observation and one all-zero duplicate. Keep the populated
    observation and omit the initial date, which has no prior-day return.
    """
    df = pd.read_excel(path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Company"] = df["Company"].astype(str).str.strip().str.upper()
    # Retain a row if any calculated return/change is nonzero.
    signal_cols = ["StockReturn", "Corn", "Soybean", "SPX", "Rate"]
    for col in signal_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["_signal"] = df[signal_cols].abs().sum(axis=1)
    df = (df.sort_values(["Date", "Company", "_signal"], ascending=[True, True, False])
            .drop_duplicates(["Date", "Company"], keep="first")
            .drop(columns="_signal"))
    # The opening date has zero returns because lagged prices are unavailable.
    df = df.loc[df[signal_cols].abs().sum(axis=1) > 0].copy()
    df["Period"] = np.where(df["Date"] < pd.Timestamp("2020-01-01"), "Before2020", "2020Onward")
    df["Period"] = pd.Categorical(df["Period"], categories=["Before2020", "2020Onward"], ordered=True)
    return df.sort_values(["Date", "Company"]).reset_index(drop=True)


def _fit_models(df: pd.DataFrame) -> dict:
    models = {}
    for company in ["DE", "AGCO"]:
        d = df.loc[df.Company == company].copy()
        additive = smf.ols("StockReturn ~ Corn + Soybean + Rate + SPX + C(Period, Treatment(reference='Before2020'))", data=d).fit()
        interaction = smf.ols("StockReturn ~ C(Period, Treatment(reference='Before2020')) * (Corn + Soybean + Rate + SPX)", data=d).fit()
        models[company] = {"data": d, "additive": additive, "interaction": interaction,
                           "additive_hac": additive.get_robustcov_results(cov_type="HAC", maxlags=5, use_correction=True, use_t=True),
                           "interaction_hac": interaction.get_robustcov_results(cov_type="HAC", maxlags=5, use_correction=True, use_t=True)}
    # Matched-date difference model
    wide = df.pivot_table(index="Date", columns="Company", values="StockReturn", aggfunc="first").dropna(subset=["DE", "AGCO"])
    shared = df.loc[df.Company.eq("DE"), ["Date", "Corn", "Soybean", "Rate", "SPX", "Period"]].drop_duplicates("Date")
    comparison = shared.merge(wide.reset_index(), on="Date", how="inner")
    comparison["Difference"] = comparison["DE"] - comparison["AGCO"]
    diff = smf.ols("Difference ~ Corn + Soybean + Rate + SPX + C(Period, Treatment(reference='Before2020'))", data=comparison).fit()
    models["comparison"] = {"data": comparison, "model": diff,
                             "hac": diff.get_robustcov_results(cov_type="HAC", maxlags=5, use_correction=True, use_t=True)}
    return models


def fit_models(df: pd.DataFrame) -> dict:
    return _fit_models(df)


def coefficient_table(model, robust=None) -> pd.DataFrame:
    """Tidy conventional or HAC coefficient output."""
    res = robust if robust is not None else model
    names = model.model.exog_names
    return pd.DataFrame({
        "Variable": names,
        "Estimate": np.asarray(model.params),
        "Std. Error": np.asarray(res.bse),
        "t-value": np.asarray(res.tvalues),
        "p-value": np.asarray(res.pvalues),
        "CI Lower": np.asarray(res.conf_int())[:, 0],
        "CI Upper": np.asarray(res.conf_int())[:, 1],
    })


def fit_statistics(model) -> dict:
    return {"Observations": int(model.nobs), "R-squared": model.rsquared,
            "Adjusted R-squared": model.rsquared_adj, "F-statistic": model.fvalue,
            "Model p-value": model.f_pvalue, "Residual standard error": np.sqrt(model.mse_resid)}


def partial_r2(model, data: pd.DataFrame, company: str) -> pd.DataFrame:
    full = model.rsquared
    rows = []
    for variable in ["Corn", "Soybean", "Rate", "SPX", "Period"]:
        reduced_formula = "StockReturn ~ " + " + ".join(v for v in ["Corn", "Soybean", "Rate", "SPX", "C(Period, Treatment(reference='Before2020'))"] if not (v == "C(Period, Treatment(reference='Before2020'))" and variable == "Period") and v != variable)
        reduced = smf.ols(reduced_formula, data=data).fit()
        rows.append({"Predictor": variable, "Incremental R-squared": full - reduced.rsquared})
    return pd.DataFrame(rows)


def wald_test(model, robust, hypothesis: str) -> dict:
    test = model.wald_test(hypothesis, cov_p=robust.cov_params(), use_f=True, scalar=True)
    return {"F-statistic": float(test.statistic), "p-value": float(test.pvalue),
            "df_num": int(test.df_num), "df_denom": int(test.df_denom)}


def joint_interaction_test(model, robust) -> dict:
    terms = ["C(Period, Treatment(reference='Before2020'))[T.2020Onward]:Corn = 0",
             "C(Period, Treatment(reference='Before2020'))[T.2020Onward]:Soybean = 0",
             "C(Period, Treatment(reference='Before2020'))[T.2020Onward]:Rate = 0",
             "C(Period, Treatment(reference='Before2020'))[T.2020Onward]:SPX = 0"]
    return wald_test(model, robust, ", ".join(terms))


def corn_soybean_test(model, robust) -> dict:
    return wald_test(model, robust, "Corn = Soybean")


def diagnostics(model, data: pd.DataFrame) -> dict:
    resid = model.resid
    bp = het_breuschpagan(resid, model.model.exog)
    bg = acorr_breusch_godfrey(model, nlags=5)
    jb = jarque_bera(resid)
    reset = linear_reset(model, power=2, use_f=True)
    vif_rows = []
    exog = pd.DataFrame(model.model.exog, columns=model.model.exog_names)
    for i, name in enumerate(exog.columns):
        if name.lower() in ["intercept", "const"]:
            continue
        vif_rows.append({"Predictor": name, "VIF": variance_inflation_factor(exog.values, i)})
    return {"bp": {"Statistic": bp[0], "p-value": bp[1], "df": int(model.df_model)},
            "bg": {"Statistic": bg[0], "p-value": bg[1], "df": 5},
            "jb": {"Statistic": jb[0], "p-value": jb[1], "df": 2},
            "reset": {"Statistic": float(reset.fvalue), "p-value": float(reset.pvalue)},
            "vif": pd.DataFrame(vif_rows), "fitted": model.fittedvalues, "resid": resid}
