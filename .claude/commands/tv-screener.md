# TradingView Screener - Market Data Query Skill

Use the `tvscreener` Python library (installed in `venv/`) to fetch real-time market data from TradingView's screener API. Run all code with `venv/bin/python`.

## User Request
$ARGUMENTS

## Instructions

Based on the user's request, write and execute a Python script using `tvscreener` to fetch the requested data. Follow these patterns:

### Available Screeners
```python
from tvscreener import (
    CryptoScreener, CryptoField,    # Crypto perpetuals & spot
    StockScreener, StockField,      # Stocks
    ForexScreener, ForexField,      # Forex pairs
    # BondScreener, FuturesScreener, CoinScreener also available
)
```

### Common Crypto Query (SOL, BTC, ETH)
```python
from tvscreener import CryptoScreener, CryptoField

cs = CryptoScreener()
cs.where(CryptoField.NAME == 'SOLUSDT.P')  # Filter by name (.P = perpetual)
cs.select(
    CryptoField.NAME,
    CryptoField.PRICE,
    CryptoField.CHANGE_PERCENT,
    CryptoField.RELATIVE_STRENGTH_INDEX_14,
    CryptoField.MACD_LEVEL_12_26,
    CryptoField.MACD_SIGNAL_12_26,
    CryptoField.VOLUME,
    CryptoField.AVERAGE_TRUE_RANGE_14,
    CryptoField.RECOMMEND_ALL_60,   # 1H recommendation (-1 to +1)
    CryptoField.RECOMMEND_ALL_240,  # 4H recommendation
    CryptoField.RECOMMEND_ALL_1W,   # Weekly recommendation
    CryptoField.TECHNICAL_RATING,   # Overall technical rating
)
df = cs.get()
# Filter to just Binance row
row = df[df['Symbol'] == 'BINANCE:SOLUSDT.P'].iloc[0]
```

### Recommendation Values
- `-1.0 to -0.5` = STRONG SELL
- `-0.5 to -0.1` = SELL
- `-0.1 to +0.1` = NEUTRAL
- `+0.1 to +0.5` = BUY
- `+0.5 to +1.0` = STRONG BUY

### Field Discovery
```python
from tvscreener import CryptoField
results = CryptoField.search("rsi")      # Search by keyword
results = CryptoField.search("ema")      # EMAs at various intervals
results = CryptoField.search("recommend") # Recommendations
results = CryptoField.search("volume")   # Volume fields
```

### Multi-Timeframe Recommendations
Append interval suffix: `_60` (1H), `_240` (4H), `_1W` (weekly), `_1M` (monthly), `_5` (5m), `_15` (15m)
```python
CryptoField.RECOMMEND_ALL_60   # 1H
CryptoField.RECOMMEND_ALL_240  # 4H
CryptoField.RECOMMEND_ALL_1W   # Weekly
CryptoField.RECOMMEND_MA_60    # 1H moving averages only
CryptoField.RECOMMEND_OTHER_60 # 1H oscillators only
```

### Stock Screener Example
```python
from tvscreener import StockScreener, StockField

ss = StockScreener()
ss.where(StockField.MARKET_CAPITALIZATION > 1e9)
ss.where(StockField.CHANGE_PERCENT > 5)
ss.select(StockField.NAME, StockField.PRICE, StockField.CHANGE_PERCENT, StockField.VOLUME)
ss.limit = 20
df = ss.get()
```

### Top Movers
```python
cs = CryptoScreener()
cs.select(CryptoField.NAME, CryptoField.PRICE, CryptoField.CHANGE_PERCENT, CryptoField.VOLUME)
cs.limit = 20
df = cs.get()
# Default sort is by 24h volume descending
# Show top gainers:
df_sorted = df.sort_values('Change %', ascending=False)
```

## Output Format

After running the query, present results in a clean markdown table. For the bot's trading pair (SOLUSDT), always include:
1. Current price
2. RSI (interpret overbought >70, oversold <30)
3. MACD level vs signal (bullish/bearish cross)
4. TradingView recommendation per timeframe (translate -1/+1 to labels)
5. Volume
6. ATR

Interpret the data in context of the Aster trading bot's current position/side if relevant.
