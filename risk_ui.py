import streamlit as st
import pandas as pd
from risk import optimize,tail_risk,simulate,rolling_sharpe

def show_risk(p, latest, active, top, bt=None):
    st.header('Portfolio management / risk lab')
    st.caption('Exploratory analytics. Optimization uses historical estimates; no out-of-sample performance is claimed.')
    names=latest.head(min(top,20)).ticker.tolist()
    r=p[names].resample(pd.offsets.MonthEnd()).last().pct_change(fill_method=None).dropna()
    w,front=optimize(r)
    st.subheader('Long-only minimum variance allocation'); st.bar_chart(w)
    st.subheader('Efficient frontier'); st.scatter_chart(front,x='Volatility',y='Expected return')
    st.caption('Annualized arithmetic mean and sample covariance; fully invested, no shorting. Up to 20 top-ranked names. In-sample only.')
    st.subheader('Factor rank correlations'); st.dataframe(latest[active].corr(method='spearman').style.background_gradient(cmap='RdBu',vmin=-1,vmax=1))
    series=bt.strategy if bt is not None else r.mean(axis=1)
    st.caption('Risk series: '+('historical strategy monthly returns' if bt is not None else 'retrospective equal-weight monthly returns of current selections (look-ahead selection; not a backtest)'))
    q,c=tail_risk(series); a,b=st.columns(2); a.metric('Monthly historical VaR (95%)',f'{q:.2%}'); b.metric('Monthly historical CVaR (95%)',f'{c:.2%}')
    st.caption('Loss convention: positive means loss. Empirical tail estimates are unstable in small samples.')
    st.subheader('Rolling 12-month Sharpe (zero risk-free rate)'); st.line_chart(rolling_sharpe(series))
    st.subheader('Monte Carlo bootstrap: 12 months'); st.line_chart(simulate(series)); st.caption('2,000 IID monthly resamples; ignores serial dependence and regime changes. Not a forecast.')
    st.download_button('Download optimized weights',w.to_csv(),'optimized_weights.csv')
    st.download_button('Download risk research summary',f'FactorLab V4 exploratory research\nMonthly VaR: {q:.4f}\nMonthly CVaR: {c:.4f}\nObservations: {len(series)}\nIn-sample estimates; survivor bias; not investment advice.\n','risk_summary.txt')
