#!/usr/bin/env python3
"""
Trading Analyst - Comprehensive Market Analysis Script

Usage:
    python .claude/skills/trading-analyst/scripts/analyze.py [symbol] [--full] [--json]

Examples:
    python .claude/skills/trading-analyst/scripts/analyze.py SOLUSDT
    python .claude/skills/trading-analyst/scripts/analyze.py SOLUSDT --full
    python .claude/skills/trading-analyst/scripts/analyze.py BTCUSDT --json
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from decimal import Decimal
from strategy_manager import StrategyManager, MarketState
from aster_client import AsterClient
from indicator_analyzer import IndicatorAnalyzer
from config import config


def get_rsi_zone(rsi: float) -> tuple[str, str]:
    """Get RSI zone and risk level."""
    if rsi > 80:
        return "Extreme Overbought", "HIGH"
    elif rsi > 70:
        return "Overbought", "MEDIUM"
    elif rsi < 20:
        return "Extreme Oversold", "HIGH"
    elif rsi < 30:
        return "Oversold", "MEDIUM"
    else:
        return "Neutral", "LOW"


def get_volume_assessment(ratio: float) -> str:
    """Assess volume strength."""
    if ratio > 2.0:
        return "Very High (confirming)"
    elif ratio > 1.3:
        return "High (confirming)"
    elif ratio > 0.8:
        return "Normal"
    elif ratio > 0.5:
        return "Low (weak)"
    else:
        return "Very Low (caution)"


def get_atr_assessment(atr_pct: float) -> str:
    """Assess volatility level."""
    if atr_pct > 10:
        return "Extreme (STOP)"
    elif atr_pct > 5:
        return "High (widen grid)"
    elif atr_pct > 2:
        return "Normal"
    else:
        return "Low"


def get_recommendation(score: int, rsi: float, volume: float) -> tuple[str, str, list[str]]:
    """
    Get trading recommendation based on indicators.

    Returns: (direction, confidence, reasons)
    """
    reasons = []

    # Extreme RSI check
    if rsi < 20:
        if score <= -3:
            return "WAIT", "MEDIUM", [
                "Strong bearish signal but RSI extremely oversold",
                "High probability of relief bounce",
                "Wait for RSI > 30 before SHORT"
            ]
        else:
            return "WAIT (potential LONG)", "MEDIUM", [
                "Extremely oversold, bounce likely",
                "Wait for confirmation before entry"
            ]

    if rsi > 80:
        if score >= 3:
            return "WAIT", "MEDIUM", [
                "Strong bullish signal but RSI extremely overbought",
                "High probability of pullback",
                "Wait for RSI < 70 before LONG"
            ]
        else:
            return "WAIT (potential SHORT)", "MEDIUM", [
                "Extremely overbought, pullback likely",
                "Wait for confirmation before entry"
            ]

    # Strong signals
    if score >= 3:
        confidence = "HIGH" if volume > 1.0 else "MEDIUM"
        reasons = [
            f"Strong bullish trend score: {score}",
            f"Volume {'confirms' if volume > 1.0 else 'weak at'} {volume:.1f}x",
            f"RSI in {'healthy' if 40 < rsi < 70 else 'caution'} zone: {rsi:.1f}"
        ]
        return "LONG", confidence, reasons

    if score <= -3:
        confidence = "HIGH" if volume > 1.0 else "MEDIUM"
        reasons = [
            f"Strong bearish trend score: {score}",
            f"Volume {'confirms' if volume > 1.0 else 'weak at'} {volume:.1f}x",
            f"RSI in {'healthy' if 30 < rsi < 60 else 'caution'} zone: {rsi:.1f}"
        ]
        return "SHORT", confidence, reasons

    # Moderate signals
    if score >= 2:
        confidence = "MEDIUM" if volume > 0.8 else "LOW"
        reasons = [
            f"Moderate bullish trend score: {score}",
            "Consider LONG with smaller position",
            "Wait for stronger confirmation if unsure"
        ]
        return "LEAN LONG", confidence, reasons

    if score <= -2:
        confidence = "MEDIUM" if volume > 0.8 else "LOW"
        reasons = [
            f"Moderate bearish trend score: {score}",
            "Consider SHORT with smaller position",
            "Wait for stronger confirmation if unsure"
        ]
        return "LEAN SHORT", confidence, reasons

    # Neutral
    reasons = [
        f"Unclear trend score: {score}",
        "Market is ranging or choppy",
        "Grid trading may work well here"
    ]
    return "STAY FLAT", "LOW", reasons


def calculate_switch_points(score: int, volume: float, stochrsi_k: float = None) -> tuple[int, list[str]]:
    """Calculate auto-switch points and breakdown."""
    points = 0
    breakdown = []

    # Trend score points
    if abs(score) >= 3:
        points += 2
        breakdown.append(f"Strong signal (|{score}| >= 3): +2")
    elif abs(score) >= 2:
        points += 1
        breakdown.append(f"Moderate signal (|{score}| >= 2): +1")
    else:
        breakdown.append(f"Weak signal (|{score}| < 2): +0")

    # Volume bonus
    if volume > 1.3:
        points += 1
        breakdown.append(f"High volume ({volume:.1f}x > 1.3x): +1")
    else:
        breakdown.append(f"Normal volume ({volume:.1f}x <= 1.3x): +0")

    # StochRSI bonus (if available)
    if stochrsi_k is not None:
        if score > 0 and stochrsi_k < 20:
            points += 1
            breakdown.append(f"StochRSI oversold ({stochrsi_k:.1f} < 20): +1 for LONG")
        elif score < 0 and stochrsi_k > 80:
            points += 1
            breakdown.append(f"StochRSI overbought ({stochrsi_k:.1f} > 80): +1 for SHORT")
        else:
            breakdown.append(f"StochRSI neutral ({stochrsi_k:.1f}): +0")

    return points, breakdown


async def analyze_market(symbol: str, full: bool = False):
    """Run comprehensive market analysis."""
    client = AsterClient()
    sm = StrategyManager(client, None)

    try:
        # Get market analysis
        analysis = await sm.analyze_market(symbol)

        # Calculate derived metrics
        price = float(analysis.current_price)
        atr = float(analysis.atr_value)
        atr_pct = (atr / price) * 100
        rsi_zone, rsi_risk = get_rsi_zone(analysis.rsi)
        volume_assess = get_volume_assessment(analysis.volume_ratio)
        atr_assess = get_atr_assessment(atr_pct)

        # Get recommendation
        direction, confidence, reasons = get_recommendation(
            analysis.trend_score,
            analysis.rsi,
            analysis.volume_ratio
        )

        # Calculate switch points
        points, point_breakdown = calculate_switch_points(
            analysis.trend_score,
            analysis.volume_ratio
        )

        # Build result
        result = {
            "symbol": symbol,
            "price": price,
            "indicators": {
                "trend_score": analysis.trend_score,
                "trend_direction": analysis.trend_direction,
                "rsi": analysis.rsi,
                "rsi_zone": rsi_zone,
                "rsi_risk": rsi_risk,
                "macd_histogram": analysis.macd_histogram,
                "volume_ratio": analysis.volume_ratio,
                "volume_assessment": volume_assess,
                "atr": atr,
                "atr_percent": atr_pct,
                "atr_assessment": atr_assess,
                "ema_fast": float(analysis.ema_fast),
                "ema_slow": float(analysis.ema_slow),
            },
            "market_state": analysis.state.value,
            "recommendation": {
                "direction": direction,
                "confidence": confidence,
                "reasons": reasons
            },
            "auto_switch": {
                "points": points,
                "threshold": config.grid.SWITCH_THRESHOLD_POINTS,
                "would_switch": points >= config.grid.SWITCH_THRESHOLD_POINTS,
                "breakdown": point_breakdown
            },
            "current_config": {
                "grid_side": config.grid.GRID_SIDE,
                "auto_switch_enabled": config.grid.AUTO_SWITCH_SIDE_ENABLED
            }
        }

        return result

    finally:
        await client.close()


def print_analysis(result: dict, full: bool = False):
    """Print analysis in formatted output."""
    print("\n" + "=" * 70)
    print(f"{'MARKET ANALYSIS: ' + result['symbol']:^70}")
    print("=" * 70)

    ind = result["indicators"]
    rec = result["recommendation"]

    # Price and basic info
    print(f"\n{'PRICE & VOLATILITY':^70}")
    print("-" * 70)
    print(f"  Price:      ${result['price']:.4f}")
    print(f"  ATR:        ${ind['atr']:.4f} ({ind['atr_percent']:.2f}%) - {ind['atr_assessment']}")
    print(f"  State:      {result['market_state']}")

    # Trend Score
    print(f"\n{'TREND ANALYSIS':^70}")
    print("-" * 70)
    score = ind['trend_score']
    score_bar = "█" * abs(score) + "░" * (4 - abs(score))
    direction = "BULLISH" if score > 0 else "BEARISH" if score < 0 else "NEUTRAL"
    print(f"  Trend Score: {score:+d} [{score_bar}] {direction}")
    print(f"  Trend:       {ind['trend_direction']}")

    # Indicator breakdown
    print(f"\n  Breakdown:")
    ema_signal = "Bullish" if ind['ema_fast'] > ind['ema_slow'] else "Bearish"
    print(f"    EMA (7/25):    {ema_signal} (Fast: ${ind['ema_fast']:.2f}, Slow: ${ind['ema_slow']:.2f})")
    macd_signal = "Bullish" if ind['macd_histogram'] > 0 else "Bearish"
    print(f"    MACD Hist:     {macd_signal} ({ind['macd_histogram']:.4f})")
    print(f"    RSI (14):      {ind['rsi']:.1f} ({ind['rsi_zone']})")
    print(f"    Volume:        {ind['volume_ratio']:.2f}x ({ind['volume_assessment']})")

    # Risk Assessment
    print(f"\n{'RISK ASSESSMENT':^70}")
    print("-" * 70)
    risk_level = "HIGH" if ind['rsi_risk'] == "HIGH" or ind['atr_percent'] > 5 else "MEDIUM" if ind['rsi_risk'] == "MEDIUM" else "LOW"
    print(f"  Overall Risk: {risk_level}")
    print(f"  RSI Risk:     {ind['rsi_risk']} ({ind['rsi_zone']})")
    print(f"  Volatility:   {ind['atr_assessment']}")

    # Recommendation
    print(f"\n{'RECOMMENDATION':^70}")
    print("-" * 70)
    print(f"  Direction:   {rec['direction']}")
    print(f"  Confidence:  {rec['confidence']}")
    print(f"\n  Reasoning:")
    for reason in rec['reasons']:
        print(f"    • {reason}")

    # Auto-switch info
    if full:
        switch = result["auto_switch"]
        cfg = result["current_config"]
        print(f"\n{'AUTO-SWITCH STATUS':^70}")
        print("-" * 70)
        print(f"  Current Side:   {cfg['grid_side']}")
        print(f"  Auto-Switch:    {'Enabled' if cfg['auto_switch_enabled'] else 'Disabled'}")
        print(f"  Points:         {switch['points']}/{switch['threshold']}")
        print(f"  Would Switch:   {'YES' if switch['would_switch'] else 'NO'}")
        print(f"\n  Point Breakdown:")
        for item in switch['breakdown']:
            print(f"    • {item}")

    # Grid suitability
    print(f"\n{'GRID TRADING SUITABILITY':^70}")
    print("-" * 70)
    if result['market_state'] in ['RANGING_STABLE', 'UNKNOWN']:
        print(f"  Assessment: GOOD - Market is ranging, grid will fill both sides")
    elif result['market_state'] in ['TRENDING_UP', 'TRENDING_DOWN']:
        print(f"  Assessment: POOR - Strong trend, grid will fill one side only")
    elif result['market_state'] == 'RANGING_VOLATILE':
        print(f"  Assessment: MODERATE - Consider widening grid range")
    else:
        print(f"  Assessment: CAUTION - High volatility, consider pausing")

    print("\n" + "=" * 70)


async def main():
    parser = argparse.ArgumentParser(description="Trading Analyst - Market Analysis")
    parser.add_argument("symbol", nargs="?", default="SOLUSDT", help="Trading symbol (default: SOLUSDT)")
    parser.add_argument("--full", action="store_true", help="Show full analysis including auto-switch details")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    result = await analyze_market(args.symbol, args.full)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print_analysis(result, args.full)


if __name__ == "__main__":
    asyncio.run(main())
