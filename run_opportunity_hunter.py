"""
🎯 CHASSEUR D'OPPORTUNITÉS MULTI-PAIRES
=======================================

Ce bot scanne TOUTES les paires perpetuelles USDT sur AsterDEX
et sélectionne automatiquement la MEILLEURE opportunité à trader.

DeepSeek-v3.1 analyse chaque paire et donne un score d'opportunité.
Le bot trade la paire avec le score le plus élevé.

Caractéristiques:
- Scan automatique de toutes les paires perpetuelles
- Analyse DeepSeek-v3.1 pour chaque paire
- Sélection de la meilleure opportunité
- Protection du capital (20% max par trade)
- 1 seul trade actif à la fois
- SL/TP automatiques
"""

import sys
import codecs
import os
import time
import threading
from datetime import datetime
from typing import Dict, List, Tuple, Optional

# Fix UTF-8 encoding sur Windows
if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from asterdex_client import AsterDEXClient
from ollama_analyzer import OllamaAnalyzer
from technical_analysis import TechnicalAnalyzer
from config import Config


class OpportunityHunter:
    """Chasseur d'opportunités multi-paires avec DeepSeek-v3.1"""
    
    def __init__(self):
        """Initialise le chasseur d'opportunités"""
        print("=" * 100)
        print("🎯 CHASSEUR D'OPPORTUNITÉS - MULTI-PAIRES ASTERDEX")
        print("=" * 100)
        print("📊 STRATÉGIE:")
        print("  1. Scanner TOUTES les paires perpetuelles USDT")
        print("  2. Analyser chaque paire avec DeepSeek-v3.1")
        print("  3. Sélectionner la MEILLEURE opportunité")
        print("  4. Trader cette opportunité avec x20")
        print("=" * 100)
        print()
        
        # Initialiser les clients
        self.exchange = AsterDEXClient(
            Config.ASTERDEX_API_KEY,
            Config.ASTERDEX_SECRET_KEY,
            Config.ASTERDEX_API_URL
        )
        
        self.ollama = OllamaAnalyzer()
        self.tech_analyzer = TechnicalAnalyzer()
        
        # État du bot
        self.current_position = None
        self.current_pair = None
        self.cycle_count = 0
        
        # Thread de surveillance SL/TP en temps réel
        self.monitoring_thread = None
        self.stop_monitoring = False
        self.monitor_interval = 30  # ✅ Vérifier toutes les 30 secondes
        
        # Configuration
        self.leverage = 20  # ✅ x20 au lieu de x50
        self.stop_loss_percent = 0.005  # 0.5%
        self.take_profit_percent = 0.01  # 1%
        self.check_interval = 180  # 3 minutes
        self.trade_amount_percent = 0.20  # 20% du capital
        self.min_trade_margin = 6.0  # ✅ Mise minimale 6 USDT
        
        # ✅ Protection du compte : fermeture automatique si perte > seuil
        self.max_loss_percent = 0.10  # 10% de perte max par position (avec levier x20)
        
        # Filtres
        self.min_volume_24h = 10000  # Minimum 10k USDT de volume 24h
        self.min_price_change = 0.01  # Minimum 1% de volatilité 24h
        
        # ✅ Paires avec levier x20 disponible sur AsterDEX
        self.pairs_with_x20 = [
            'ASTERUSDT', 'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT', 'DOGEUSDT',
            'HYPEUSDT', 'ADAUSDT', 'DOTUSDT', '1000SHIBUSDT', 'AVAXUSDT', 'LTCUSDT', 'NEARUSDT',
            'TRXUSDT', 'ATOMUSDT', 'CAKEUSDT', 'AAVEUSDT', 'CRVUSDT', 'LINKUSDT', 'BCHUSDT',
            'UNIUSDT', 'OPUSDT', 'APTUSDT', 'ARBUSDT', 'INJUSDT', 'SUIUSDT', '1000PEPEUSDT',
            'WLDUSDT', 'XLMUSDT', 'SEIUSDT', '1000FLOKIUSDT', 'ONDOUSDT', 'TONUSDT', '1000BONKUSDT',
            'LISTAUSDT', 'TRUMPUSDT', 'FARTCOINUSDT', 'ENAUSDT', 'USD1USDT', 'PUMPUSDT',
            'AAPLUSDT', 'TSLAUSDT', 'NVDAUSDT', 'AMZNUSDT', 'METAUSDT', 'GOOGUSDT', 'MSFTUSDT'
        ]
        
        print("✅ Chasseur d'opportunités initialisé!")
        print()
    
    def get_tradeable_pairs(self) -> List[str]:
        """Récupère et filtre les paires tradeables"""
        print("🔍 Récupération des paires perpetuelles...")
        
        # Récupérer toutes les paires
        all_pairs = self.exchange.get_all_perpetual_pairs()
        print(f"📊 {len(all_pairs)} paires trouvées")
        
        # Récupérer les tickers pour filtrer
        all_tickers = self.exchange.get_all_tickers()
        
        if isinstance(all_tickers, dict) and 'error' in all_tickers:
            print(f"⚠️  Impossible de récupérer les tickers, utilisation de toutes les paires")
            return all_pairs
        
        # Filtrer par volume et volatilité
        tradeable_pairs = []
        ticker_map = {}
        
        if isinstance(all_tickers, list):
            for ticker in all_tickers:
                symbol = ticker.get('symbol', '')
                if symbol:
                    ticker_map[symbol] = ticker
        
        for pair in all_pairs:
            # ✅ Filtrer uniquement les paires avec levier x20
            if pair not in self.pairs_with_x20:
                continue
            
            ticker = ticker_map.get(pair)
            
            if ticker:
                volume = float(ticker.get('quoteVolume', 0))
                price_change = abs(float(ticker.get('priceChangePercent', 0)))
                
                # Filtrer par volume et volatilité
                if volume >= self.min_volume_24h and price_change >= self.min_price_change:
                    tradeable_pairs.append(pair)
        
        print(f"✅ {len(tradeable_pairs)} paires tradeables avec x20 (volume > {self.min_volume_24h} USDT, volatilité > {self.min_price_change}%)")
        return tradeable_pairs if tradeable_pairs else [p for p in all_pairs if p in self.pairs_with_x20][:10]  # Top 10 x20 si le filtre échoue
    
    def analyze_pair(self, pair: str) -> Optional[Dict]:
        """Analyse une paire et retourne le score d'opportunité"""
        try:
            # Récupérer les données de marché
            ticker = self.exchange.get_ticker(pair)
            
            if 'error' in ticker or not ticker:
                return None
            
            klines = self.exchange.get_klines(pair, interval='3m', limit=100)
            
            if 'error' in klines or not klines:
                return None
            
            # Analyse technique
            indicators = self.tech_analyzer.calculate_indicators(klines)
            tech_signal = self.tech_analyzer.get_trading_signals()
            
            # Préparer les données pour DeepSeek
            current_price = float(ticker.get('lastPrice', 0))
            price_change_24h = float(ticker.get('priceChangePercent', 0))
            volume_24h = float(ticker.get('quoteVolume', 0))
            
            market_data = {
                'symbol': pair,
                'current_price': current_price,
                'price_change_24h': price_change_24h,
                'volume_24h': volume_24h,
                'high_24h': float(ticker.get('highPrice', 0)),
                'low_24h': float(ticker.get('lowPrice', 0))
            }
            
            # Analyse DeepSeek-v3.1
            deepseek_analysis = self.ollama.analyze_opportunity(
                pair=pair,
                market_data=market_data,
                indicators=indicators,
                tech_signal=tech_signal
            )
            
            # 🔍 DEBUG : Afficher la réponse DeepSeek
            action = deepseek_analysis.get('action', 'HOLD')
            score = deepseek_analysis.get('opportunity_score', 0)
            confidence = deepseek_analysis.get('confidence', 0)
            print(f" [{action}] Score:{score}% Conf:{confidence}%", end="")
            
            # Filtrage TRÈS permissif : accepter score > 15 OU action BUY/SELL avec confiance > 50
            if not deepseek_analysis:
                return None
            
            if action == 'HOLD' and score < 15:
                return None
            
            if action in ['BUY', 'SELL'] and confidence < 50:
                return None
            
            # Retourner l'analyse complète
            return {
                'pair': pair,
                'action': deepseek_analysis.get('action'),
                'confidence': deepseek_analysis.get('confidence', 0),
                'opportunity_score': deepseek_analysis.get('opportunity_score', 0),
                'reason': deepseek_analysis.get('reason', ''),
                'risk': deepseek_analysis.get('risk', 'MEDIUM'),
                'current_price': current_price,
                'indicators': indicators,
                'tech_signal': tech_signal
            }
            
        except Exception as e:
            print(f"  ⚠️  Erreur analyse {pair}: {e}")
            return None
    
    def scan_all_opportunities(self) -> List[Dict]:
        """Scanne toutes les paires et retourne les opportunités triées"""
        print(f"\n{'=' * 100}")
        print(f"🔍 SCAN DES OPPORTUNITÉS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'=' * 100}")
        
        # Récupérer les paires tradeables
        pairs = self.get_tradeable_pairs()
        
        print(f"\n📊 Analyse de {len(pairs)} paires avec DeepSeek-v3.1...")
        print(f"⏱️  Temps estimé: ~{len(pairs) * 3}s (3s par paire)")
        print()
        
        opportunities = []
        
        for i, pair in enumerate(pairs, 1):
            print(f"  [{i}/{len(pairs)}] Analyse {pair}...", end=' ')
            
            analysis = self.analyze_pair(pair)
            
            if analysis and analysis['opportunity_score'] > 0:
                opportunities.append(analysis)
                print(f"✅ Score: {analysis['opportunity_score']}% | {analysis['action']} | Confiance: {analysis['confidence']}%")
            else:
                print("⏭️  Aucune opportunité")
        
        # Trier par score d'opportunité décroissant
        opportunities.sort(key=lambda x: x['opportunity_score'], reverse=True)
        
        print(f"\n✅ Scan terminé: {len(opportunities)} opportunités détectées")
        return opportunities
    
    def open_position(self, opportunity: Dict) -> bool:
        """Ouvre une position sur l'opportunité sélectionnée"""
        pair = opportunity['pair']
        action = opportunity['action']
        current_price = opportunity['current_price']
        
        print(f"\n{'=' * 100}")
        print(f"🔥 OUVERTURE POSITION : {pair}")
        print(f"{'=' * 100}")
        
        # Récupérer le solde USDT disponible
        balance_response = self.exchange.get_balance()
        
        if 'error' in balance_response:
            print(f"❌ Impossible de récupérer le solde: {balance_response['error']}")
            return False
        
        usdt_available = 0
        for asset in balance_response:
            if asset.get('asset') == 'USDT':
                usdt_available = float(asset.get('availableBalance', 0))
                break
        
        if usdt_available < 10:
            print(f"⛔ Capital insuffisant: {usdt_available:.2f} USDT (minimum: 10 USDT)")
            return False
        
        # Calculer la marge (mode petit capital si nécessaire)
        trade_margin = usdt_available * self.trade_amount_percent
        
        # ✅ Garantir un minimum de 6 USDT par trade
        if trade_margin < self.min_trade_margin:
            if usdt_available < self.min_trade_margin:
                print(f"❌ Capital insuffisant ({usdt_available:.2f} USDT < {self.min_trade_margin} USDT minimum)")
                return False
            trade_margin = self.min_trade_margin
            print(f"⚙️  MISE MINIMALE ACTIVÉE: {self.min_trade_margin} USDT")
            print(f"   Capital total: {usdt_available:.2f} USDT")
            print(f"   Marge ajustée: {trade_margin:.2f} USDT ({trade_margin/usdt_available*100:.0f}% du capital)")
        elif usdt_available < 30 and trade_margin < 6.5:
            # Mode petit capital activé
            trade_margin = min(6.5, usdt_available * 0.60)
            print(f"⚙️  MODE PETIT CAPITAL ACTIVÉ")
            print(f"   Capital total: {usdt_available:.2f} USDT")
            print(f"   Ajusté à: {trade_margin:.2f} USDT ({trade_margin/usdt_available*100:.0f}% du capital)")
        
        print(f"💰 Capital disponible: {usdt_available:.2f} USDT")
        print(f"📊 Marge utilisée: {trade_margin:.2f} USDT ({trade_margin/usdt_available*100:.0f}%)")
        print(f"⚡ Avec levier x{self.leverage}: Position de {trade_margin * self.leverage:.2f} USDT")
        
        # Calculer la quantité
        position_size = trade_margin * self.leverage
        quantity_raw = position_size / current_price
        
        # ✅ Adapter la précision selon la paire de manière intelligente
        if 'ASTER' in pair or '1000' in pair:
            # ASTER et tokens "1000X" : entiers uniquement
            quantity = int(quantity_raw) if quantity_raw >= 1 else 1
        elif pair in ['XRPUSDT', 'DOGEUSDT', 'ADAUSDT', 'TRXUSDT', 'XLMUSDT', 'SEIUSDT', 'ONDOUSDT']:
            # Cryptos de faible valeur (< $1) : entiers uniquement
            quantity = int(quantity_raw) if quantity_raw >= 1 else 1
        elif pair in ['BTCUSDT', 'ETHUSDT']:
            # BTC et ETH : 3 décimales
            quantity = round(quantity_raw, 3)
        elif pair in ['BNBUSDT', 'AVAXUSDT', 'LTCUSDT', 'BCHUSDT', 'ATOMUSDT', 'NEARUSDT', 'DOTUSDT', 'LINKUSDT', 'UNIUSDT', 'AAVEUSDT']:
            # Cryptos de valeur moyenne/élevée : 2 décimales
            quantity = round(quantity_raw, 2)
        elif pair in ['SOLUSDT']:
            # SOL : 1 décimale uniquement
            quantity = round(quantity_raw, 1)
        else:
            # Par défaut (altcoins moyens) : 1 décimale
            quantity = round(quantity_raw, 1)
        
        # Calculer SL/TP
        if action == 'BUY':
            stop_loss = round(current_price * (1 - self.stop_loss_percent), 2)
            take_profit = round(current_price * (1 + self.take_profit_percent), 2)
            side = 'BUY'
            sl_side = 'SELL'
            print(f"📈 Ouverture position LONG (ACHAT)")
        else:
            stop_loss = round(current_price * (1 + self.stop_loss_percent), 2)
            take_profit = round(current_price * (1 - self.take_profit_percent), 2)
            side = 'SELL'
            sl_side = 'BUY'
            print(f"📉 Ouverture position SHORT (VENTE À DÉCOUVERT)")
        
        print(f"  Prix d'entrée: ${current_price:.2f}")
        print(f"  Quantité: {quantity}")
        print(f"  Stop Loss: ${stop_loss:.2f}")
        print(f"  Take Profit: ${take_profit:.2f}")
        
        # Placer l'ordre de marché
        order_response = self.exchange.place_order(
            symbol=pair,
            side=side,
            order_type='MARKET',
            quantity=quantity
        )
        
        if 'error' in order_response:
            print(f"❌ Erreur lors de l'ouverture de position: {order_response['error']}")
            return False
        
        order_id = order_response.get('orderId')
        print(f"✅ Position {side} ouverte avec succès!")
        print(f"   Ordre ID: {order_id}")
        
        # ✅ Les SL/TP sont gérés automatiquement par le thread de surveillance
        # ❌ AsterDEX ne supporte pas correctement les ordres STOP_MARKET / TAKE_PROFIT_MARKET
        print(f"\n🔍 SL/TP gérés par surveillance automatique (toutes les 5s)")
        print(f"  📉 Stop Loss: ${stop_loss:.2f} (-{self.stop_loss_percent*100}%)")
        print(f"  📈 Take Profit: ${take_profit:.2f} (+{self.take_profit_percent*100}%)")
        
        # Sauvegarder l'état de la position
        self.current_position = {
            'pair': pair,
            'side': side,
            'entry_price': current_price,
            'quantity': quantity,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'order_id': order_id,
            'open_time': datetime.now()
        }
        self.current_pair = pair
        
        print(f"\n✅ Position enregistrée")
        
        # ✅ Démarrer la surveillance automatique en temps réel
        print(f"🚀 Démarrage de la surveillance automatique SL/TP...")
        self._start_monitoring()
        
        return True
    
    def check_position_status(self) -> bool:
        """Vérifie si la position est toujours ouverte"""
        if not self.current_position:
            return False
        
        pair = self.current_position['pair']
        
        # Vérifier sur l'exchange
        position_info = self.exchange.get_position_info(pair)
        
        if 'error' in position_info or not position_info:
            return True  # Assumer que la position est toujours là si erreur API
        
        # Chercher la position pour cette paire
        if isinstance(position_info, list):
            for pos in position_info:
                if pos.get('symbol') == pair.replace('/', ''):
                    position_amt = float(pos.get('positionAmt', 0))
                    if position_amt != 0:
                        return True  # Position toujours ouverte
        
        # Position fermée
        print(f"\n✅ Position sur {pair} fermée (SL/TP déclenché)")
        self.current_position = None
        self.current_pair = None
        return False
    
    def _check_all_account_positions(self):
        """Vérifie TOUTES les positions du compte et ferme celles en perte importante"""
        try:
            # Récupérer toutes les positions du compte
            positions_data = self.exchange.get_position_info()
            
            # ✅ Gérer les différents formats de réponse de l'API
            if isinstance(positions_data, list):
                # API retourne directement une liste de positions
                positions = positions_data
            elif isinstance(positions_data, dict):
                # API retourne un dictionnaire avec une clé 'positions'
                if 'error' in positions_data:
                    return
                positions = positions_data.get('positions', [])
            else:
                return
            
            if not positions:
                return
            
            for pos in positions:
                position_amt = float(pos.get('positionAmt', 0))
                
                # Ignorer les positions fermées
                if position_amt == 0:
                    continue
                
                symbol = pos.get('symbol')
                entry_price = float(pos.get('entryPrice', 0))
                unrealized_pnl = float(pos.get('unrealizedProfit', 0))
                
                if entry_price == 0:
                    continue
                
                # Récupérer le prix actuel
                ticker = self.exchange.get_ticker(symbol)
                
                if 'error' in ticker or not ticker:
                    continue
                
                current_price = float(ticker.get('lastPrice', 0))
                
                if current_price == 0:
                    continue
                
                # Calculer le P&L en %
                side = 'BUY' if position_amt > 0 else 'SELL'
                
                if side == 'BUY':
                    pnl_percent = ((current_price - entry_price) / entry_price) * 100 * self.leverage
                else:
                    pnl_percent = ((entry_price - current_price) / entry_price) * 100 * self.leverage
                
                # ✅ Fermer si perte > 10% (avec levier x20, c'est une grosse perte)
                if pnl_percent < -(self.max_loss_percent * 100):
                    close_side = 'SELL' if side == 'BUY' else 'BUY'
                    quantity = abs(position_amt)
                    
                    print(f"\n{'='*100}")
                    print(f"⚠️  PROTECTION COMPTE : PERTE EXCESSIVE DÉTECTÉE !")
                    print(f"{'='*100}")
                    print(f"  Paire: {symbol}")
                    print(f"  Position: {side}")
                    print(f"  Prix d'entrée: ${entry_price:.4f}")
                    print(f"  Prix actuel: ${current_price:.4f}")
                    print(f"  P&L: {pnl_percent:+.2f}% (Seuil: -{self.max_loss_percent * 100}%)")
                    print(f"  PnL non réalisé: {unrealized_pnl:+.2f} USDT")
                    print(f"🔄 Fermeture automatique pour limiter les dégâts...")
                    
                    # Adapter la précision de la quantité
                    if 'ASTER' in symbol or '1000' in symbol:
                        quantity = int(quantity)
                    elif symbol in ['XRPUSDT', 'DOGEUSDT', 'ADAUSDT', 'TRXUSDT', 'XLMUSDT', 'SEIUSDT', 'ONDOUSDT']:
                        quantity = int(quantity)
                    elif symbol in ['BTCUSDT', 'ETHUSDT']:
                        quantity = round(quantity, 3)
                    elif symbol in ['BNBUSDT', 'AVAXUSDT', 'LTCUSDT', 'BCHUSDT', 'ATOMUSDT', 'NEARUSDT', 'DOTUSDT', 'LINKUSDT', 'UNIUSDT', 'AAVEUSDT']:
                        quantity = round(quantity, 2)
                    elif symbol in ['SOLUSDT']:
                        quantity = round(quantity, 1)
                    else:
                        quantity = round(quantity, 1)
                    
                    # Fermer la position
                    close_response = self.exchange.place_order(
                        symbol=symbol,
                        side=close_side,
                        order_type='MARKET',
                        quantity=quantity
                    )
                    
                    if 'error' not in close_response:
                        print(f"✅ Position fermée avec succès!")
                        print(f"   Perte limitée à: {pnl_percent:+.2f}%")
                        
                        # Si c'était la position du bot, la nettoyer
                        if self.current_position and self.current_position.get('pair') == symbol:
                            self.current_position = None
                            self.current_pair = None
                    else:
                        print(f"❌ Erreur fermeture: {close_response['error']}")
        
        except Exception as e:
            print(f"⚠️  Erreur vérification positions du compte: {e}")
    
    def _continuous_monitor(self):
        """Surveillance en temps réel des SL/TP (tourne dans un thread séparé)"""
        print("🔍 Thread de surveillance SL/TP démarré (vérification toutes les 30s)")
        print("🛡️  Protection du compte activée (fermeture auto si perte > 10%)")
        
        while not self.stop_monitoring:
            try:
                # ✅ Vérifier TOUTES les positions du compte
                self._check_all_account_positions()
                
                if not self.current_position:
                    time.sleep(self.monitor_interval)
                    continue
                
                pair = self.current_position['pair']
                stop_loss = self.current_position['stop_loss']
                take_profit = self.current_position['take_profit']
                side = self.current_position['side']
                quantity = self.current_position['quantity']
                entry_price = self.current_position['entry_price']
                
                # Récupérer le prix actuel
                ticker = self.exchange.get_ticker(pair)
                
                if 'error' in ticker or not ticker:
                    time.sleep(self.monitor_interval)
                    continue
                
                current_price = float(ticker.get('lastPrice', 0))
                
                if current_price == 0:
                    time.sleep(self.monitor_interval)
                    continue
                
                # Vérifier si SL ou TP est atteint
                sl_triggered = False
                tp_triggered = False
                
                if side == 'BUY':
                    sl_triggered = current_price <= stop_loss
                    tp_triggered = current_price >= take_profit
                else:  # SELL
                    sl_triggered = current_price >= stop_loss
                    tp_triggered = current_price <= take_profit
                
                # Fermer automatiquement si SL ou TP atteint
                if sl_triggered or tp_triggered:
                    close_side = 'SELL' if side == 'BUY' else 'BUY'
                    reason = "🛑 STOP LOSS" if sl_triggered else "🎯 TAKE PROFIT"
                    
                    # Calculer le P&L
                    if side == 'BUY':
                        pnl_percent = ((current_price - entry_price) / entry_price) * 100 * self.leverage
                    else:
                        pnl_percent = ((entry_price - current_price) / entry_price) * 100 * self.leverage
                    
                    print(f"\n{'='*100}")
                    print(f"{reason} ATTEINT ! (Détection automatique)")
                    print(f"{'='*100}")
                    print(f"  Paire: {pair}")
                    print(f"  Prix d'entrée: ${entry_price:.2f}")
                    print(f"  Prix actuel: ${current_price:.2f}")
                    print(f"  P&L: {pnl_percent:+.2f}%")
                    print(f"🔄 Fermeture automatique de la position...")
                    
                    # Fermer la position
                    close_response = self.exchange.place_order(
                        symbol=pair,
                        side=close_side,
                        order_type='MARKET',
                        quantity=quantity
                    )
                    
                    if 'error' not in close_response:
                        print(f"✅ Position fermée avec succès!")
                        print(f"   P&L réalisé: {pnl_percent:+.2f}%")
                        self.current_position = None
                        self.current_pair = None
                    else:
                        print(f"❌ Erreur fermeture: {close_response['error']}")
                
                time.sleep(self.monitor_interval)
                
            except Exception as e:
                print(f"⚠️  Erreur surveillance: {e}")
                time.sleep(self.monitor_interval)
        
        print("🔍 Thread de surveillance SL/TP arrêté")
    
    def _start_monitoring(self):
        """Démarre le thread de surveillance en temps réel"""
        if self.monitoring_thread is None or not self.monitoring_thread.is_alive():
            self.stop_monitoring = False
            self.monitoring_thread = threading.Thread(target=self._continuous_monitor, daemon=True)
            self.monitoring_thread.start()
    
    def _stop_monitoring(self):
        """Arrête le thread de surveillance"""
        self.stop_monitoring = True
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=10)
    
    def monitor_position(self) -> bool:
        """Affiche l'état de la position (la fermeture automatique est gérée par le thread)"""
        if not self.current_position:
            return False
        
        pair = self.current_position['pair']
        stop_loss = self.current_position['stop_loss']
        take_profit = self.current_position['take_profit']
        side = self.current_position['side']
        entry_price = self.current_position['entry_price']
        
        # Récupérer le prix actuel
        ticker = self.exchange.get_ticker(pair)
        
        if 'error' in ticker or not ticker:
            return True  # Position toujours ouverte (erreur API)
        
        current_price = float(ticker.get('lastPrice', 0))
        
        if current_price == 0:
            return True
        
        # Calculer le P&L actuel
        if side == 'BUY':
            pnl_percent = ((current_price - entry_price) / entry_price) * 100 * self.leverage
        else:  # SELL
            pnl_percent = ((entry_price - current_price) / entry_price) * 100 * self.leverage
        
        # Afficher l'état de la position (la fermeture est automatique via le thread)
        print(f"\n💼 Position {side} sur {pair} (Surveillance automatique active)")
        print(f"  Prix d'entrée: ${entry_price:.2f}")
        print(f"  Prix actuel: ${current_price:.2f}")
        print(f"  Stop Loss: ${stop_loss:.2f}")
        print(f"  Take Profit: ${take_profit:.2f}")
        print(f"  P&L: {pnl_percent:+.2f}%")
        
        return True  # Position toujours ouverte
    
    def run(self):
        """Boucle principale du chasseur d'opportunités"""
        print("🚀 DÉMARRAGE DU CHASSEUR D'OPPORTUNITÉS...")
        print(f"   ⏱️  Intervalle: {self.check_interval}s ({self.check_interval // 60} minutes)")
        print(f"   🎚️  Levier: x{self.leverage}")
        print(f"   🛡️  Stop Loss: {self.stop_loss_percent * 100}%")
        print(f"   🎯 Take Profit: {self.take_profit_percent * 100}%")
        print(f"   🔍 Surveillance SL/TP: Toutes les {self.monitor_interval}s")
        print(f"   (Appuie sur Ctrl+C pour arrêter)")
        print()
        
        # ✅ Démarrer le thread de surveillance dès le début
        self._start_monitoring()
        
        try:
            while True:
                self.cycle_count += 1
                
                print(f"\n{'=' * 100}")
                print(f"🔄 CYCLE #{self.cycle_count} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'=' * 100}")
                
                # Vérifier si une position est ouverte
                if self.current_position:
                    # ✅ Surveillance active du SL/TP avec fermeture manuelle
                    if self.monitor_position():
                        print(f"\n⏭️  Aucun scan (position active)")
                    else:
                        # Position fermée (SL/TP atteint), scanner pour nouvelle opportunité
                        opportunities = self.scan_all_opportunities()
                        
                        if opportunities:
                            best_opportunity = opportunities[0]
                            
                            print(f"\n{'=' * 100}")
                            print(f"🏆 MEILLEURE OPPORTUNITÉ")
                            print(f"{'=' * 100}")
                            print(f"  Paire: {best_opportunity['pair']}")
                            print(f"  Score: {best_opportunity['opportunity_score']}% ⭐")
                            print(f"  Action: {best_opportunity['action']}")
                            print(f"  Confiance: {best_opportunity['confidence']}%")
                            print(f"  Raison: {best_opportunity['reason']}")
                            print(f"  Risque: {best_opportunity['risk']}")
                            print(f"{'=' * 100}")
                            
                            # Ouvrir la position
                            self.open_position(best_opportunity)
                        else:
                            print("\n⚠️  Aucune opportunité détectée - Attente du prochain cycle")
                else:
                    # Pas de position ouverte, scanner
                    opportunities = self.scan_all_opportunities()
                    
                    if opportunities:
                        best_opportunity = opportunities[0]
                        
                        print(f"\n{'=' * 100}")
                        print(f"🏆 MEILLEURE OPPORTUNITÉ")
                        print(f"{'=' * 100}")
                        print(f"  Paire: {best_opportunity['pair']}")
                        print(f"  Score: {best_opportunity['opportunity_score']}% ⭐")
                        print(f"  Action: {best_opportunity['action']}")
                        print(f"  Confiance: {best_opportunity['confidence']}%")
                        print(f"  Raison: {best_opportunity['reason']}")
                        print(f"  Risque: {best_opportunity['risk']}")
                        print(f"{'=' * 100}")
                        
                        # Ouvrir la position
                        self.open_position(best_opportunity)
                    else:
                        print("\n⚠️  Aucune opportunité détectée - Attente du prochain cycle")
                
                print(f"\n✅ Cycle #{self.cycle_count} terminé - Attente {self.check_interval} secondes...")
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            print("\n\n⏸️  Arrêt du chasseur d'opportunités demandé...")
            print("🔄 Arrêt du thread de surveillance...")
            self._stop_monitoring()
            print("✅ Bot arrêté proprement")


if __name__ == "__main__":
    # Configurer les variables d'environnement
    os.environ['DRY_RUN'] = 'false'
    os.environ['LEVERAGE'] = '50'
    os.environ['STOP_LOSS_PERCENT'] = '0.005'
    os.environ['TAKE_PROFIT_PERCENT'] = '0.01'
    os.environ['CHECK_INTERVAL'] = '180'
    
    # Lancer le chasseur
    hunter = OpportunityHunter()
    hunter.run()

