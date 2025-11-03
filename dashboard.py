"""
🎨 ASTER VIBE TRADER - DASHBOARD
=================================

Dashboard Streamlit pour visualiser en temps réel:
- Les opportunités détectées par l'IA
- Les prompts envoyés à DeepSeek
- Les positions ouvertes/fermées
- Les performances de trading
- La logique de décision de l'IA
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json
import os
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="Aster Vibe Trader Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #667eea;
    }
    .opportunity-high {
        background-color: #d4edda;
        padding: 0.5rem;
        border-radius: 0.3rem;
        border-left: 3px solid #28a745;
    }
    .opportunity-medium {
        background-color: #fff3cd;
        padding: 0.5rem;
        border-radius: 0.3rem;
        border-left: 3px solid #ffc107;
    }
    .ai-reasoning {
        background-color: #e7f3ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #0066cc;
        font-style: italic;
    }
</style>
""", unsafe_allow_html=True)

# Titre principal
st.markdown('<h1 class="main-header">🤖 Aster Vibe Trader Dashboard</h1>', unsafe_allow_html=True)
st.markdown("### Autonomous AI Trading System powered by DeepSeek-v3.1")
st.markdown("---")

# Fonctions utilitaires
@st.cache_data(ttl=30)
def load_trade_history():
    """Charge l'historique des trades depuis le fichier JSON"""
    trade_file = Path("logs/trades.json")
    if trade_file.exists():
        with open(trade_file, 'r') as f:
            return json.load(f)
    return []

@st.cache_data(ttl=10)
def load_ai_prompts():
    """Charge les prompts AI depuis le fichier de log"""
    prompt_file = Path("logs/ai_prompts.json")
    if prompt_file.exists():
        with open(prompt_file, 'r') as f:
            return json.load(f)
    return []

@st.cache_data(ttl=30)
def load_current_position():
    """Charge la position actuelle depuis le fichier"""
    position_file = Path("logs/current_position.json")
    if position_file.exists():
        with open(position_file, 'r') as f:
            return json.load(f)
    return None

def calculate_stats(trades):
    """Calcule les statistiques de trading"""
    if not trades:
        return {
            'total_trades': 0,
            'win_rate': 0,
            'total_pnl': 0,
            'avg_pnl': 0,
            'best_trade': 0,
            'worst_trade': 0
        }
    
    winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
    total_pnl = sum(t.get('pnl', 0) for t in trades)
    
    return {
        'total_trades': len(trades),
        'win_rate': (len(winning_trades) / len(trades)) * 100 if trades else 0,
        'total_pnl': total_pnl,
        'avg_pnl': total_pnl / len(trades) if trades else 0,
        'best_trade': max((t.get('pnl', 0) for t in trades), default=0),
        'worst_trade': min((t.get('pnl', 0) for t in trades), default=0)
    }

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x80/667eea/ffffff?text=ASTER+VIBE", use_column_width=True)
    st.markdown("---")
    
    st.markdown("### 📊 Navigation")
    page = st.radio(
        "Select Page:",
        ["🏠 Overview", "🔍 Opportunities", "🧠 AI Reasoning", "📈 Trade History", "⚙️ Settings"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### 🔄 Auto-Refresh")
    auto_refresh = st.checkbox("Enable", value=True)
    if auto_refresh:
        refresh_interval = st.slider("Interval (s)", 5, 60, 10)
        st.markdown(f"*Refreshing every {refresh_interval}s*")
    
    st.markdown("---")
    st.markdown("### 📊 Competition Stats")
    st.metric("Prize Pool", "$50,000", "in $ASTER")
    st.metric("Deadline", "Nov 3, 2025", "23:59 UTC")
    
    st.markdown("---")
    st.markdown("### 🏆 Aster Vibe Trading Arena")
    st.markdown("[Competition Details](https://docs.google.com/forms/d/e/1FAIpQLSec1djMDbhN-mhrNORoxHeRlMDx-Ht9RzYv0P4x8Ico5zBK5A/viewform)")

# Page: Overview
if page == "🏠 Overview":
    st.header("📊 Live Trading Overview")
    
    # Métriques principales
    trades = load_trade_history()
    stats = calculate_stats(trades)
    current_position = load_current_position()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Trades",
            stats['total_trades'],
            delta=None
        )
    
    with col2:
        st.metric(
            "Win Rate",
            f"{stats['win_rate']:.1f}%",
            delta=f"+{stats['win_rate'] - 50:.1f}%" if stats['win_rate'] > 50 else f"{stats['win_rate'] - 50:.1f}%"
        )
    
    with col3:
        st.metric(
            "Total P&L",
            f"${stats['total_pnl']:.2f}",
            delta=f"+${stats['total_pnl']:.2f}" if stats['total_pnl'] > 0 else f"${stats['total_pnl']:.2f}"
        )
    
    with col4:
        st.metric(
            "Avg P&L per Trade",
            f"${stats['avg_pnl']:.2f}",
            delta=None
        )
    
    st.markdown("---")
    
    # Position actuelle
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💼 Current Position")
        if current_position:
            st.success("🟢 Position Active")
            
            pos_col1, pos_col2, pos_col3 = st.columns(3)
            with pos_col1:
                st.markdown(f"**Pair:** {current_position.get('pair', 'N/A')}")
                st.markdown(f"**Side:** {current_position.get('side', 'N/A')}")
            with pos_col2:
                st.markdown(f"**Entry:** ${current_position.get('entry_price', 0):.2f}")
                st.markdown(f"**Current:** ${current_position.get('current_price', 0):.2f}")
            with pos_col3:
                pnl = current_position.get('pnl_percent', 0)
                color = "green" if pnl > 0 else "red"
                st.markdown(f"**P&L:** <span style='color:{color};font-weight:bold'>{pnl:+.2f}%</span>", unsafe_allow_html=True)
                st.markdown(f"**TP:** ${current_position.get('take_profit', 0):.2f}")
            
            # Barre de progression vers TP/SL
            entry = current_position.get('entry_price', 0)
            current = current_position.get('current_price', 0)
            tp = current_position.get('take_profit', 0)
            sl = current_position.get('stop_loss', 0)
            
            if entry > 0:
                if current_position.get('side') == 'BUY':
                    progress = ((current - entry) / (tp - entry)) * 100 if tp > entry else 0
                else:
                    progress = ((entry - current) / (entry - tp)) * 100 if entry > tp else 0
                
                progress = max(0, min(100, progress))
                st.progress(progress / 100)
                st.caption(f"Progress to TP: {progress:.1f}%")
        else:
            st.info("⚪ No Active Position")
            st.markdown("*Scanning for opportunities...*")
    
    with col2:
        st.subheader("🎯 Bot Status")
        st.success("🟢 Bot Running")
        st.markdown(f"**Last Update:** {datetime.now().strftime('%H:%M:%S')}")
        st.markdown(f"**Monitoring Interval:** 30s")
        st.markdown(f"**Leverage:** x20")
        st.markdown(f"**Risk per Trade:** 20%")
    
    st.markdown("---")
    
    # Graphique P&L
    if trades:
        st.subheader("📈 P&L Over Time")
        
        df = pd.DataFrame(trades)
        df['cumulative_pnl'] = df['pnl'].cumsum()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['cumulative_pnl'],
            mode='lines+markers',
            name='Cumulative P&L',
            line=dict(color='#667eea', width=3),
            fill='tozeroy',
            fillcolor='rgba(102, 126, 234, 0.2)'
        ))
        
        fig.update_layout(
            title="Cumulative P&L",
            xaxis_title="Date",
            yaxis_title="P&L (USDT)",
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)

