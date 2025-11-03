import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator
from ta.trend import MACD, SMAIndicator, EMAIndicator, ADXIndicator, CCIIndicator
from ta.volatility import AverageTrueRange, BollingerBands
from ta.volume import OnBalanceVolumeIndicator, VolumeWeightedAveragePrice


class TechnicalAnalyzer:
    """Analyse technique des données de marché"""
    
    def __init__(self):
        self.indicators = {}
    
    def calculate_indicators(self, klines: List[Dict]) -> Dict:
        """
        Calcule les indicateurs techniques à partir des données de chandeliers
        
        Args:
            klines: Liste de chandeliers avec open, high, low, close, volume
            
        Returns:
            Dict contenant tous les indicateurs calculés
        """
        if not klines or len(klines) < 50:
            return self._empty_indicators()
        
        try:
            # Convertir en DataFrame pandas
            df = pd.DataFrame(klines)
            
            # S'assurer que les colonnes nécessaires existent
            required_cols = ['close', 'high', 'low', 'volume']
            for col in required_cols:
                if col not in df.columns:
                    df[col] = 0
            
            df['close'] = pd.to_numeric(df['close'], errors='coerce')
            df['high'] = pd.to_numeric(df['high'], errors='coerce')
            df['low'] = pd.to_numeric(df['low'], errors='coerce')
            df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
            
            # RSI (Relative Strength Index)
            rsi_indicator = RSIIndicator(close=df['close'], window=14)
            rsi = rsi_indicator.rsi().iloc[-1]
            
            # Stochastic RSI (pour scalping rapide)
            stoch = StochasticOscillator(high=df['high'], low=df['low'], close=df['close'], window=14, smooth_window=3)
            stoch_k = stoch.stoch().iloc[-1]
            stoch_d = stoch.stoch_signal().iloc[-1]
            
            # Williams %R (momentum)
            williams = WilliamsRIndicator(high=df['high'], low=df['low'], close=df['close'], lbp=14)
            williams_r = williams.williams_r().iloc[-1]
            
            # MACD (Moving Average Convergence Divergence)
            macd_indicator = MACD(close=df['close'])
            macd = macd_indicator.macd().iloc[-1]
            macd_signal = macd_indicator.macd_signal().iloc[-1]
            macd_diff = macd_indicator.macd_diff().iloc[-1]
            
            # ADX (Average Directional Index) - force de la tendance
            adx = ADXIndicator(high=df['high'], low=df['low'], close=df['close'], window=14)
            adx_value = adx.adx().iloc[-1]
            adx_pos = adx.adx_pos().iloc[-1]
            adx_neg = adx.adx_neg().iloc[-1]
            
            # CCI (Commodity Channel Index)
            cci = CCIIndicator(high=df['high'], low=df['low'], close=df['close'], window=20)
            cci_value = cci.cci().iloc[-1]
            
            # ATR (Average True Range) - volatilité
            atr = AverageTrueRange(high=df['high'], low=df['low'], close=df['close'], window=14)
            atr_value = atr.average_true_range().iloc[-1]
            
            # OBV (On Balance Volume) - momentum de volume
            obv = OnBalanceVolumeIndicator(close=df['close'], volume=df['volume'])
            obv_value = obv.on_balance_volume().iloc[-1]
            
            # Moyennes mobiles simples
            sma_20 = SMAIndicator(close=df['close'], window=20).sma_indicator().iloc[-1]
            sma_50 = SMAIndicator(close=df['close'], window=50).sma_indicator().iloc[-1]
            
            # Moyennes mobiles exponentielles (pour scalping)
            ema_9 = EMAIndicator(close=df['close'], window=9).ema_indicator().iloc[-1]
            ema_12 = EMAIndicator(close=df['close'], window=12).ema_indicator().iloc[-1]
            ema_21 = EMAIndicator(close=df['close'], window=21).ema_indicator().iloc[-1]
            ema_26 = EMAIndicator(close=df['close'], window=26).ema_indicator().iloc[-1]
            ema_50 = EMAIndicator(close=df['close'], window=50).ema_indicator().iloc[-1]
            
            # Prix actuel
            current_price = float(df['close'].iloc[-1])
            
            # Support et résistance (basés sur les max/min récents)
            support = float(df['low'].tail(20).min())
            resistance = float(df['high'].tail(20).max())
            
            # Détection de tendance
            trend = self._detect_trend(df)
            
            # Volume moyen
            avg_volume = float(df['volume'].tail(20).mean())
            current_volume = float(df['volume'].iloc[-1])
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
            
            # Bollinger Bands
            bb_upper, bb_middle, bb_lower = self._calculate_bollinger_bands(df)
            
            # Distance aux bandes de Bollinger (pour scalping)
            bb_width = ((bb_upper - bb_lower) / bb_middle) * 100 if bb_middle > 0 else 0
            bb_position = ((current_price - bb_lower) / (bb_upper - bb_lower)) * 100 if (bb_upper - bb_lower) > 0 else 50
            
            self.indicators = {
                # RSI et variantes
                'rsi': float(rsi) if not pd.isna(rsi) else 50,
                'stoch_k': float(stoch_k) if not pd.isna(stoch_k) else 50,
                'stoch_d': float(stoch_d) if not pd.isna(stoch_d) else 50,
                'williams_r': float(williams_r) if not pd.isna(williams_r) else -50,
                
                # MACD
                'macd': float(macd) if not pd.isna(macd) else 0,
                'macd_signal': float(macd_signal) if not pd.isna(macd_signal) else 0,
                'macd_diff': float(macd_diff) if not pd.isna(macd_diff) else 0,
                
                # ADX (force de tendance)
                'adx': float(adx_value) if not pd.isna(adx_value) else 0,
                'adx_pos': float(adx_pos) if not pd.isna(adx_pos) else 0,
                'adx_neg': float(adx_neg) if not pd.isna(adx_neg) else 0,
                
                # CCI
                'cci': float(cci_value) if not pd.isna(cci_value) else 0,
                
                # ATR (volatilité)
                'atr': float(atr_value) if not pd.isna(atr_value) else 0,
                
                # OBV (volume)
                'obv': float(obv_value) if not pd.isna(obv_value) else 0,
                
                # Moyennes mobiles simples
                'sma_20': float(sma_20) if not pd.isna(sma_20) else current_price,
                'sma_50': float(sma_50) if not pd.isna(sma_50) else current_price,
                
                # Moyennes mobiles exponentielles (scalping)
                'ema_9': float(ema_9) if not pd.isna(ema_9) else current_price,
                'ema_12': float(ema_12) if not pd.isna(ema_12) else current_price,
                'ema_21': float(ema_21) if not pd.isna(ema_21) else current_price,
                'ema_26': float(ema_26) if not pd.isna(ema_26) else current_price,
                'ema_50': float(ema_50) if not pd.isna(ema_50) else current_price,
                
                # Prix et niveaux
                'current_price': current_price,
                'support': support,
                'resistance': resistance,
                'trend': trend,
                
                # Volume
                'avg_volume': avg_volume,
                'current_volume': current_volume,
                'volume_ratio': volume_ratio,
                
                # Bollinger Bands
                'bb_upper': bb_upper,
                'bb_middle': bb_middle,
                'bb_lower': bb_lower,
                'bb_width': bb_width,
                'bb_position': bb_position
            }
            
            return self.indicators
            
        except Exception as e:
            print(f"Erreur lors du calcul des indicateurs: {e}")
            return self._empty_indicators()
    
    def _detect_trend(self, df: pd.DataFrame) -> str:
        """Détecte la tendance du marché"""
        try:
            # Comparer les moyennes mobiles
            sma_20 = SMAIndicator(close=df['close'], window=20).sma_indicator().iloc[-1]
            sma_50 = SMAIndicator(close=df['close'], window=50).sma_indicator().iloc[-1]
            current_price = df['close'].iloc[-1]
            
            if pd.isna(sma_20) or pd.isna(sma_50):
                return 'neutral'
            
            # Tendance haussière
            if current_price > sma_20 > sma_50:
                return 'bullish'
            # Tendance baissière
            elif current_price < sma_20 < sma_50:
                return 'bearish'
            else:
                return 'neutral'
                
        except Exception:
            return 'neutral'
    
    def _calculate_bollinger_bands(self, df: pd.DataFrame, window: int = 20) -> tuple:
        """Calcule les bandes de Bollinger"""
        try:
            sma = df['close'].rolling(window=window).mean()
            std = df['close'].rolling(window=window).std()
            
            bb_upper = sma + (std * 2)
            bb_middle = sma
            bb_lower = sma - (std * 2)
            
            return (
                float(bb_upper.iloc[-1]),
                float(bb_middle.iloc[-1]),
                float(bb_lower.iloc[-1])
            )
        except Exception:
            current_price = float(df['close'].iloc[-1])
            return (current_price * 1.02, current_price, current_price * 0.98)
    
    def _empty_indicators(self) -> Dict:
        """Retourne un dictionnaire d'indicateurs vide"""
        return {
            # RSI et variantes
            'rsi': 50,
            'stoch_k': 50,
            'stoch_d': 50,
            'williams_r': -50,
            
            # MACD
            'macd': 0,
            'macd_signal': 0,
            'macd_diff': 0,
            
            # ADX
            'adx': 0,
            'adx_pos': 0,
            'adx_neg': 0,
            
            # CCI
            'cci': 0,
            
            # ATR
            'atr': 0,
            
            # OBV
            'obv': 0,
            
            # Moyennes mobiles simples
            'sma_20': 0,
            'sma_50': 0,
            
            # Moyennes mobiles exponentielles
            'ema_9': 0,
            'ema_12': 0,
            'ema_21': 0,
            'ema_26': 0,
            'ema_50': 0,
            
            # Prix et niveaux
            'current_price': 0,
            'support': 0,
            'resistance': 0,
            'trend': 'neutral',
            
            # Volume
            'avg_volume': 0,
            'current_volume': 0,
            'volume_ratio': 1,
            
            # Bollinger Bands
            'bb_upper': 0,
            'bb_middle': 0,
            'bb_lower': 0,
            'bb_width': 0,
            'bb_position': 50
        }
    
    def get_trading_signals(self) -> Dict:
        """
        Génère des signaux de trading basés sur les indicateurs
        
        Returns:
            Dict avec les signaux (buy/sell/hold) et leurs forces
        """
        if not self.indicators:
            return {'signal': 'hold', 'strength': 0, 'reasons': []}
        
        signals = []
        reasons = []
        
        rsi = self.indicators.get('rsi', 50)
        macd_diff = self.indicators.get('macd_diff', 0)
        trend = self.indicators.get('trend', 'neutral')
        current_price = self.indicators.get('current_price', 0)
        sma_20 = self.indicators.get('sma_20', 0)
        sma_50 = self.indicators.get('sma_50', 0)
        
        # Signal RSI
        if rsi < 30:
            signals.append(1)  # Signal d'achat
            reasons.append("RSI survendu (<30)")
        elif rsi > 70:
            signals.append(-1)  # Signal de vente
            reasons.append("RSI suracheté (>70)")
        
        # Signal MACD
        if macd_diff > 0:
            signals.append(1)
            reasons.append("MACD positif (momentum haussier)")
        elif macd_diff < 0:
            signals.append(-1)
            reasons.append("MACD négatif (momentum baissier)")
        
        # Signal de tendance
        if trend == 'bullish':
            signals.append(1)
            reasons.append("Tendance haussière")
        elif trend == 'bearish':
            signals.append(-1)
            reasons.append("Tendance baissière")
        
        # Signal de croisement de moyennes mobiles
        if sma_20 > 0 and sma_50 > 0:
            if current_price > sma_20 > sma_50:
                signals.append(1)
                reasons.append("Prix au-dessus des moyennes mobiles")
            elif current_price < sma_20 < sma_50:
                signals.append(-1)
                reasons.append("Prix en-dessous des moyennes mobiles")
        
        # Calculer le signal global
        if not signals:
            return {'signal': 'hold', 'strength': 0, 'reasons': ['Pas de signal clair']}
        
        avg_signal = sum(signals) / len(signals)
        strength = abs(avg_signal) * 100
        
        if avg_signal > 0.3:
            signal = 'buy'
        elif avg_signal < -0.3:
            signal = 'sell'
        else:
            signal = 'hold'
        
        return {
            'signal': signal,
            'strength': round(strength, 2),
            'reasons': reasons
        }


