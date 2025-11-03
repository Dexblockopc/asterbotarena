🤖 Aster Vibe Trader
Autonomous AI Trading Bot

AI Trading Reimagined — Not your average bot. This AI actually thinks.

🎯 Overview

Aster Vibe Trader is a fully autonomous AI trading bot powered by DeepSeek-v3.1 (671B parameters).
It analyzes crypto markets, identifies high-probability opportunities, and executes trades in real-time on AsterDEX.

🧠 It doesn’t follow pre-coded rules — it reasons.
⚙️ It learns, adapts, and improves continuously.
💰 It trades 24/7, fully autonomous and self-optimizing.

🌟 Key Features

🧠 AI-Powered Decisions – DeepSeek analyzes technical indicators, sentiment, and volatility.

🎯 Multi-Pair Scanning – Finds the best trading opportunities across all USDT pairs.

⚡ Real-Time Execution – Automated trades with dynamic TP/SL management.

🛡️ Smart Risk Control – Intelligent position sizing and capital protection.

📊 Live Dashboard – Visualizes AI reasoning and trading performance in real time.

🔄 Continuous Learning – AI improves its strategy after every trade.

🧱 Architecture
1. Market Scanning → Collects price, volume, indicators from AsterDEX
2. AI Analysis → DeepSeek evaluates momentum, volatility, and sentiment
3. Decision Making → Determines trade side, position size, TP/SL
4. Execution → Trades via AsterDEX API and monitors positions
5. Learning → Reviews outcomes and adapts strategies

🧠 AI Reasoning Example

Prompt sent to the AI:

Analyze BTCUSDT:
RSI: 65.3 | MACD: bullish | Volume: +35% | 24h Change: +4.2%
Should we trade? What direction? Confidence level?


AI Response:

{
 "action": "BUY",
 "confidence": 78,
 "reasoning": "Strong bullish momentum confirmed by MACD and rising volume.",
 "take_profit": "1.5% above entry",
 "stop_loss": "0.5% below entry"
}

🚀 Quick Start
Prerequisites

Python 3.9+

AsterDEX API keys

Ollama with DeepSeek-v3.1 model

Setup
git clone https://github.com/Dexblockopc/asterbotarena.git
cd asterbotarena
pip install -r requirements.txt
cp config.env.example config.env
# → Add your API keys in config.env
python run_opportunity_hunter.py

Launch the Dashboard
streamlit run dashboard.py


Access it at: http://localhost:8501

📁 Project Structure
asterbotarena/
├── run_opportunity_hunter.py   # Core logic
├── dashboard.py                # Streamlit dashboard
├── asterdex_client.py          # AsterDEX API integration
├── ollama_analyzer.py          # DeepSeek AI processing
├── technical_analysis.py       # Technical indicators
├── config.py                   # Configuration file
├── docs/                       # Documentation
├── logs/trades.json            # Trade history
└── screenshots/                # Dashboard screenshots

⚙️ Main Configuration (config.py)
LEVERAGE = 20
TRADE_AMOUNT_PERCENT = 0.20
STOP_LOSS_PERCENT = 0.005
TAKE_PROFIT_PERCENT = 0.01
MAX_DAILY_LOSS = 0.20
MIN_CONFIDENCE_SCORE = 60
AI_ANALYSIS_INTERVAL = 180
POSITION_MONITOR_INTERVAL = 30

🔒 Security & Disclaimer

API Keys must remain in .env (never commit them).

Risk Warning: Trading leveraged crypto carries significant risk of loss.

Educational Use Only: This bot is designed for learning and competition.

Always start with small amounts before scaling up.

📜 License

MIT License — Free to use, modify, and distribute.

👥 Team

Developer: DexBlock Team
Contact: DEXBLOCK@PROTONMAIL.COM

🏆 Aster Vibe Trading Arena

🏅 Official Aster Vibe Trading Arena Entry

💰 Prize Pool: $50,000 in $ASTER

📅 Period: October – November 2025

🎯 Criteria: Performance, Innovation, UX, Code Quality

💬 Why This Bot Stands Out

🧠 Real AI reasoning, not static logic

🔄 Adaptive learning from every trade

📈 Multi-pair intelligence across all markets

🔍 Full transparency via logs and dashboard

🧩 Production-grade with robust risk control

This isn’t just another trading bot.
It’s the future of decentralized trading —
an AI that truly vibes with the market. 🚀💰