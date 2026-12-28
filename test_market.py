import pandas as pd
import numpy as np
from market import price_panel

def test_forward_and_momentum():
    dates=pd.date_range('2020-01-31',periods=15,freq=pd.offsets.MonthEnd())
    p=pd.DataFrame({'A':np.arange(100,115)},index=dates)
    x=price_panel(p).set_index('date')
    assert np.isclose(x.loc[dates[12],'momentum'],111/100-1)
    assert np.isclose(x.loc[dates[12],'forward_return'],113/112-1)
    assert pd.isna(x.iloc[-1].forward_return)

from market import normalize_snapshot
from engine import rank, FACTORS

def test_missing_diagnostic_and_missing_ticker():
    x=normalize_snapshot(pd.DataFrame({'ticker':['A'],'value':[0.05]}),['A','B'])
    assert list(x.ticker)==['A','B']
    assert x.diagnostic.notna().all()
    assert x.quality.isna().all()

def test_empty_provider_price_only_fallback():
    tickers=['A','B','C','D','E']
    f=normalize_snapshot(pd.DataFrame(),tickers)
    p=pd.DataFrame({'ticker':tickers,'momentum':[1,2,3,4,5],'low_vol':[-1,-2,-3,-4,-5]}).merge(f,on='ticker')
    assert p[FACTORS].notna().all(axis=1).sum()==0
    assert len(rank(p,dict(value=0,quality=0,size=0,momentum=2,low_vol=2)))==5
