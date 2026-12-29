import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

def walk_forward(prices, benchmark, lookback=36, cap=.15, cost_bps=10):
    p=prices.join(benchmark.rename('SPY'),how='inner').resample(pd.offsets.MonthEnd()).last()
    r=p.pct_change(fill_method=None).dropna(); assets=prices.columns; n=len(assets)
    if n*cap<1-1e-9 or len(r)<=lookback: raise ValueError('Insufficient assets for weight cap or insufficient history')
    previous=np.zeros(n); rows=[]; allocations=[]
    for i in range(lookback,len(r)):
        train=r.iloc[i-lookback:i][assets]; cov=LedoitWolf().fit(train).covariance_*12
        sol=minimize(lambda w:w@cov@w,np.ones(n)/n,jac=lambda w:2*cov@w,bounds=[(0,cap)]*n,constraints={'type':'eq','fun':lambda w:w.sum()-1},method='SLSQP',options={'ftol':1e-12})
        if not sol.success: raise ValueError(sol.message)
        w=sol.x; actual=r.iloc[i][assets].to_numpy(); gross=w@actual
        turnover=np.abs(w-previous).sum(); net=(1-turnover*cost_bps/10000)*(1+gross)-1
        rows.append([r.index[i],net,gross,r.iloc[i]['SPY'],turnover]); allocations.append(w)
        previous=w*(1+actual)/(1+gross)
    return pd.DataFrame(rows,columns=['date','strategy','gross','SPY','turnover']).set_index('date'),pd.DataFrame(allocations,index=r.index[lookback:],columns=assets)

def regression(bt):
    x=bt.SPY.to_numpy(); y=bt.strategy.to_numpy(); beta,alpha=np.linalg.lstsq(np.column_stack([x,np.ones(len(x))]),y,rcond=None)[0]
    return alpha*12,beta
