# FactorLab
Educational multi-factor equity research prototype. Default data is synthetic; no actual alpha or historical market performance is claimed.

## Run locally or in Replit
Use a Python project, upload these files, then run:
```
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```
For Streamlit Community Cloud, push the files to GitHub and select app.py as the entry point. Hosting availability and pricing vary.

## Methodology
Monthly cross-sectional percentile ranks, weighted equally by default. All five input columns must be oriented so higher is better. Select the top N stocks, equal-weight, rebalance monthly, charge cost per dollar traded including initial entry and account for weight drift. Benchmark is the gross equal-weight universe. Sharpe assumes zero risk-free rate. No liquidation cost at the final observation.

## Real data CSV contract
Columns: date,ticker,value,quality,momentum,size,low_vol,forward_return. One row per security per month-end. Example definitions: value = earnings yield; quality = ROIC; momentum = trailing 12-month return excluding most recent month; size = negative log market cap; low_vol = negative trailing return volatility. Use only data published by signal date. forward_return is the subsequent monthly total return, including delisting returns; leave the final entire month blank. Use a historically valid universe, adjusted returns and consistent currency. Do not use today's index constituents retrospectively. Missing realized returns are rejected. Raw factor definitions, vendor provenance, sector controls, walk-forward research and data validation remain future work. The app does not fetch live data.

## Tests
`python -m pytest -q`

## Next milestones
Acquire licensed or public point-in-time data; document filing availability and corporate actions; implement sector neutralization and factor attribution; compare against an investable benchmark; reserve a final out-of-sample period. Do not report synthetic returns as investment results.
