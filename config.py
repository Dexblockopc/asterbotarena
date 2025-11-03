import os
import yaml

# Import optionnel de dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Charger la configuration depuis config.yaml
def _load_yaml_config():
    """Charge la configuration depuis config.yaml"""
    try:
        with open('config.yaml', 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except:
        return {}

_yaml_config = _load_yaml_config()

class Config:
    """Configuration du bot de trading"""
    
    # AsterDEX Configuration
    ASTERDEX_API_KEY = os.getenv('ASTERDEX_API_KEY') or _yaml_config.get('asterdex', {}).get('api_key', '')
    ASTERDEX_SECRET_KEY = os.getenv('ASTERDEX_SECRET_KEY') or _yaml_config.get('asterdex', {}).get('secret_key', '')
    ASTERDEX_API_URL = os.getenv('ASTERDEX_API_URL') or _yaml_config.get('asterdex', {}).get('api_url', 'https://api.asterdex.com')
    
    # Grok Configuration
    GROK_API_KEY = os.getenv('GROK_API_KEY') or _yaml_config.get('grok', {}).get('api_key', '')
    GROK_MODEL = os.getenv('GROK_MODEL') or _yaml_config.get('grok', {}).get('model', 'grok-3')
    
    # Trading Configuration
    TRADING_PAIR = os.getenv('TRADING_PAIR') or _yaml_config.get('asterdex', {}).get('trading_pair', 'ASTER/USDT')
    TRADE_AMOUNT = float(os.getenv('TRADE_AMOUNT', '100'))
    LEVERAGE = int(os.getenv('LEVERAGE', '50'))  # Levier par défaut x50
    MAX_RISK_PER_TRADE = float(os.getenv('MAX_RISK_PER_TRADE', '0.02'))
    STOP_LOSS_PERCENT = float(os.getenv('STOP_LOSS_PERCENT', '0.02'))
    TAKE_PROFIT_PERCENT = float(os.getenv('TAKE_PROFIT_PERCENT', '0.05'))
    CHECK_INTERVAL = int(os.getenv('CHECK_INTERVAL') or _yaml_config.get('bot_settings', {}).get('check_interval', 60))
    
    # Bot Configuration
    DRY_RUN = os.getenv('DRY_RUN', 'true').lower() == 'true'
    
    # X.com Sentiment Analysis
    USE_X_SENTIMENT = (os.getenv('USE_X_SENTIMENT') or str(_yaml_config.get('x_sentiment', {}).get('enabled', True))).lower() == 'true'
    X_SENTIMENT_WEIGHT = float(os.getenv('X_SENTIMENT_WEIGHT') or _yaml_config.get('x_sentiment', {}).get('weight', 0.3))
    
    @classmethod
    def validate(cls):
        """Valide la configuration"""
        if not cls.ASTERDEX_API_KEY:
            raise ValueError("ASTERDEX_API_KEY manquant")
        if not cls.ASTERDEX_SECRET_KEY:
            raise ValueError("ASTERDEX_SECRET_KEY manquant")
        if not cls.GROK_API_KEY:
            raise ValueError("GROK_API_KEY manquant")
        return True

