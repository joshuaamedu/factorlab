from sec_data import annual_metrics
import numpy as np

def test_annual_metrics():
    def fact(rows): return {'units':{'USD':rows}}
    base={'form':'10-K','filed':'2025-02-01','end':'2024-12-31'}
    data={'facts':{'us-gaap':{'NetIncomeLoss':fact([dict(base,start='2024-01-01',val=20),dict(base,start='2024-01-01',val=999,filed='2026-01-01')]),'StockholdersEquity':fact([dict(base,val=110),dict(base,end='2023-12-31',val=90)])}}}
    income,roe,end=annual_metrics(data,'2025-03-01'); assert income==20 and np.isclose(roe,.2) and end=='2024-12-31'
    assert np.isnan(annual_metrics(data,'2024-12-31')[0])

def test_missing():
    assert np.isnan(annual_metrics({})[0])
