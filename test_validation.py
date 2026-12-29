import numpy as np
import pandas as pd
from validation import walk_forward

def test_walk_forward():
    rng=np.random.default_rng(5); idx=pd.date_range('2015-01-31',periods=65,freq=pd.offsets.MonthEnd()); p=pd.DataFrame(np.cumprod(1+rng.normal(.01,.04,(65,8)),axis=0),index=idx); b=p.mean(axis=1)
    bt,w=walk_forward(p,b,24,.2,10)
    assert len(bt)==40 and np.allclose(w.sum(axis=1),1) and w.max().max()<=.200001
    changed=p.copy(); changed.iloc[-1]*=2
    _,w2=walk_forward(changed,b,24,.2,10)
    assert np.allclose(w,w2)
    assert (bt.strategy<=bt.gross+1e-12).all()
