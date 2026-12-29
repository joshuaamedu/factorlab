# FactorLab V2
Educational quantitative equity research prototype. Run `pip install -r requirements.txt` then `streamlit run app.py`. Run `python -m pytest` for tests.

Modes: synthetic five-factor demonstration; real historical two-factor (12–1 momentum and negative trailing 12-month volatility); current five-factor snapshot (positive earnings yield, ROE, negative log market cap, momentum and low volatility); user-supplied point-in-time CSV (date,ticker,value,quality,momentum,size,low_vol,forward_return; higher factor values are preferred).

Yahoo Finance via yfinance is an unofficial data interface; availability, usage rights and quality are not guaranteed. Current fundamentals must never be used in historical backtests. Current snapshot combines current fundamentals with last completed month price signals; timestamps differ. Historical fixed present-day universe and complete-history filtering introduce survivorship and selection bias. Adjusted closes are revisable; execution at month-end is an approximation. Equal-weight universe benchmark is gross of costs. No claim of investment performance or institutional validation. Check data licensing before redistribution. Next steps: historical point-in-time fundamentals, delisting returns, sector neutralization, independent validation and execution lag.

V2.2: normalize provider schema and invalidate old fundamental cache; missing fundamentals remain missing.

## V3
Snapshot mode requires a contact email for SEC fair-access identification. SEC fallback uses annual net income and average beginning/end common stockholders equity (positive equity only); earnings yield uses current Yahoo market cap. Yahoo TTM metrics and SEC annual metrics may differ in reporting periods. No historical fundamental backtest is claimed. SEC access from cloud hosting may fail; missing data remains missing. Heatmaps are cross-sectional percentiles among eligible securities. Allocation is illustrative, not a trade recommendation.

## V4 risk lab
Enable the risk lab checkbox in either real-data mode. Long-only minimum variance and efficient frontier use monthly sample estimates on up to 20 currently ranked securities, in sample. Historical strategy risk uses backtest returns; snapshot risk uses retrospective equal-weight returns and is not a backtest. Historical VaR/CVaR and IID bootstrap scenarios are exploratory. Benchmark remains the supplied equal-weight universe, not S&P 500. Sector exposure and historical fundamentals are not implemented.

## V5 validation
Monthly rolling minimum-variance test with Ledoit-Wolf covariance, stock caps, SPY comparison, cost sensitivity and stress windows. Fixed current universe remains biased. Sector caps and historical fundamentals are not implemented. Run pytest locally.
