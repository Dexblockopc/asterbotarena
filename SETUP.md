# 🚀 Aster Vibe Trader - Setup Guide

## Quick Start

Get your AI trading bot running in **5 minutes**!

---

## Prerequisites

### 1. Python Installation
```bash
# Check Python version (must be 3.9+)
python --version

# If not installed, download from:
# https://www.python.org/downloads/
```

### 2. Ollama + DeepSeek Model
```bash
# Install Ollama
# Windows: Download from https://ollama.ai/download
# Mac: brew install ollama
# Linux: curl https://ollama.ai/install.sh | sh

# Pull DeepSeek-v3.1 model
ollama pull deepseek-v3.1:671b-cloud

# Verify installation
ollama list
```

### 3. AsterDEX API Keys
1. Create account on [AsterDEX](https://asterdex.com/)
2. Go to API Management
3. Create new API key with permissions:
   - Read account data
   - Place orders
   - View positions
4. Save your API Key and Secret Key

---

## Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/aster-vibe-trader.git
cd aster-vibe-trader
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure API Keys
```bash
# Copy example config
cp config.env.example config.env

# Edit config.env with your API keys
# Windows: notepad config.env
# Mac/Linux: nano config.env
```

**config.env content:**
```env
ASTERDEX_API_KEY=your_api_key_here
ASTERDEX_SECRET_KEY=your_secret_key_here
ASTERDEX_API_URL=https://fapi.asterdex.com
```

---

## Running the Bot

### Option 1: Run Trading Bot
```bash
python run_opportunity_hunter.py
```

You should see:
```
====================================================================================================
🎯 CHASSEUR D'OPPORTUNITÉS - MULTI-PAIRES ASTERDEX
====================================================================================================
📊 STRATÉGIE:
  1. Scanner TOUTES les paires perpetuelles USDT
  2. Analyser chaque paire avec DeepSeek-v3.1
  3. Sélectionner la MEILLEURE opportunité
  4. Trader cette opportunité avec x20
====================================================================================================

🚀 DÉMARRAGE DU CHASSEUR D'OPPORTUNITÉS...
   ⏱️  Intervalle: 180s (3 minutes)
   🎚️  Levier: x20
   🛡️  Stop Loss: 0.5%
   🎯 Take Profit: 1.0%
   🔍 Surveillance SL/TP: Toutes les 30s
   (Appuie sur Ctrl+C pour arrêter)
```

### Option 2: Run Dashboard (Separate Terminal)
```bash
# Open a new terminal/command prompt
cd aster-vibe-trader
streamlit run dashboard.py
```

Access dashboard at: **http://localhost:8501**

---

## Verifying Everything Works

### 1. Check Ollama Connection
```bash
ollama list

# Should show:
# deepseek-v3.1:671b-cloud
```

### 2. Test API Connection
```python
python -c "from asterdex_client import AsterDEXClient; from config import Config; client = AsterDEXClient(Config.ASTERDEX_API_KEY, Config.ASTERDEX_SECRET_KEY, Config.ASTERDEX_API_URL); print('Balance:', client.get_balance())"
```

### 3. Verify Bot Starts
```bash
python run_opportunity_hunter.py

# Let it run for 1 minute, then press Ctrl+C
# You should see market scanning messages
```

---

## Configuration Options

Edit `config.py` to customize:

### Trading Parameters
```python
LEVERAGE = 20                    # Leverage multiplier (1-100)
TRADE_AMOUNT_PERCENT = 0.20     # Percentage of capital per trade
MIN_TRADE_MARGIN = 6.0          # Minimum USDT per trade
```

### Risk Management
```python
STOP_LOSS_PERCENT = 0.005       # 0.5% stop loss
TAKE_PROFIT_PERCENT = 0.01      # 1% take profit
MAX_LOSS_PER_POSITION = 0.10    # Max -10% loss per position
MAX_DAILY_LOSS = 0.20           # Max -20% daily loss
```

### AI Settings
```python
MIN_CONFIDENCE_SCORE = 60       # Minimum AI confidence to trade
CHECK_INTERVAL = 180            # Seconds between opportunity scans
MONITOR_INTERVAL = 30           # Seconds between position checks
```

---

## Troubleshooting

### Issue: "Module not found" errors
**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

### Issue: "Ollama not responding"
**Solution:**
```bash
# Check if Ollama is running
ollama serve

# In another terminal
ollama list
```

### Issue: "API authentication failed"
**Solution:**
1. Double-check your API keys in `config.env`
2. Ensure no extra spaces or quotes
3. Verify keys are active on AsterDEX

### Issue: "Insufficient balance"
**Solution:**
- Deposit at least 10 USDT to AsterDEX account
- Minimum recommended: 50 USDT for meaningful trading

### Issue: Dashboard not loading
**Solution:**
```bash
# Install streamlit
pip install streamlit --upgrade

# Run with verbose output
streamlit run dashboard.py --logger.level=debug
```

---

## Safety Tips

### Start Small
1. **Test with minimum capital** (10-20 USDT)
2. **Monitor for first hour** to ensure everything works
3. **Gradually increase** capital once comfortable

### Monitor Actively
1. **Keep dashboard open** during trading hours
2. **Check logs** regularly for unusual behavior
3. **Set alerts** for significant P&L changes

### Risk Management
1. **Never risk more than 5%** of your total portfolio
2. **Use stop losses** (already built-in)
3. **Set daily loss limits** (already built-in)
4. **Have emergency stop plan** (Ctrl+C stops bot)

---

## Running 24/7 (Advanced)

### Option 1: Screen (Linux/Mac)
```bash
screen -S aster-bot
python run_opportunity_hunter.py
# Press Ctrl+A then D to detach
# screen -r aster-bot to reattach
```

### Option 2: Tmux (Linux/Mac)
```bash
tmux new -s aster-bot
python run_opportunity_hunter.py
# Press Ctrl+B then D to detach
# tmux attach -t aster-bot to reattach
```

### Option 3: Windows Service
Create a Windows service using NSSM:
```powershell
# Download NSSM from nssm.cc
nssm install AsterBot "C:\path\to\python.exe" "C:\path\to\run_opportunity_hunter.py"
nssm start AsterBot
```

### Option 4: Cloud Deployment
Deploy to:
- AWS EC2
- Google Cloud Compute
- DigitalOcean Droplet
- Heroku (with worker dyno)

---

## Updating the Bot

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart bot
python run_opportunity_hunter.py
```

---

## Monitoring Performance

### View Logs
```bash
# Trade logs
cat logs/trades.json

# AI prompts
cat logs/ai_prompts.json

# Error logs
tail -f logs/errors.log
```

### Dashboard Metrics
Access **http://localhost:8501** to view:
- Real-time P&L
- Win/loss ratio
- AI reasoning for each trade
- Position monitoring
- Performance charts

---

## Getting Help

### Documentation
- [Trading Strategy](docs/TRADING_STRATEGY.md)
- [AI Prompts](docs/AI_PROMPTS.md)
- [API Usage](docs/API_USAGE.md)

### Support
- **Telegram**: @yourtelegram
- **Email**: your@email.com
- **GitHub Issues**: [Report a bug](https://github.com/yourusername/aster-vibe-trader/issues)

---

## Next Steps

1. ✅ Bot is running
2. ✅ Dashboard is accessible
3. ✅ First trade executed
4. 📊 Monitor for 24 hours
5. 📈 Review performance
6. ⚙️ Optimize parameters
7. 🚀 Scale up capital

---

**Happy Trading! Let's vibe with the markets! 🤖💰**

