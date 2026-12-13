# Rising Stock Formula

How much upside did a rising-price filter give up in exchange for smaller drawdowns? This study reconstructs seven independent Excel backtests and adds a daily equal-weight portfolio comparison.

![Growth of 100 for the strategy and a fully invested basket](growth.svg)

## Portfolio results

September 5, 2019 through August 21, 2024 · 1,248 shared return intervals

| Gross simulation | Ending index | Total return | Maximum drawdown |
| --- | ---: | ---: | ---: |
| Stock-specific signals | 170.56 | +70.56% | −29.49% |
| Always invested | 623.85 | +523.85% | −49.38% |

The signals reduced the portfolio's worst peak-to-trough decline by 19.89 percentage points. Each individual strategy trailed its stock over its own test period. The portfolio result masks differences in risk. Tesla's worst drawdown shrank from 73.63% to 27.84%, while Nvidia's deepened from 66.34% to 89.37%.

The original sheets run independently. For the added comparison, each stock receives one seventh of capital at the start of every interval. Inactive allocations earn zero. A negative signal earns the inverse of that stock's daily return. The comparison basket holds all seven stocks at equal weights, reset daily. Both indices start at 100 on the first shared date.

## What drives the signals?

The core rule splits nine adjusted closes into three consecutive windows of four, three and two observations, oldest first. A rising pattern means the maximum increases strictly from one window to the next. A falling pattern means the minimum decreases strictly. Each closing signal multiplies the following close-to-close return.

| Stock | Main rule | Long sessions | Ending strategy | Ending buy-and-hold |
| --- | --- | ---: | ---: | ---: |
| TSLA | Long on rising maxima | 24.18% | 915.97 | 1,517.60 |
| META | Long if the latest three-day maximum exceeds the previous three-day maximum | 55.24% | 79.55 | 279.22 |
| NVDA | Long on rising maxima, flat on falling minima, short otherwise | 29.70% | 18.96 | 2,766.91 |
| AMZN | Long on rising maxima or two-day mean above ten-day mean | 54.76% | 125.21 | 191.37 |
| AAPL | Same as AMZN | 60.13% | 334.22 | 447.38 |
| MSFT | Same as AMZN | 61.57% | 170.27 | 310.65 |
| GOOGL | Same as AMZN | 59.41% | 129.06 | 270.56 |

**Nvidia merits a second look.** Its formula goes short when neither pattern holds. This produced short exposure in 55.64% of intervals. The replay preserves that branch for review. It also preserves early formula differences in Excel rows 10–13, including Tesla's use of daily lows on row 11.

## Validation and limitations

The replay matched all 8,750 signals and both sets of 8,750 index values in the original workbook within 0.0000001. Tesla and Apple run September 4, 2019 to August 21, 2024. The others run September 5, 2019 to August 22, 2024. The composite uses the intersection of those dates.

These are historical simulations on a selected universe. No independent price verification or out-of-sample test was performed. The replay assumes execution at the signal close and excludes commissions, slippage, stock borrow fees and interest. The Excel workbook supplies the rules and historical values. Python adds validation, charts and the composite.

## Reproduce the study

Download [rising.py](rising.py) and run with Python 3.10 or later.

```bash
python -m pip install numpy pandas matplotlib openpyxl XlsxWriter
python rising.py
```

The default run uses deterministic synthetic prices. To reproduce the historical comparison with the original workbook, run `python rising.py "RISING STOCK FORMULA.xlsx"`. The original price sheets remain private.

For your own data, use seven sheets named for the tickers above. Put ascending Excel dates in the first column, then columns named `Adj Close` and `Low`. The first nine observations initialize the model. A workbook in the original 12-column layout also triggers comparisons against cached columns I, K and L.

Each run replaces **Rising_Stock_Review.xlsx**, **composite.csv** and **charts.png**. The review workbook contains a summary, the composite and seven individual histories. Signal is the position selected at today's close. Held is the position that earned today's return. Active and Passive are interval returns. Strategy and Hold are compounded indices. DD measures the decline from the running peak.
