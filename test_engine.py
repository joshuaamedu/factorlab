import numpy as np
from engine import synthetic,rank,backtest,metrics,FACTORS

def test_rank():
    p=synthetic(n=30,months=4); x=rank(p[p.date==p.date.max()]); assert x.score.is_monotonic_decreasing; assert x.score.between(0,100).all()
def test_no_forward_leakage():
    p=synthetic(n=30,months=4); a=rank(p).ticker.tolist(); p.forward_return=999; assert a==rank(p).ticker.tolist()
def test_costs():
    p=synthetic(n=30,months=8); a=backtest(p,10,0); b=backtest(p,10,20); assert (b.strategy<=a.strategy+1e-12).all(); assert len(a)==7; assert np.isfinite(list(metrics(a.strategy).values())).all()

def test_disabled_factors_can_be_missing():
    import pandas as pd
    from engine import rank
    x=pd.DataFrame({'ticker':['A','B'],'value':[None,None],'quality':[None,None],'size':[None,None],'momentum':[1,2],'low_vol':[2,3]})
    assert list(rank(x,dict(value=0,quality=0,size=0,momentum=1,low_vol=1)).ticker)==['B','A']
