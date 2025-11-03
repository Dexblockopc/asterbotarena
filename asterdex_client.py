import requests
import hmac
import hashlib
import time
import json
from typing import Dict, List, Optional
from config import Config


class AsterDEXClient:
    """Client pour interagir avec l'API AsterDEX (compatible Binance Futures)"""
    
    def __init__(self, api_key: str, secret_key: str, api_url: str):
        self.api_key = api_key
        self.secret_key = secret_key
        self.api_url = api_url.rstrip('/')
        self.session = requests.Session()
        self.time_offset = 0  # Décalage entre horloge locale et serveur
        self._sync_time()  # Synchroniser avec le serveur au démarrage
    
    def _sync_time(self):
        """Synchroniser le temps avec le serveur"""
        try:
            # Récupérer le temps du serveur
            response = self.session.get(f"{self.api_url}/fapi/v1/time", timeout=5)
            if response.status_code == 200:
                server_time = response.json()['serverTime']
                local_time = int(time.time() * 1000)
                self.time_offset = server_time - local_time
                print(f"✅ Temps synchronisé (offset: {self.time_offset}ms)")
            else:
                print("⚠️  Impossible de synchroniser le temps, utilisation heure locale")
        except Exception as e:
            print(f"⚠️  Erreur de synchronisation temps: {e}, utilisation heure locale")
    
    def _get_timestamp(self) -> int:
        """Obtenir un timestamp synchronisé avec le serveur"""
        return int(time.time() * 1000) + self.time_offset
    
    def _generate_signature(self, query_string: str) -> str:
        """Génère la signature HMAC SHA256 (format Binance)"""
        return hmac.new(
            self.secret_key.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, signed: bool = True) -> Dict:
        """Effectue une requête à l'API (format Binance Futures)"""
        url = f"{self.api_url}{endpoint}"
        
        if params is None:
            params = {}
        
        headers = {
            'X-MBX-APIKEY': self.api_key
        }
        
        # Si la requête nécessite une signature
        if signed:
            params['timestamp'] = self._get_timestamp()  # Utiliser le timestamp synchronisé
            params['recvWindow'] = 60000
            
            # Créer query string (sans trier pour respecter l'ordre)
            query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
            signature = self._generate_signature(query_string)
            params['signature'] = signature
        
        try:
            # Timeout de 15 secondes pour toutes les requêtes
            timeout = 15
            
            if method == 'GET':
                response = self.session.get(url, params=params, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = self.session.post(url, params=params, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = self.session.delete(url, params=params, headers=headers, timeout=timeout)
            else:
                raise ValueError(f"Méthode HTTP non supportée: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            print(f"⏱️  Timeout API (15s) - L'API AsterDEX est trop lente")
            return {'error': 'API timeout - serveur trop lent'}
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la requête API: {e}")
            try:
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Détail: {e.response.text}")
            except:
                pass
            return {'error': str(e)}
    
    def set_leverage(self, symbol: str, leverage: int) -> Dict:
        """Configure l'effet de levier pour une paire (Futures)"""
        return self._request('POST', '/fapi/v1/leverage', {
            'symbol': symbol.replace('/', ''),
            'leverage': leverage
        })
    
    def get_leverage(self, symbol: str) -> Dict:
        """Récupère l'effet de levier actuel (Futures)"""
        return self._request('GET', '/fapi/v1/leverage', {
            'symbol': symbol.replace('/', '')
        })
    
    def get_balance(self) -> Dict:
        """Récupère le solde du compte (Futures)"""
        return self._request('GET', '/fapi/v2/balance')
    
    def get_position_info(self, symbol: str = None) -> Dict:
        """Récupère les informations de position (Futures v2)"""
        params = {}
        if symbol:
            params['symbol'] = symbol.replace('/', '')
        return self._request('GET', '/fapi/v2/positionRisk', params)
    
    def get_all_perpetual_pairs(self) -> List[str]:
        """Récupère la liste de toutes les paires perpetuelles USDT disponibles"""
        try:
            # Récupérer toutes les infos d'exchange
            response = self._request('GET', '/fapi/v1/exchangeInfo', {}, signed=False)
            
            if 'error' in response:
                print(f"⚠️  Impossible de récupérer les paires: {response['error']}")
                return ['ASTERUSDT', 'BTCUSDT', 'ETHUSDT', 'SOLUSDT']  # Fallback
            
            # Extraire les paires USDT en perpetual
            pairs = []
            if 'symbols' in response:
                for symbol_info in response['symbols']:
                    symbol = symbol_info.get('symbol', '')
                    # Filtrer: USDT perpetual seulement
                    if (symbol.endswith('USDT') and 
                        symbol_info.get('status') == 'TRADING' and
                        symbol_info.get('contractType') == 'PERPETUAL'):
                        pairs.append(symbol)
            
            print(f"✅ {len(pairs)} paires perpetuelles USDT détectées")
            return pairs if pairs else ['ASTERUSDT', 'BTCUSDT', 'ETHUSDT', 'SOLUSDT']
            
        except Exception as e:
            print(f"⚠️  Erreur lors de la récupération des paires: {e}")
            return ['ASTERUSDT', 'BTCUSDT', 'ETHUSDT', 'SOLUSDT']  # Fallback
    
    def get_ticker(self, symbol: str) -> Dict:
        """Récupère les informations de ticker pour une paire (Futures)"""
        return self._request('GET', '/fapi/v1/ticker/24hr', {'symbol': symbol.replace('/', '')}, signed=False)
    
    def get_all_tickers(self) -> List[Dict]:
        """Récupère les informations de ticker pour TOUTES les paires (Futures)"""
        return self._request('GET', '/fapi/v1/ticker/24hr', {}, signed=False)
    
    def get_order_book(self, symbol: str, depth: int = 20) -> Dict:
        """Récupère le carnet d'ordres"""
        return self._request('GET', f'/api/v1/market/orderbook', {
            'symbol': symbol,
            'depth': depth
        })
    
    def get_klines(self, symbol: str, interval: str = '1h', limit: int = 100) -> List[Dict]:
        """Récupère les données de chandeliers (klines) (Futures)"""
        return self._request('GET', '/fapi/v1/klines', {
            'symbol': symbol.replace('/', ''),  # BTCUSDT au lieu de BTC/USDT
            'interval': interval,
            'limit': limit
        }, signed=False)
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float, price: Optional[float] = None, 
                   stop_price: Optional[float] = None) -> Dict:
        """Place un ordre sur le marché
        
        Args:
            symbol: Paire de trading (ex: BTC/USDT)
            side: 'buy' ou 'sell'
            order_type: 'market', 'limit', 'stop_market', 'take_profit_market'
            quantity: Quantité à trader
            price: Prix (requis pour les ordres limit)
            stop_price: Prix de déclenchement (pour stop_market et take_profit_market)
        """
        # Adapter la précision selon la paire
        if 'ASTER' in symbol:
            quantity = int(quantity)  # ASTER: nombres entiers uniquement
        else:
            quantity = round(quantity, 3)  # BTC et autres: 3 décimales
        
        data = {
            'symbol': symbol.replace('/', ''),  # BTCUSDT au lieu de BTC/USDT
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': quantity,
            'timestamp': int(time.time() * 1000)
        }
        
        if order_type.lower() == 'limit' and price:
            data['price'] = price
            data['timeInForce'] = 'GTC'
        
        # Pour les ordres conditionnels (STOP_MARKET, TAKE_PROFIT_MARKET)
        if order_type.lower() in ['stop_market', 'take_profit_market'] and stop_price:
            data['stopPrice'] = stop_price
            data['timeInForce'] = 'GTC'
        
        return self._request('POST', '/fapi/v1/order', data)
    
    def cancel_order(self, order_id: str, symbol: str = 'BTCUSDT') -> Dict:
        """Annule un ordre (Futures)"""
        return self._request('DELETE', '/fapi/v1/order', {'symbol': symbol, 'orderId': order_id})
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Récupère les ordres ouverts"""
        params = {'symbol': symbol} if symbol else {}
        return self._request('GET', '/api/v1/orders/open', params)
    
    def get_order_history(self, symbol: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Récupère l'historique des ordres"""
        params = {'limit': limit}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/api/v1/orders/history', params)
    
    def get_account_info(self) -> Dict:
        """Récupère les informations du compte"""
        return self._request('GET', '/api/v1/account/info')
    
    def get_trade_history(self, symbol: str, limit: int = 100) -> List[Dict]:
        """Récupère l'historique des trades"""
        return self._request('GET', f'/api/v1/market/trades', {
            'symbol': symbol,
            'limit': limit
        })


class MockAsterDEXClient:
    """Client simulé pour les tests en mode DRY_RUN - N'hérite PAS de AsterDEXClient"""
    
    def __init__(self, api_key: str, secret_key: str, api_url: str):
        self.api_key = api_key
        self.secret_key = secret_key
        self.api_url = api_url
        self.mock_balance = {'USDT': 10000, 'BTC': 0}
        self.mock_orders = []
        self.order_counter = 0
    
    def get_balance(self) -> Dict:
        """Retourne le solde simulé (format Binance Futures)"""
        return [
            {
                'asset': 'USDT',
                'balance': str(self.mock_balance['USDT']),
                'availableBalance': str(self.mock_balance['USDT'])
            },
            {
                'asset': 'BTC',
                'balance': str(self.mock_balance.get('BTC', 0)),
                'availableBalance': str(self.mock_balance.get('BTC', 0))
            }
        ]
    
    def get_ticker(self, symbol: str) -> Dict:
        """Retourne un ticker simulé (format Binance Futures)"""
        # Prix simulés pour démo
        prices = {
            'BTCUSDT': 45000.00,
            'BTC/USDT': 45000.00,
            'ETHUSDT': 2500.00,
            'ETH/USDT': 2500.00
        }
        price = prices.get(symbol, 1000.00)
        return {
            'symbol': symbol.replace('/', ''),
            'lastPrice': str(price),
            'bidPrice': str(price * 0.999),
            'askPrice': str(price * 1.001),
            'volume': '1000000'
        }
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float, price: Optional[float] = None) -> Dict:
        """Simule le placement d'un ordre"""
        self.order_counter += 1
        order = {
            'orderId': f"MOCK_{self.order_counter}",
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity,
            'price': price,
            'status': 'filled',
            'timestamp': int(time.time() * 1000)
        }
        self.mock_orders.append(order)
        print(f"[MOCK] Ordre placé: {side} {quantity} {symbol} @ {price}")
        return {'success': True, 'data': order}
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Retourne les ordres ouverts simulés"""
        orders = [o for o in self.mock_orders if o['status'] == 'open']
        if symbol:
            orders = [o for o in orders if o['symbol'] == symbol]
        return {'success': True, 'data': orders}
    
    def cancel_order(self, order_id: str) -> Dict:
        """Simule l'annulation d'un ordre"""
        return {'success': True, 'data': {'orderId': order_id, 'status': 'cancelled'}}
    
    def get_order_history(self, symbol: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Retourne l'historique des ordres simulés"""
        orders = self.mock_orders[-limit:]
        if symbol:
            orders = [o for o in orders if o['symbol'] == symbol]
        return {'success': True, 'data': orders}
    
    def get_account_info(self) -> Dict:
        """Retourne les informations du compte simulé"""
        return {
            'success': True,
            'data': {
                'balances': self.mock_balance,
                'makerCommission': 0.1,
                'takerCommission': 0.1
            }
        }
    
    def get_trade_history(self, symbol: str, limit: int = 100) -> List[Dict]:
        """Retourne l'historique des trades simulés"""
        return {'success': True, 'data': []}
    
    def get_klines(self, symbol: str, interval: str = '1h', limit: int = 100) -> List[Dict]:
        """Retourne des données de chandeliers simulées"""
        import random
        
        # Prix de base selon le symbole
        base_prices = {
            'BTC/USDT': 45000.00,
            'ETH/USDT': 2500.00
        }
        base_price = base_prices.get(symbol, 1000.00)
        
        # Générer des klines simulées
        klines = []
        current_time = int(time.time() * 1000)
        
        for i in range(limit):
            # Variation aléatoire de prix
            variation = random.uniform(-0.02, 0.02)  # +/- 2%
            open_price = base_price * (1 + variation)
            close_price = open_price * (1 + random.uniform(-0.01, 0.01))
            high_price = max(open_price, close_price) * (1 + random.uniform(0, 0.01))
            low_price = min(open_price, close_price) * (1 - random.uniform(0, 0.01))
            volume = random.uniform(10, 100)
            
            kline = {
                'openTime': current_time - (limit - i) * 3600000,  # 1h intervals
                'open': open_price,
                'high': high_price,
                'low': low_price,
                'close': close_price,
                'volume': volume,
                'closeTime': current_time - (limit - i - 1) * 3600000,
                'trades': random.randint(50, 200)
            }
            klines.append(kline)
        
        return {'success': True, 'data': klines}


