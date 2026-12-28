import numpy as np
import pandas as pd
FACTORS=['value','quality','momentum','size','low_vol']

def rank(frame, weights=None):
    weights=pd.Series(weights or dict.fromkeys(FACTORS,1),dtype=float).reindex(FACTORS)
    if weights.isna().any() or (weights<0).any() or weights.sum()<=0: raise ValueError('Invalid weights')
    active=weights[weights>0].index.tolist()
    x=frame.dropna(subset=active).copy()
    scores=x[active].rank(pct=True)*100
    x['score']=scores.mul(weights[active]/weights.sum()).sum(axis=1)
    return x.sort_values('score',ascending=False)

def synthetic(seed=42,n=100,months=84):
    rng=np.random.default_rng(seed); dates=pd.date_range('2019-01-31',periods=months,freq=pd.offsets.MonthEnd()); tickers=[f'SIM{i:03}' for i in range(n)]
    latent=rng.normal(size=(months,n,5)); market=rng.normal(.005,.04,months)
    rows=[]
    for t,date in enumerate(dates):
        for j,ticker in enumerate(tickers):
            vals=latent[t,j]; ret=np.nan if t==months-1 else np.clip(market[t+1]+.002*vals.mean()+rng.normal(0,.07),-.95,None)
            rows.append([date,ticker,*vals,ret])
    return pd.DataFrame(rows,columns=['date','ticker',*FACTORS,'forward_return'])

def backtest(panel,top=25,cost_bps=10,weights=None):
    previous=pd.Series(dtype=float); rows=[]
    for date,g in panel.groupby('date',sort=True):
        if g.forward_return.isna().all(): continue
        if g.ticker.duplicated().any(): raise ValueError('Duplicate ticker/date')
        selected=rank(g,weights).head(top).set_index('ticker')
        if selected.empty or selected.forward_return.isna().any() or g.forward_return.isna().any(): raise ValueError('Missing realized returns; resolve delistings before testing')
        target=pd.Series(1/len(selected),index=selected.index)
        ix=target.index.union(previous.index); turnover=(target.reindex(ix,fill_value=0)-previous.reindex(ix,fill_value=0)).abs().sum()
        gross=(target*selected.forward_return).sum(); cost=turnover*cost_bps/10000
        net=(1-cost)*(1+gross)-1
        rows.append([date,net,g.forward_return.mean(),turnover])
        previous=target*(1+selected.forward_return)/(1+gross)
    out=pd.DataFrame(rows,columns=['signal_date','strategy','benchmark','turnover']).set_index('signal_date'); out['strategy_nav']=(1+out.strategy).cumprod(); out['benchmark_nav']=(1+out.benchmark).cumprod(); return out

def metrics(r):
    nav=(1+r).cumprod(); peak=nav.cummax().clip(lower=1); vol=r.std()*np.sqrt(12)
    return {'CAGR':nav.iloc[-1]**(12/len(r))-1,'Volatility':vol,'Sharpe (0% RF)':r.mean()*12/vol if vol else np.nan,'Max drawdown':(nav/peak-1).min()}
