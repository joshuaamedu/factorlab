import numpy as np
import pandas as pd
from scipy.optimize import minimize

def optimize(returns, points=20):
    r=returns.dropna(); n=r.shape[1]
    if len(r)<24 or n<2: raise ValueError('Need 24 monthly observations and two assets')
    mu=r.mean().to_numpy()*12; cov=r.cov().to_numpy()*12
    x=np.ones(n)/n; bounds=[(0,1)]*n; base={'type':'eq','fun':lambda w:w.sum()-1}
    def var(w): return w@cov@w
    def solve(fun, constraints):
        s=minimize(fun,x,bounds=bounds,constraints=constraints,method='SLSQP',options={'ftol':1e-10,'maxiter':500})
        if not s.success: raise ValueError('Optimization failed: '+s.message)
        return s.x
    w=solve(var,[base]); rows=[]
    for target in np.linspace(w@mu,mu.max(),points):
        z=solve(var,[base,{'type':'eq','fun':lambda z:z@mu-target}]); rows.append((np.sqrt(max(0,var(z))),z@mu))
    return pd.Series(w,index=r.columns),pd.DataFrame(rows,columns=['Volatility','Expected return'])

def tail_risk(r, confidence=.95):
    loss=-np.asarray(r.dropna()); q=np.quantile(loss,confidence); return float(q),float(loss[loss>=q].mean())

def simulate(r, months=12, paths=2000, seed=42):
    rng=np.random.default_rng(seed); draws=rng.choice(r.dropna().to_numpy(),size=(months,paths)); nav=np.vstack([np.ones(paths),np.cumprod(1+draws,axis=0)])
    return pd.DataFrame(np.quantile(nav,[.05,.5,.95],axis=1).T,columns=['5th percentile','Median','95th percentile'])

def rolling_sharpe(r):
    return np.sqrt(12)*r.rolling(12).mean()/r.rolling(12).std().replace(0,np.nan)
