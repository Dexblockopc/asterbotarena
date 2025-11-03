# 🧠 AI Prompts Documentation

## Overview

This document details all prompts sent to **DeepSeek-v3.1** and the expected responses. Our bot uses natural language to communicate with the AI, enabling genuine reasoning rather than hardcoded logic.

---

## 1. Market Analysis Prompt

### Purpose
Analyze a specific trading pair and determine if there's a trading opportunity.

### Prompt Template
```
Analyze {PAIR} for trading opportunities:

TECHNICAL INDICATORS:
- RSI (14): {RSI_VALUE}
- MACD: {MACD_VALUE} ({MACD_SIGNAL})
- Bollinger Bands: {BB_POSITION}
- 24h Volume: ${VOLUME} ({VOLUME_CHANGE}%)
- Price Change 24h: {PRICE_CHANGE}%
- Support: ${SUPPORT_LEVEL}
- Resistance: ${RESISTANCE_LEVEL}
- Moving Averages: MA(20)=${MA20}, MA(50)=${MA50}
- Volume Profile: {VOLUME_PROFILE}

MARKET CONTEXT:
- Market Trend: {TREND}
- Volatility: {VOLATILITY}
- Recent News: {NEWS_SENTIMENT}

QUESTION: Should we trade this pair? What direction? What confidence level?

Respond in JSON format:
{
  "action": "BUY" | "SELL" | "HOLD",
  "confidence": 0-100,
  "reasoning": "Your detailed analysis",
  "take_profit": "Suggested TP level with reasoning",
  "stop_loss": "Suggested SL level with reasoning"
}
```

### Example Response
```json
{
  "action": "BUY",
  "confidence": 82,
  "reasoning": "Strong bullish momentum confirmed by MACD bullish crossover and RSI at 65.3 (strength without overbought). 24h volume surge of +35% indicates institutional interest. Price is testing the upper Bollinger Band with solid support at $92,500, suggesting continuation of the uptrend. The 4.2% daily gain is backed by volume, not speculation. Risk/reward ratio is favorable for a long entry.",
  "take_profit": "$95,000 - This is the next major resistance level. A 1.5% gain is realistic given the current momentum and volume. Conservative target to ensure profit-taking before potential rejection.",
  "stop_loss": "$92,800 - Placed just below the recent support and below the 20-period MA. This represents a 0.5% risk, giving us a 3:1 reward-to-risk ratio. Tight enough to protect capital but loose enough to avoid noise."
}
```

---

## 2. Position Review Prompt

### Purpose
Review an open position and decide whether to adjust TP/SL or close early.

### Prompt Template
```
Review open position:

POSITION DETAILS:
- Pair: {PAIR}
- Side: {SIDE}
- Entry Price: ${ENTRY_PRICE}
- Current Price: ${CURRENT_PRICE}
- Current P&L: {PNL_PERCENT}%
- Take Profit: ${TP}
- Stop Loss: ${SL}
- Time in Position: {DURATION} minutes
- Original Reasoning: {ORIGINAL_REASONING}

CURRENT MARKET CONDITIONS:
- RSI: {CURRENT_RSI}
- MACD: {CURRENT_MACD}
- Volume: {CURRENT_VOLUME} ({VOLUME_CHANGE}% vs entry)
- Price Action: {PRICE_ACTION}
- Support/Resistance: {LEVELS}

QUESTION: Should we hold, adjust TP/SL, or close the position?

Respond in JSON format:
{
  "action": "HOLD" | "ADJUST" | "CLOSE",
  "confidence": 0-100,
  "reasoning": "Your analysis",
  "new_take_profit": "New TP if adjusting, null otherwise",
  "new_stop_loss": "New SL if adjusting, null otherwise"
}
```

### Example Response
```json
{
  "action": "ADJUST",
  "confidence": 75,
  "reasoning": "Position is performing well with +2.1% unrealized profit. However, RSI is now at 78 (overbought territory) and volume is declining, suggesting the momentum is weakening. We should secure some profit by moving our TP closer and tightening our SL to breakeven to eliminate downside risk while allowing for one final push to resistance.",
  "new_take_profit": "$94,200 - Moved from $95,000 to a more realistic level given weakening momentum. This captures 2.8% profit and reduces risk of reversal.",
  "new_stop_loss": "$93,150 - Moved to breakeven (entry price). This locks in our downside protection while allowing for potential continuation. If price reverses, we exit with no loss."
}
```

---

## 3. Performance Analysis Prompt

### Purpose
Periodic review of bot's overall performance and strategy adjustments.

### Prompt Template
```
Analyze bot performance and recommend strategy adjustments:

PERFORMANCE METRICS:
- Total Trades: {TOTAL_TRADES}
- Win Rate: {WIN_RATE}%
- Total P&L: ${TOTAL_PNL}
- Average P&L per Trade: ${AVG_PNL}
- Best Trade: ${BEST_TRADE}
- Worst Trade: ${WORST_TRADE}
- Average Trade Duration: {AVG_DURATION} minutes

RECENT TRADES:
{LAST_10_TRADES}

CURRENT SETTINGS:
- Leverage: x{LEVERAGE}
- Stop Loss: {SL}%
- Take Profit: {TP}%
- Min Confidence: {MIN_CONFIDENCE}%
- Position Size: {POSITION_SIZE}%

QUESTION: How is the bot performing? Should we adjust any parameters?

Respond in JSON format:
{
  "evaluation": "EXCELLENT" | "GOOD" | "FAIR" | "POOR",
  "analysis": "Your assessment",
  "recommendations": [
    "List of suggested adjustments"
  ],
  "should_continue": true | false
}
```

