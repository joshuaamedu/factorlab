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
