"""Rising Stock Formula. Python 3.10+. Run with a local workbook or no arguments."""
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

SYMBOLS = "TSLA META NVDA AMZN AAPL MSFT GOOGL".split()


def signal(ticker, price, low, i):
    """i starts at zero on Excel row 2. Preserve the workbook's startup exceptions."""
    def trend(a, fn):
        return [fn(a[i-8:i-4]), fn(a[i-4:i-1]), fn(a[i-1:i+1])]
    a, b, c = trend(low if ticker == 'TSLA' and i == 9 else price, max)
    rising = a < b < c
    if i == 8 or (ticker == 'TSLA' and (i == 9 or i >= 12)):
        return int(rising)
    if ticker == 'META' and i >= 11:
        return int(max(price[i-2:i+1]) > max(price[i-5:i-2]))
    a, b, c = trend(price, min)
    falling = a > b > c
    if ticker == 'TSLA' and i == 11:
        return 1 if rising else -int(falling)
    if (ticker == 'NVDA' and i >= 10) or (ticker == 'META' and i == 10):
        return 1 if rising else 0 if falling else -1
    return int(rising or np.mean(price[i-1:i+1]) > np.mean(price[i-9:i+1]))


def simulate(ticker, data):
    if len(data) < 10 or data.index.has_duplicates or not data.index.is_monotonic_increasing:
        raise ValueError("Use at least ten ordered observations with unique dates")
    p, low = data['Adj Close'].to_numpy(), data['Low'].to_numpy()
    if not np.isfinite([p,low]).all() or min(p.min(),low.min()) <= 0:
        raise ValueError("Invalid prices")
    out = pd.DataFrame(index=data.index[8:])
    out['Signal'] = [signal(ticker,p,low,i) for i in range(8,len(p))]
    out['Held'] = out.Signal.shift(1,fill_value=0)
    out['Passive'] = data['Adj Close'].iloc[8:].pct_change().fillna(0)
    out['Active'] = out.Held * out.Passive
    out['Strategy'] = 100*(1+out.Active).cumprod()
    out['Hold'] = 100*(1+out.Passive).cumprod()
    return out


def load(path):
    if path:
        raw = pd.read_excel(path,sheet_name=None,index_col=0,engine='openpyxl')
        return {name.split()[0]:frame for name,frame in raw.items()}
    rng = np.random.default_rng(34)
    dates = pd.bdate_range('2020-01-01',periods=1258)
    result = {}
    for name in SYMBOLS:
        price = 100*np.exp(rng.normal(.0004,.023,len(dates)).cumsum())
        result[name] = pd.DataFrame({'Adj Close':price,'Low':price*.99},index=dates)
    return result


def analyze(data):
    results, stats = {}, []
    for name in SYMBOLS:
        df = data[name]
        o = results[name] = simulate(name,df)
        if len(df.columns) >= 11:  # original columns I, K and L after indexing on date
            for j,key in [(7,'Signal'),(9,'Strategy'),(10,'Hold')]:
                np.testing.assert_allclose(o[key],df.iloc[8:,j].astype(float),rtol=0,atol=1e-7)
        changed = df.copy()
        changed.iloc[-1,changed.columns.get_loc('Adj Close')] *= 2
        assert simulate(name,changed).Held.equals(o.Held)
        stats.append([name,o.Strategy.iloc[-1],o.Hold.iloc[-1],
                      (o.Strategy/o.Strategy.cummax()-1).min(),
                      (o.Hold/o.Hold.cummax()-1).min(),
                      (o.Held.iloc[1:]==1).mean(),(o.Held.iloc[1:]==-1).mean()])
    summary = pd.DataFrame(stats,columns=['Ticker','Strategy','Hold','Strategy DD','Hold DD','Long','Short']).set_index('Ticker')
    # Keep a common baseline date and align by endpoint pairs, never by row number.
    common = pd.concat(results,axis=1,join='inner')
    if len(common)<2:
        raise ValueError("No shared test interval")
    for o in results.values():
        if not o.loc[common.index[0]:common.index[-1]].index.equals(common.index):
            raise ValueError("Unmatched interior dates")
    portfolio = pd.DataFrame(index=common.index)
    for kind,col in [('Strategy','Active'),('Hold','Passive')]:
        r = common.xs(col,axis=1,level=1).mean(axis=1)
        r.iloc[0] = 0.
        portfolio[kind] = 100*(1+r).cumprod()
        portfolio[kind+' DD'] = portfolio[kind]/portfolio[kind].cummax()-1
    return results,summary,portfolio


def charts(s,p,label):
    teal,navy,red = '#008579','#203856','#BF542B'
    fig,axes = plt.subplots(2,2,figsize=(14,8))
    fig.subplots_adjust(left=.075,right=.96,bottom=.12,top=.81,hspace=.53,wspace=.23)
    fig.text(.06,.92,'Rising Stock Formula',weight='bold',fontsize=25,color=navy)
    fig.text(.06,.87,f'{label}    /    SHARED PERIOD   {p.index[0]:%d %b %Y} – {p.index[-1]:%d %b %Y}',color=teal,weight='bold')
    a,b,c,d = axes.flat
    for ax,title in zip(axes.flat,['Daily equal weight  /  growth of 100','Drawdown from peak (%)','Individual ending indices  /  log scale','Share of sessions by position (%)']):
        ax.set_title(title,loc='left',pad=12,color=navy,weight='bold')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,labelsize=9)
        ax.grid(axis='y',alpha=.17)
    for k,color,legend in [('Hold',navy,'Always invested'),('Strategy',teal,'Signal rules')]:
        a.plot(p.index,p[k],color=color,label=legend)
        b.plot(p.index,p[k+' DD']*100,color=color)
        c.scatter(s.index,s[k],color=color,s=54)
    a.legend(frameon=False)
    c.set_yscale('log')
    c.axhline(100,color='grey',ls='--',lw=1)
    for key,base,color in [('Long',0,teal),('Short',s.Long,red),('Cash',s.Long+s.Short,'#D2DCE3')]:
        vals = 1-s.Long-s.Short if key=='Cash' else s[key]
        d.bar(s.index,100*vals,bottom=100*base,label=key,color=color)
    d.set_ylim(0,125)
    d.legend(frameon=False,ncol=3,loc='upper left')
    fig.text(.06,.035,'Top panels use shared dates. Bottom panels use each original sheet. Gross returns exclude fees, borrowing costs and slippage.',color=navy)
    fig.savefig('charts.png',dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv)>1 else None
    results,s,p = analyze(load(path))
    print(s.round(4))
    print(p.iloc[-1],p.min())
    with pd.ExcelWriter('Rising_Stock_Review.xlsx',engine='xlsxwriter',datetime_format='yyyy-mm-dd') as writer:
        for name,frame in {'Summary':s,'Composite':p,**results}.items():
            frame.to_excel(writer,sheet_name=name)
            ws = writer.sheets[name]
            ws.freeze_panes(1,1)
            ws.set_column(0,0,16)
            for j,col in enumerate(frame.columns,1):
                fmt = '0.00%' if col in ('Active','Passive','Long','Short') or col.endswith('DD') else '#,##0.00'
                ws.set_column(j,j,18,writer.book.add_format({'num_format':fmt}))
    p.to_csv('composite.csv')
    charts(s,p,'WORKBOOK REPLAY' if path else 'SYNTHETIC DEMO')
