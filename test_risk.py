import numpy as np
import pandas as pd
from risk import optimize,tail_risk,simulate,rolling_sharpe

def test_optimize():
    r=pd.DataFrame(np.random.default_rng(5).normal([.01,.02],[.02,.08],(100,2)))
    w,f=optimize(r); assert np.isclose(w.sum(),1) and (w>=0).all() and w.iloc[0]>w.iloc[1]; assert len(f)==20

def test_tail():
    q,c=tail_risk(pd.Series([-.2,-.1,0,.1]),.75); assert c>=q and np.isclose(c,.2)

def test_sim():
    x=simulate(pd.Series([.01]*30)); assert np.allclose(x.iloc[-1],1.01**12)

def test_rolling():
    assert rolling_sharpe(pd.Series(np.arange(24)/100)).notna().sum()==13
