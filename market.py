import numpy as np
import pandas as pd

UNIVERSE='AAPL MSFT NVDA AMZN GOOGL META JPM BAC WFC GS MS V MA AXP UNH JNJ PFE MRK ABBV LLY XOM CVX COP SLB CAT DE HON GE UPS FDX WMT COST TGT HD LOW MCD SBUX NKE PG KO PEP CL DIS NFLX CMCSA T VZ IBM ORCL CRM ADBE AMD INTC QCOM TXN AMAT MU CSCO ACN LIN APD NEM FCX DUK SO NEE AEP AMGN GILD BMY MDT ABT TMO DHR ISRG SPGI MCO BLK SCHW C USB PNC BK RTX LMT GD NOC UNP CSX NSC MAR HLT BKNG TJX ROST EL GIS KMB MDLZ'.split()

def price_panel(prices):
    # Monthly last observed adjusted close; exclude incomplete current month upstream.
    p=prices.sort_index().resample(pd.offsets.MonthEnd()).last()
    r=p.pct_change(fill_method=None)
    momentum=p.shift(1)/p.shift(12)-1
    low_vol=-r.rolling(12,min_periods=12).std()*np.sqrt(12)
    forward=p.shift(-1)/p-1
    frames=[]
    for t in p.columns:
        frames.append(pd.DataFrame({'date':p.index,'ticker':t,'momentum':momentum[t].values,'low_vol':low_vol[t].values,'forward_return':forward[t].values}))
    return pd.concat(frames,ignore_index=True).dropna(subset=['momentum','low_vol'])

def download_prices(tickers,start):
    import yfinance as yf
    end=pd.Timestamp.now(tz='UTC').tz_localize(None).replace(day=1).normalize()
    raw=yf.download(tickers,start=start,end=end.strftime('%Y-%m-%d'),auto_adjust=True,progress=False,threads=False)
    if raw.empty: raise ValueError('No prices returned by Yahoo Finance.')
    p=raw['Close']; p=p.to_frame(tickers[0]) if isinstance(p,pd.Series) else p
    p.index=pd.to_datetime(p.index).tz_localize(None)
    # Fixed complete-history subset; explicitly survivor/availability biased.
    missing=[t for t in tickers if t not in p or p[t].isna().any()]
    p=p.drop(columns=missing,errors='ignore')
    if p.shape[1]<5: raise ValueError('Fewer than five complete price histories returned.')
    return p,missing

def normalize_snapshot(frame, tickers):
    columns=["ticker","value","quality","size","diagnostic"]
    out=frame.reindex(columns=columns).dropna(subset=["ticker"]).drop_duplicates("ticker")
    out=out.set_index("ticker").reindex(list(tickers)).rename_axis("ticker").reset_index()
    for col in columns[1:4]:
        out[col]=pd.to_numeric(out[col],errors="coerce").replace([np.inf,-np.inf],np.nan)
    out["diagnostic"]=out["diagnostic"].fillna("Provider diagnostic unavailable")
    return out

def snapshot(tickers):
    import yfinance as yf
    rows=[]
    for t in tickers:
        obj=yf.Ticker(t); errors=[]; x={}
        try: x=obj.info or {}
        except Exception as e: errors.append('info: '+str(e)[:150])
        cap=x.get('marketCap'); pe=x.get('trailingPE'); roe=x.get('returnOnEquity')
        if not cap:
            try: cap=obj.fast_info['market_cap']
            except Exception as e: errors.append('fast_info: '+str(e)[:150])
        def number(v):
            try: return float(v) if np.isfinite(float(v)) else np.nan
            except (TypeError,ValueError): return np.nan
        cap,pe,roe=map(number,(cap,pe,roe))
        rows.append({'ticker':t,'value':1/pe if pe>0 else np.nan,'quality':roe,'size':-np.log(cap) if cap>0 else np.nan,'diagnostic':'; '.join(errors) or 'Check missing fields'})
    return normalize_snapshot(pd.DataFrame(rows),tickers)

def hybrid_snapshot(tickers, contact):
    from sec_data import SECClient, annual_metrics
    f=snapshot(tickers); client=SECClient(contact)
    f['source']='Yahoo Finance'; f['fiscal_end']=''
    for i,row in f.iterrows():
        if pd.notna(row.value) and pd.notna(row.quality):
            f.loc[i,'diagnostic']='Complete fundamentals'; continue
        try:
            income,roe,end=annual_metrics(client.facts(row.ticker))
            cap=np.exp(-row['size']) if pd.notna(row['size']) else np.nan
            # Use consistent annual SEC measures together, not a mixed TTM pair.
            f.loc[i,'value']=income/cap if income>0 and cap>0 else np.nan
            f.loc[i,'quality']=roe
            f.loc[i,'source']='SEC annual filings + Yahoo market cap'
            f.loc[i,'fiscal_end']=end or ''
            f.loc[i,'diagnostic']='Complete fundamentals' if pd.notna(f.loc[i,'value']) and pd.notna(roe) and pd.notna(row['size']) else 'Missing or nonpositive annual inputs'
        except Exception as e:
            f.loc[i,'diagnostic']='SEC fallback: '+str(e)[:180]
    return f