### Example Response
```json
{
  "evaluation": "GOOD",
  "analysis": "The bot is performing well with a 68% win rate and positive total P&L of $1,234. However, I notice that losing trades are larger on average than winning trades (-2.3% vs +1.8%), suggesting our risk/reward ratio could be improved. The average trade duration of 45 minutes is reasonable for our strategy. Win rate above 65% is strong, but we're leaving profit on the table.",
  "recommendations": [
    "Increase Take Profit from 1% to 1.5% to improve reward/risk ratio",
    "Consider reducing leverage from x20 to x15 on pairs with higher volatility",
    "Raise minimum confidence threshold from 60% to 65% to filter out marginal opportunities",
    "Implement trailing stop loss when position reaches +1% profit"
  ],
  "should_continue": true
}
```

---

## 4. Risk Assessment Prompt

### Purpose
Evaluate if current market conditions warrant trading or if we should pause.

### Prompt Template
```
Assess current market risk level:

MARKET CONDITIONS:
- Bitcoin Dominance: {BTC_DOMINANCE}%
- Market Cap Change 24h: {MC_CHANGE}%
- Fear & Greed Index: {FG_INDEX} ({FG_LEVEL})
- Top Gainers: {TOP_GAINERS}
- Top Losers: {TOP_LOSERS}
- Overall Volatility: {VOLATILITY}

BOT STATUS:
- Open Positions: {OPEN_POSITIONS}
- Daily P&L: ${DAILY_PNL}
- Recent Win Rate: {RECENT_WIN_RATE}%

QUESTION: Is it safe to continue trading or should we pause?

Respond in JSON format:
{
  "risk_level": "LOW" | "MEDIUM" | "HIGH" | "EXTREME",
  "should_trade": true | false,
  "reasoning": "Your assessment",
  "precautions": ["List of risk management measures"]
}
```

### Example Response
```json
{
  "risk_level": "MEDIUM",
  "should_trade": true,
  "reasoning": "Market conditions show moderate volatility with a Fear & Greed Index of 45 (neutral fear). Bitcoin dominance is stable at 54%, indicating altcoins aren't in panic mode. However, we've seen a -2.3% market cap decline in 24h, suggesting some caution is warranted. Our bot's recent performance is solid (67% win rate), so we can continue trading but with increased selectivity.",
  "precautions": [
    "Increase minimum confidence threshold to 70% for the next 4 hours",
    "Reduce position size from 20% to 15% until market stabilizes",
    "Avoid pairs with < $10M 24h volume to minimize slippage risk",
    "Set maximum daily loss limit at -5% and pause if reached"
  ]
}
```

---

## 5. Emergency Response Prompt

### Purpose
Get immediate AI guidance during unexpected market events.

### Prompt Template
```
URGENT: Respond to market event:

EVENT DETAILS:
- Type: {EVENT_TYPE}
- Description: {EVENT_DESCRIPTION}
- Market Impact: {IMPACT}

CURRENT EXPOSURE:
- Open Positions: {POSITIONS}
- Total Exposure: ${EXPOSURE}
- Unrealized P&L: ${UNREALIZED_PNL}

QUESTION: What immediate actions should we take?

Respond in JSON format with IMMEDIATE recommendations:
{
  "severity": "CRITICAL" | "HIGH" | "MEDIUM" | "LOW",
  "immediate_actions": ["List of actions to take NOW"],
  "reasoning": "Brief explanation"
}
```

### Example Response
```json
{
  "severity": "HIGH",
  "immediate_actions": [
    "CLOSE all positions immediately at market price",
    "PAUSE trading for 2 hours minimum",
    "ENABLE capital preservation mode",
    "MONITOR market for stabilization signals",
    "WAIT for BTC to establish new support before resuming"
  ],
  "reasoning": "Major exchange hack announced causing flash crash. Market is in panic mode with extreme volatility. Our open long positions are at risk of cascading liquidations. Protecting capital is priority #1. Better to close with small loss now than risk larger losses in chaos. Wait for dust to settle."
}
```

---

## AI Response Parsing

### How We Parse AI Responses

1. **Extract JSON** from response text
2. **Validate required fields** (action, confidence, reasoning)
3. **Sanitize values** (ensure confidence is 0-100)
4. **Log full response** for dashboard display
5. **Execute decision** based on action field

### Error Handling

If AI response is malformed:
1. Log the error
2. Request clarification with simpler prompt
3. If still fails, default to HOLD action
4. Alert dashboard of parsing issue

---

## Prompt Engineering Best Practices

1. **Be Specific**: Provide concrete numbers, not vague descriptions
2. **Structure Data**: Use clear sections and formatting
3. **Request JSON**: Ensures parseable responses
4. **Include Context**: Give AI full picture for better decisions
5. **Ask Clear Questions**: One primary question per prompt
6. **Provide Examples**: In system prompt, show desired response format

---

## Model Configuration

```python
model = "deepseek-v3.1:671b-cloud"
temperature = 0.7  # Balance between creativity and consistency
max_tokens = 1000  # Sufficient for detailed reasoning
timeout = 120s     # Allow time for complex analysis
```

---

## Continuous Improvement

We log every prompt/response pair to:
- Analyze AI decision quality
- Identify patterns in successful trades
- Refine prompts for better performance
- Train future fine-tuned models

---

**This is the core of our AI agent's intelligence. The prompts ARE the strategy.**

