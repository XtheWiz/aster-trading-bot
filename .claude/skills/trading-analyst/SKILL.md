---
name: trading-analyst
description: "Quantitative trading analyst for cryptocurrency grid trading. Analyzes market conditions using multi-indicator systems (Trend Score, RSI, MACD, SuperTrend, StochRSI, Volume). Actions: analyze, check, evaluate, recommend, assess, monitor, review market/position/risk. Triggers: 'analyze market', 'should I long/short', 'check indicators', 'trading signal', 'market analysis', 'risk assessment', 'position check', 'trend analysis', 'entry/exit signal'."
---

# Trading Analyst - Quantitative Market Intelligence

Expert quantitative analyst for the Aster DEX Grid Trading Bot. Provides comprehensive market analysis, risk assessment, and actionable trading recommendations using multi-indicator confirmation systems.

## When to Apply

Reference this skill when:
- User asks to analyze market conditions
- User wants LONG/SHORT recommendations
- User asks about entry/exit timing
- Checking current position risk
- Evaluating trading signals
- Assessing market regime (trending/ranging/volatile)

## Analysis Framework

### Priority Levels

| Priority | Analysis Type | Indicators | Impact |
|----------|--------------|------------|--------|
| 1 | Trend Direction | Trend Score (-4 to +4) | CRITICAL |
| 2 | Momentum Extremes | RSI, StochRSI | CRITICAL |
| 3 | Trend Confirmation | MACD, SuperTrend | HIGH |
| 4 | Volume Analysis | Volume Ratio | HIGH |
| 5 | Volatility Assessment | ATR % | MEDIUM |
| 6 | Risk Evaluation | Drawdown, Position Size | MEDIUM |

### Trend Score System

```
Score = EMA + MACD + RSI + Volume
Range: -4 (Strong Bearish) to +4 (Strong Bullish)

Interpretation:
  >= +3  → Strong LONG signal
  +2     → Moderate LONG signal
  +1, 0, -1 → Neutral/Unclear
  -2     → Moderate SHORT signal
  <= -3  → Strong SHORT signal
```

### RSI Risk Zones

| RSI Level | Zone | Risk Assessment |
|-----------|------|-----------------|
| > 80 | Extreme Overbought | HIGH reversal risk for LONG |
| 70-80 | Overbought | Caution for new LONG |
| 30-70 | Neutral | Normal trading zone |
| 20-30 | Oversold | Caution for new SHORT |
| < 20 | Extreme Oversold | HIGH reversal risk for SHORT |

### Market Regime Classification

| Regime | Conditions | Grid Suitability |
|--------|------------|------------------|
| Strong Trend | Score >= ±3 | Poor (one-sided fills) |
| Trending | Score >= ±2 | Moderate |
| Ranging | Score < ±2, Vol > 0.5x | Excellent |
| Choppy (Low Vol) | Vol < 0.5x | Poor (reduce exposure) |
| High Volatility | ATR > 5% | Poor (widen grid or pause) |

---

## How to Use This Skill

### Step 1: Run Full Market Analysis

**Always start with the CLI analyze command:**

```bash
./venv/bin/python cli.py analyze SOLUSDT
```

This provides:
- Current price and ATR
- Trend direction and score breakdown
- RSI level
- Market state classification
- Grid trading suitability

### Step 2: Check Bot Status (if running)

```bash
./venv/bin/python cli.py status
```

This shows:
- Current grid configuration
- Account balance
- Open positions and orders
- Alignment between config and market

### Step 3: Deep Indicator Analysis (when needed)

For detailed analysis, use Python scripts:

```python
# Full market analysis
import asyncio
from strategy_manager import StrategyManager
from aster_client import AsterClient

async def analyze():
    client = AsterClient()
    sm = StrategyManager(client, None)
    analysis = await sm.analyze_market('SOLUSDT')
    print(f"Price: ${analysis.current_price}")
    print(f"State: {analysis.state.value}")
    print(f"Trend Score: {analysis.trend_score}")
    print(f"RSI: {analysis.rsi:.1f}")
    print(f"Volume: {analysis.volume_ratio:.2f}x")

asyncio.run(analyze())
```

### Step 4: Position Risk Assessment

For positions, evaluate:

```python
# Risk metrics to calculate
drawdown = (entry_price - current_price) / entry_price * 100  # For LONG
unrealized_pnl = (current_price - entry_price) * quantity * leverage
```

---

## Decision Framework

### Entry Signal Checklist

Before recommending entry:

- [ ] **Trend Score**: >= ±2 for directional trade
- [ ] **RSI**: Not in extreme zone (20-80)
- [ ] **Volume**: >= 0.5x for confirmation
- [ ] **ATR**: < 5% for normal volatility
- [ ] **Alignment**: Signal matches intended direction

### Warning Signals

| Signal | Condition | Action |
|--------|-----------|--------|
| Extreme RSI | < 20 or > 80 | Wait for normalization |
| Low Volume | < 0.5x average | Reduce position size |
| High ATR | > 5% | Widen grid or pause |
| Conflicting Score | Mixed indicators | Stay flat |
| High Drawdown | > 15% | Consider reducing |

