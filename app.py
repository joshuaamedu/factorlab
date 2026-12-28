import streamlit as st
import pandas as pd
from engine import FACTORS,rank,synthetic,backtest,metrics
st.set_page_config(page_title='FactorLab',layout='wide')
st.title('FactorLab | Quantitative Equity Research')
st.warning('Default dataset is synthetic. Results are demonstrations, not evidence of investment performance.')
file=st.sidebar.file_uploader('Upload point-in-time monthly CSV',type='csv')
panel=pd.read_csv(file,parse_dates=['date']) if file else synthetic()
st.caption('User-supplied data: provenance not verified.' if file else 'Synthetic universe • 100 securities • monthly observations')
weights={f:st.sidebar.slider(f.replace('_',' ').title(),0,10,2) for f in FACTORS}
top=st.sidebar.slider('Holdings',5,50,25); cost=st.sidebar.slider('Cost per traded dollar (bps)',0,100,10)
try:
    latest=rank(panel[panel.date==panel.date.max()],weights)
    bt=backtest(panel,top,cost,weights); m=metrics(bt.strategy)
    cols=st.columns(4)
    for c,(k,v) in zip(cols,m.items()): c.metric(k,f'{v:.2f}' if 'Sharpe' in k else f'{v:.1%}')
    st.subheader('Cumulative wealth (monthly forward returns)'); st.line_chart(bt[['strategy_nav','benchmark_nav']]); st.caption('Benchmark: equal-weight supplied universe, gross of costs. Signal dates label subsequent monthly returns.')
    st.subheader('Latest factor rankings'); st.dataframe(latest[['ticker',*FACTORS,'score']],hide_index=True)
    st.bar_chart(latest.head(top).set_index('ticker').score)
    st.download_button('Download rankings',latest[['ticker',*FACTORS,'score']].to_csv(index=False),'rankings.csv')
    st.download_button('Download backtest',bt.to_csv(),'backtest.csv')
except (ValueError,KeyError,IndexError) as e: st.error(str(e))