# Page: Opportunities
elif page == "🔍 Opportunities":
    st.header("🔍 Market Opportunities Scan")
    st.markdown("*AI-powered opportunity detection across all perpetual USDT pairs*")
    
    # Simuler des opportunités (en prod, charger depuis un fichier)
    opportunities = [
        {'pair': 'BTCUSDT', 'score': 82, 'action': 'BUY', 'reasoning': 'Strong bullish momentum with MACD crossover and high volume'},
        {'pair': 'ETHUSDT', 'score': 76, 'action': 'SELL', 'reasoning': 'Bearish divergence on RSI, volume declining'},
        {'pair': 'SOLUSDT', 'score': 68, 'action': 'BUY', 'reasoning': 'Breakout above resistance with volume confirmation'},
        {'pair': 'BNBUSDT', 'score': 55, 'action': 'BUY', 'reasoning': 'Moderate bullish signals, but low volume'},
        {'pair': 'XRPUSDT', 'score': 45, 'action': 'SELL', 'reasoning': 'Weak momentum, consolidation phase'},
    ]
    
    # Afficher les meilleures opportunités
    st.subheader("🏆 Top Opportunities (Score > 60%)")
    
    for opp in opportunities:
        if opp['score'] >= 60:
            with st.expander(f"**{opp['pair']}** - Score: {opp['score']}% - Action: {opp['action']}", expanded=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"<div class='ai-reasoning'>🧠 **AI Reasoning:** {opp['reasoning']}</div>", unsafe_allow_html=True)
                
                with col2:
                    color = "green" if opp['action'] == 'BUY' else "red"
                    st.markdown(f"<h2 style='color:{color};text-align:center'>{opp['action']}</h2>", unsafe_allow_html=True)
                    st.markdown(f"<p style='text-align:center;font-size:2rem;font-weight:bold'>{opp['score']}%</p>", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📊 All Scanned Pairs")
    
    df_opp = pd.DataFrame(opportunities)
    st.dataframe(
        df_opp.style.background_gradient(subset=['score'], cmap='RdYlGn'),
        use_container_width=True,
        height=300
    )

# Page: AI Reasoning
elif page == "🧠 AI Reasoning":
    st.header("🧠 AI Decision-Making Process")
    st.markdown("*Complete transparency into DeepSeek-v3.1 prompts and responses*")
    
    # Exemple de prompt/réponse
    st.subheader("📝 Latest AI Interactions")
    
    example_prompts = [
        {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'pair': 'BTCUSDT',
            'prompt': """Analyze BTCUSDT for trading opportunities:

TECHNICAL INDICATORS:
- RSI (14): 65.3
- MACD: +120.5 (bullish crossover)
- Bollinger Bands: Price at upper band
- 24h Volume: $1,234,567,890 (+35%)
- Price Change 24h: +4.2%
- Support: $92,500
- Resistance: $95,000

QUESTION: Should we trade this pair? What direction? What confidence level?""",
            'response': """{
  "action": "BUY",
  "confidence": 82,
  "reasoning": "Strong bullish momentum confirmed by MACD crossover and exceptional volume increase (+35%). RSI at 65.3 shows strength without being overbought. Price testing upper Bollinger Band with strong support at $92,500 suggests continuation. The 4.2% gain with volume backing indicates institutional interest. Risk/reward is favorable for a long entry with tight stop below $92,500.",
  "take_profit": "$95,000 (resistance level, 1.5% gain)",
  "stop_loss": "$92,800 (below recent support, 0.5% risk)"
}""",
            'decision': 'TRADE OPENED'
        }
    ]
    
    for prompt_data in example_prompts:
        with st.expander(f"🕐 {prompt_data['timestamp']} - {prompt_data['pair']}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📤 Prompt Sent to DeepSeek:**")
                st.code(prompt_data['prompt'], language='text')
            
            with col2:
                st.markdown("**📥 AI Response:**")
                st.code(prompt_data['response'], language='json')
            
            st.markdown(f"**✅ Decision:** `{prompt_data['decision']}`")
            st.markdown("---")

# Page: Trade History
elif page == "📈 Trade History":
    st.header("📈 Complete Trade History")
    
    trades = load_trade_history()
    
    if trades:
        st.subheader(f"📊 {len(trades)} Trades Executed")
        
        df = pd.DataFrame(trades)
        
        # Graphique des P&L par trade
        fig = go.Figure()
        colors = ['green' if pnl > 0 else 'red' for pnl in df['pnl']]
        
        fig.add_trace(go.Bar(
            x=df.index,
            y=df['pnl'],
            marker_color=colors,
            name='P&L per Trade'
        ))
        
        fig.update_layout(
            title="P&L per Trade",
            xaxis_title="Trade #",
            yaxis_title="P&L (USDT)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau détaillé
        st.subheader("📋 Detailed Trade Log")
        st.dataframe(
            df[['timestamp', 'pair', 'side', 'entry_price', 'exit_price', 'pnl', 'pnl_percent']].style.applymap(
                lambda x: 'color: green' if isinstance(x, (int, float)) and x > 0 else 'color: red' if isinstance(x, (int, float)) and x < 0 else '',
                subset=['pnl', 'pnl_percent']
            ),
            use_container_width=True,
            height=400
        )
    else:
        st.info("No trades yet. Bot is scanning for opportunities...")

# Page: Settings
elif page == "⚙️ Settings":
    st.header("⚙️ Bot Configuration")
    
    st.subheader("📊 Trading Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Risk Management**")
        leverage = st.slider("Leverage", 1, 100, 20, disabled=True)
        trade_amount = st.slider("Trade Amount (%)", 5, 50, 20, disabled=True)
        stop_loss = st.slider("Stop Loss (%)", 0.1, 5.0, 0.5, 0.1, disabled=True)
        take_profit = st.slider("Take Profit (%)", 0.5, 10.0, 1.0, 0.1, disabled=True)
    
    with col2:
        st.markdown("**AI Settings**")
        min_confidence = st.slider("Min Confidence Score", 0, 100, 60, disabled=True)
        analysis_interval = st.slider("Analysis Interval (min)", 1, 10, 3, disabled=True)
        monitor_interval = st.slider("Position Monitor (sec)", 5, 120, 30, 5, disabled=True)
    
    st.info("⚠️ Settings are read-only in dashboard. Modify in `config.py` to change bot behavior.")
    
    st.markdown("---")
    st.subheader("🔑 API Configuration")
    st.text_input("AsterDEX API Key", type="password", disabled=True, value="***************")
    st.text_input("AsterDEX Secret Key", type="password", disabled=True, value="***************")
    
    st.markdown("---")
    st.subheader("🤖 DeepSeek Model")
    st.selectbox("Model", ["deepseek-v3.1:671b-cloud"], disabled=True)
    st.slider("Temperature", 0.0, 1.0, 0.7, 0.1, disabled=True)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**🏆 Aster Vibe Trading Arena**")
    st.markdown("Competition Entry")

with col2:
    st.markdown("**🤖 Powered by**")
    st.markdown("DeepSeek-v3.1 (671B)")

with col3:
    st.markdown("**📊 Exchange**")
    st.markdown("AsterDEX")

# Auto-refresh
if auto_refresh:
    import time
    time.sleep(refresh_interval)
    st.rerun()