### Trade Timing Matrix

| Trend Score | RSI Zone | Volume | Recommendation |
|-------------|----------|--------|----------------|
| >= +3 | 30-70 | > 1.0x | Strong LONG |
| >= +3 | < 20 | Any | Wait for bounce, then LONG |
| >= +3 | > 80 | Any | Caution, may reverse |
| <= -3 | 30-70 | > 1.0x | Strong SHORT |
| <= -3 | > 80 | Any | Wait for drop, then SHORT |
| <= -3 | < 20 | Any | Caution, may bounce |
| -1 to +1 | Any | Any | Stay flat / Grid optimal |

---

## Risk Management Rules

### Position Sizing

```
Max Position = Balance × MAX_POSITION_PERCENT (80%)
Per Grid = QUANTITY_PER_GRID_USDT × LEVERAGE
Max Grids Filled = MAX_POSITIONS (5)
```

### Drawdown Levels (Moderate Mode)

| Drawdown | Action |
|----------|--------|
| 15% | Pause new BUY orders |
| 20% | Cut 30% of position |
| 25% | Full cut loss |

### Safety Checks

- **Min Balance Guard**: $100 (stop everything below)
- **Daily Loss Limit**: $50 (pause 24h if exceeded)
- **Funding Rate**: Alert at >= 0.1%, Critical at >= 0.3%

---

## Output Format

When providing analysis, use this structure:

```
## Market Analysis: [SYMBOL]

| Metric | Value | Assessment |
|--------|-------|------------|
| Price | $XXX.XX | - |
| Trend Score | X | [Strong/Moderate] [LONG/SHORT/Neutral] |
| RSI | XX.X | [Extreme Oversold/Oversold/Neutral/Overbought/Extreme Overbought] |
| Volume | X.Xx | [High/Normal/Low] |
| ATR | X.XX% | [Low/Normal/High/Extreme] |
| Market State | XXX | [Trending/Ranging/Volatile] |

### Signal Breakdown
- EMA (7/25): [Bullish/Bearish/Neutral]
- MACD Hist: [Positive/Negative]
- RSI Level: [Value and zone]
- Volume: [Confirming/Weak]

### Recommendation
[LONG/SHORT/WAIT/STAY FLAT]

### Risk Assessment
[Any warnings or cautions]

### Suggested Actions
1. [Action 1]
2. [Action 2]
```

---

## Common Scenarios

### Scenario 1: Strong Signal, Normal RSI
- **Condition**: Score >= ±3, RSI 30-70, Volume > 1x
- **Action**: Follow signal direction
- **Confidence**: HIGH

### Scenario 2: Strong Signal, Extreme RSI
- **Condition**: Score >= ±3, RSI < 20 or > 80
- **Action**: Wait for RSI normalization before entry
- **Confidence**: MEDIUM (timing risk)

### Scenario 3: Conflicting Signals
- **Condition**: Some indicators bullish, some bearish
- **Action**: Stay flat, wait for clarity
- **Confidence**: LOW

### Scenario 4: High Volatility
- **Condition**: ATR > 5%
- **Action**: Widen grid range or pause trading
- **Confidence**: MEDIUM (increased risk)

### Scenario 5: Low Volume Rally/Dump
- **Condition**: Price move with Volume < 0.5x
- **Action**: Don't trust the move, expect reversal
- **Confidence**: LOW

---

## Integration with Bot

### Auto-Switch Points Calculation

The bot uses point-based confirmation:

```
Points needed: 4

Point Sources:
- Strong trend (score >= 3): +2 points
- Moderate trend (score == 2): +1 point
- StochRSI bonus (< 20 for LONG, > 80 for SHORT): +1 point
- High volume (> 1.3x): +1 point
- Unclear signal: -1 point (decay)
```

### Checking Auto-Switch Status

```bash
# View current config
./venv/bin/python -c "
from config import config
print(f'GRID_SIDE: {config.grid.GRID_SIDE}')
print(f'AUTO_SWITCH: {config.grid.AUTO_SWITCH_SIDE_ENABLED}')
print(f'THRESHOLD: {config.grid.SWITCH_THRESHOLD_POINTS} points')
"
```

---

## Pre-Trade Checklist

Before starting the bot or taking a position:

### Market Conditions
- [ ] Trend Score analyzed
- [ ] RSI not in extreme zone (or timing adjusted)
- [ ] Volume confirms direction
- [ ] ATR within acceptable range
- [ ] No major news/events pending

### Bot Configuration
- [ ] Grid side matches recommendation
- [ ] DRY_RUN setting confirmed with user
- [ ] Position sizing appropriate
- [ ] Risk parameters reviewed

### Risk Assessment
- [ ] Drawdown levels understood
- [ ] Stop loss strategy clear
- [ ] Daily loss limit set
- [ ] Balance guard in place

---

## Disclaimer

This skill provides technical analysis based on indicators. It does NOT:
- Guarantee profits
- Account for fundamental factors
- Consider macro events or news
- Replace professional financial advice

Always use proper risk management and only trade with capital you can afford to lose.
