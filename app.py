import streamlit as st
import pandas as pd
from engine import FACTORS,rank,synthetic,backtest,metrics
from market import UNIVERSE,price_panel,download_prices,snapshot,normalize_snapshot,hybrid_snapshot
st.set_page_config(page_title='FactorLab V5',layout='wide')
st.markdown('**FACTORLAB / EQUITY INTELLIGENCE**')
st.title('Quantitative Equity Research Terminal')
st.caption('Joshua Amedu | Independent research project')
st.caption('V5 • Research prototype • Not investment advice')
mode=st.sidebar.radio('Research mode',['Synthetic five-factor demo','Real historical prices','Real five-factor snapshot','Upload point-in-time CSV'])
@st.cache_data(ttl=3600,show_spinner=False)
def prices(tickers,start): return download_prices(list(tickers),start)
@st.cache_data(ttl=3600,show_spinner=False)
def fundamentals_v3(tickers,contact): return hybrid_snapshot(tickers,contact)
try:
    if mode.startswith('Real'):
        tickers=st.sidebar.multiselect('Research universe',UNIVERSE,default=UNIVERSE[:30] if mode.endswith('snapshot') else UNIVERSE)
        start=st.sidebar.selectbox('Price history start',['2015-01-01','2018-01-01','2020-01-01'],index=1)
        if len(tickers)<5: st.stop()
        if not st.sidebar.checkbox('Load real market data'): st.info('Enable Load real market data to begin.'); st.stop()
        with st.spinner('Retrieving historical prices…'): p,missing=prices(tuple(tickers),start)
        panel=price_panel(p)
        st.caption(f'{len(p.columns)} securities with complete daily price history. Excluded: {len(missing)}. Source: Yahoo Finance via yfinance.')
        if missing: st.write('Excluded tickers:',', '.join(missing))
        st.warning('Fixed present-day universe and complete-history filter introduce survivorship and selection bias. Adjusted prices may be revised. Historical results are exploratory, not institutional evidence.')
        if mode.endswith('snapshot'):
            st.info('Current fundamentals only; no historical five-factor backtest. Value = positive earnings yield; quality = ROE; size = negative log market cap.')
            contact=st.sidebar.text_input('SEC contact email (required for fallback)',help='Used in SEC request identification; not displayed in results.')
            if not contact or '@' not in contact: st.info('Enter a valid contact email to enable SEC fallback.'); st.stop()
            with st.spinner('Retrieving current fundamentals…'): f=fundamentals_v3(tuple(p.columns),contact)
            st.caption('Yahoo metrics may be trailing twelve months; SEC fallback uses latest annual net income and average annual equity. Mixed reporting periods limit comparability.')
            panel=panel[panel.date==panel.date.max()].merge(f,on='ticker',how='left')
            st.subheader('Fundamental data coverage')
            st.dataframe(panel.reindex(columns=['ticker','value','quality','size','source','fiscal_end','diagnostic']),hide_index=True)
            complete=panel[FACTORS].notna().all(axis=1).sum()
            st.caption(f'{complete} of {len(panel)} companies have all five factors.')
            fallback=complete<5
            if fallback: st.warning('Insufficient complete fundamentals. Showing a two-factor price-only snapshot, not five-factor rankings.')
        else:
            st.info('Historical mode uses only 12–1 momentum and low volatility. Historical value, quality and size are unavailable and are not fabricated.')
            for f in ['value','quality','size']: panel[f]=0.0
    elif mode.startswith('Upload'):
        file=st.sidebar.file_uploader('Point-in-time monthly CSV',type='csv')
        if not file: st.stop()
        panel=pd.read_csv(file,parse_dates=['date']); st.warning('Uploaded data provenance is not verified.')
    else:
        panel=synthetic(); st.warning('Synthetic data: results are demonstrations, not actual market performance.')
    active=['momentum','low_vol'] if mode=='Real historical prices' or (mode.endswith('snapshot') and fallback) else FACTORS
    weights={f:st.sidebar.slider(f.replace('_',' ').title(),0,10,2) if f in active else 0 for f in FACTORS}
    top=st.sidebar.slider('Holdings',5,50,25); cost=st.sidebar.slider('Cost per traded dollar (bps)',0,100,10)
    latest=rank(panel[panel.date==panel.date.max()],weights)
    if latest.empty: raise ValueError('No complete factor observations available.')
    if not mode.endswith('snapshot'):
        bt=backtest(panel,top,cost,weights); m=metrics(bt.strategy)
        for c,(k,v) in zip(st.columns(4),m.items()): c.metric(k,f'{v:.2f}' if 'Sharpe' in k else f'{v:.1%}')
        st.subheader('Cumulative wealth'); st.line_chart(bt[['strategy_nav','benchmark_nav']]); st.caption('Benchmark: equal-weight supplied universe, gross of costs. Signal dates label subsequent monthly returns. Month-end execution approximation.')
        st.download_button('Download backtest',bt.to_csv(),'backtest.csv')
    st.subheader('Latest factor rankings'); st.caption(f'{len(latest)} eligible securities • {panel.date.max():%Y-%m-%d} price signal date')
    cols=['ticker',*active,'score']; st.dataframe(latest[cols],hide_index=True)
    st.bar_chart(latest.head(top).set_index('ticker').score)
    st.subheader('Factor exposure heatmap')
    exposure=latest.set_index('ticker')[active].rank(pct=True)*100
    st.dataframe(exposure.head(top).style.background_gradient(cmap='RdYlGn',vmin=0,vmax=100).format('{:.1f}'))
    st.subheader('Company research')
    selected=st.selectbox('Select security',latest.ticker.tolist())
    st.dataframe(latest[latest.ticker==selected][cols],hide_index=True)
    if mode.startswith('Real'): st.line_chart(p[selected]/p[selected].iloc[0])
    st.subheader('Illustrative equal-weight allocation')
    allocation=latest.head(top)[['ticker']].copy(); allocation['weight']=1/len(allocation)
    st.bar_chart(allocation.set_index('ticker').weight)
    if not mode.endswith('snapshot'):
        st.subheader('Drawdown analysis')
        nav=bt[['strategy_nav','benchmark_nav']]; st.line_chart(nav/nav.cummax().clip(lower=1)-1)
        st.caption('Drawdowns relative to running peak including initial capital.')
    if mode.startswith('Real'):
        if st.checkbox('Open portfolio management and risk lab'):
            from risk_ui import show_risk
            show_risk(p,latest,active,top,bt if not mode.endswith('snapshot') else None)
    if mode == "Real historical prices":
        from validation_ui import show_validation
        show_validation(p)
    st.download_button('Download rankings',latest[cols].to_csv(index=False),'rankings.csv')
except Exception as e: st.error(f'Research could not run: {e}. If market data is unavailable, retry later or use synthetic mode.')
