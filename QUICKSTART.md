# ⚡ Quick Start - Get Trading in 5 Minutes

<div align="center">

**From zero to AI trader in 300 seconds. Let's go! 🚀**

</div>

---

## 🚀 Fastest Way to Start

```bash
# 1. Clone the repo
git clone https://github.com/VOTRE_USERNAME/aster-vibe-trader.git
cd aster-vibe-trader

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure your API keys
cp config.env.example config.env
nano config.env  # Add your AsterDEX API keys

# 4. Launch the trading bot
python run_opportunity_hunter.py
```

## 🎨 Want the Dashboard Too?

Open a **new terminal** and run:

```bash
cd aster-vibe-trader
streamlit run dashboard.py
```

Then open: **http://localhost:8501** 🎯

---

## 🎯 That's it!

Your AI trader is now:
- 🔍 **Scanning** all perpetual USDT pairs
- 🧠 **Analyzing** with DeepSeek-v3.1 AI
- 💰 **Trading** automatically with x20 leverage
- 📊 **Visible** on your live dashboard

---

## 🔧 Prerequisites

### 1. Python 3.9+
```bash
python --version  # Should be 3.9 or higher
```

### 2. Ollama + DeepSeek
```bash
# Install Ollama from https://ollama.ai
ollama pull deepseek-v3.1:671b-cloud
```

### 3. AsterDEX Account
- Sign up at [AsterDEX](https://asterdex.com)
- Generate API keys
- Add to `config.env`

---

## 🆘 Troubleshooting

### Bot not starting?

**Check Ollama:**
```bash
ollama list
# Should show: deepseek-v3.1:671b-cloud

ollama serve  # Start Ollama if not running
```

**Check API keys:**
```bash
grep ASTERDEX_API_KEY config.env
# Should NOT be "your_asterdex_api_key_here"
```

**Check balance:**
- Need at least 10 USDT on AsterDEX
- Minimum 6 USDT per trade

### Dashboard not loading?

```bash
# Upgrade Streamlit
pip install streamlit --upgrade

# Try different port
streamlit run dashboard.py --server.port 8502
```

### "Module not found" errors?

```bash
pip install -r requirements.txt --upgrade
```

---

## 📊 First Steps After Launch

### 1. Monitor the Bot (3 minutes)
- Watch the console output
- Check for "🎯 CHASSEUR D'OPPORTUNITÉS" message
- Verify market scanning works
- Wait for first AI analysis

### 2. Check the Dashboard (2 minutes)
- Open http://localhost:8501
- See Overview page
- Check Opportunities scanner
- Review AI Reasoning log

### 3. Wait for First Trade (varies)
- Bot scans every 3 minutes
- Needs 60%+ confidence to trade
- First trade can take 5-30 minutes
- Be patient! Quality > quantity

---

## 🎓 Understanding the Output

### Console Messages

```
🎯 CHASSEUR D'OPPORTUNITÉS
✅ Good! Bot started successfully

📊 Scanning 47 pairs...
✅ Good! Market data loading

🧠 DeepSeek analyzing BTCUSDT...
✅ Good! AI is working

💰 Opening BUY position on SOLUSDT
✅ Good! Trade executed

🔍 Thread de surveillance SL/TP démarré
✅ Good! Position monitoring active
```

### Dashboard Sections

- **Overview**: Current position, P&L, stats
- **Opportunities**: All pairs scanned with scores
- **AI Reasoning**: Full prompts and responses
- **Trade History**: All executed trades
- **Settings**: Bot configuration (read-only)

---

## ⚙️ Quick Configuration

Edit `config.py` to adjust:

```python
# Risk Management
LEVERAGE = 20                    # x20 leverage
TRADE_AMOUNT_PERCENT = 0.20     # 20% capital per trade
STOP_LOSS_PERCENT = 0.005       # 0.5% stop loss
TAKE_PROFIT_PERCENT = 0.01      # 1% take profit

# AI Settings
MIN_CONFIDENCE_SCORE = 60       # Minimum 60% to trade
CHECK_INTERVAL = 180            # Scan every 3 minutes
MONITOR_INTERVAL = 30           # Check positions every 30s
```

---

## 🚨 Safety First

### Before Going Live

1. **Test with small amount** (10-20 USDT)
2. **Monitor for first hour**
3. **Verify TP/SL work correctly**
4. **Check dashboard updates**
5. **Review first few trades**

### Emergency Stop

```bash
# In bot terminal:
Ctrl + C

# Bot will:
# 1. Stop scanning
# 2. Close open positions
# 3. Exit cleanly
```

---

## 📈 Next Steps

### After First Day
- [ ] Review trade history
- [ ] Check win rate
- [ ] Analyze AI decisions
- [ ] Adjust confidence threshold if needed

### To Scale Up
- [ ] Increase capital gradually
- [ ] Monitor performance for 1 week
- [ ] Fine-tune parameters
- [ ] Consider multiple instances

### To Learn More
- 📚 [Full Setup Guide](SETUP.md)
- 🧠 [AI Prompts Documentation](docs/AI_PROMPTS.md)
- 📈 [Trading Strategy](docs/TRADING_STRATEGY.md)
- 🔒 [Security Guide](SECURITY.md)

---

## 💬 Need Help?

- 📧 **Email**: DEXBLOCK@PROTONMAIL.COM
- 🐛 **Issues**: [GitHub Issues](../../issues)
- 📖 **Docs**: Read the [full documentation](README.md)

---

## 🎉 You're All Set!

**Your AI trading journey starts now.** 

Let the bot hunt opportunities while you sip coffee. ☕

*Welcome to the future of trading! 🤖💰*

---

<div align="center">

**🏆 Built for Aster Vibe Trading Arena**

*Let's vibe. Let's trade. Let's win.* 🚀

[⬅️ Back to Main README](README.md)

</div>

