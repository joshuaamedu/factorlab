import streamlit as st
import pandas as pd
import yfinance as yf
from validation import walk_forward,regression
from engine import metrics

@st.cache_data(ttl=3600)
def spy(start,end):
    p=yf.download('SPY',start=start,end=end,auto_adjust=True,progress=False)['Close']
    return p.squeeze('columns') if isinstance(p,pd.DataFrame) else p

def show_validation(p):
    st.subheader('V5 | Walk-forward research validation')
    st.warning('Fixed survivor-biased universe; month-end execution approximation; no historical fundamental factors. This tests a minimum-variance strategy, not the five-factor strategy.')
    lookback=st.selectbox('Training months',[24,36,48],index=1)
    cap=st.slider('Maximum stock weight (%)',5,100,15)/100
    cost=st.slider('Validation trading cost (bps)',0,100,10)
    if not st.checkbox('Run walk-forward validation'): return
    b=spy(str(p.index.min().date()),str((p.index.max()+pd.Timedelta(days=1)).date()))
    bt,w=walk_forward(p,b,lookback,cap,cost)
    st.caption(f'{len(bt)} subsequent monthly test observations; zero risk-free rate; SPY gross of trading costs.')
    st.line_chart((1+bt[['strategy','SPY']]).cumprod())
    st.dataframe(pd.DataFrame({'Strategy':metrics(bt.strategy),'SPY':metrics(bt.SPY)}))
    a,beta=regression(bt); st.write(f'Annualized regression intercept: {a:.2%}; market beta: {beta:.2f}')
    st.caption('Regression intercept uses raw returns, not risk-free-adjusted CAPM alpha.')
    st.bar_chart(w.iloc[-1]); st.caption('Latest tested target weights')
    st.subheader('Historical stress windows')
    for name,start,end in [('COVID selloff','2020-02','2020-03'),('2022 market decline','2022-01','2022-12')]:
        sub=bt.loc[start:end,['strategy','SPY']]; expected=len(pd.period_range(start,end,freq='M'))
        if len(sub)==expected: st.write(name,((1+sub).prod()-1).map(lambda x:f'{x:.2%}').to_dict())
        else: st.write(name,'Not fully covered by test period')
    st.subheader('Transaction cost sensitivity')
    results={}
    for c in [0,10,25,50,100]:
        net=(1-bt.turnover*c/10000)*(1+bt.gross)-1; results[c]=metrics(net)['CAGR']
    st.bar_chart(pd.Series(results,name='CAGR'))
    st.download_button('Download validation returns',bt.to_csv(),'validation_returns.csv')
    st.download_button('Download research summary',pd.DataFrame({'Strategy':metrics(bt.strategy),'SPY':metrics(bt.SPY)}).to_csv(),'validation_summary.csv')
