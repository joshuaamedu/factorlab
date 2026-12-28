import requests
import pandas as pd
import numpy as np

class SECClient:
    def __init__(self, contact):
        self.session=requests.Session()
        self.session.headers.update({'User-Agent':f'FactorLab Research {contact}','Accept-Encoding':'gzip, deflate'})
        self.mapping=None
    def get(self,url):
        import time
        time.sleep(.15)
        r=self.session.get(url,timeout=12); r.raise_for_status(); return r.json()
    def facts(self,ticker):
        if self.mapping is None:
            data=self.get('https://www.sec.gov/files/company_tickers.json')
            self.mapping={v['ticker']:v['cik_str'] for v in data.values()}
        cik=self.mapping[ticker.replace('.','-')]
        return self.get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json')

def annual_metrics(payload, asof=None):
    cutoff=pd.Timestamp(asof or pd.Timestamp.today()).date().isoformat()
    facts=payload.get('facts',{}).get('us-gaap',{})
    def rows(tag):
        return [r for r in facts.get(tag,{}).get('units',{}).get('USD',[]) if r.get('form') in ('10-K','10-K/A') and r.get('filed','9999')<=cutoff and r.get('end','9999')<=cutoff]
    income=[r for r in rows('NetIncomeLoss') if r.get('start') and 330<=(pd.Timestamp(r['end'])-pd.Timestamp(r['start'])).days<=400]
    if not income: return np.nan,np.nan,None
    r=max(income,key=lambda x:(x['end'],x['filed']))
    equity=[e for e in rows('StockholdersEquity') if e['end']==r['end'] and not e.get('start')]
    prior=[e for e in rows('StockholdersEquity') if not e.get('start') and 330<=(pd.Timestamp(r['end'])-pd.Timestamp(e['end'])).days<=400]
    end=max(equity,key=lambda x:x['filed'])['val'] if equity else np.nan
    begin=max(prior,key=lambda x:(x['end'],x['filed']))['val'] if prior else np.nan
    roe=r['val']/((end+begin)/2) if end>0 and begin>0 else np.nan
    return r['val'],roe,r['end']
