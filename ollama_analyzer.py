"""
Analyseur de trading utilisant des modèles AI locaux via Ollama
Supporte: DeepSeek-R1, Qwen3
"""
import requests
import json
from typing import Dict, Optional


class OllamaAnalyzer:
    """Client pour analyser le marché avec des modèles Ollama locaux"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.deepseek_model = "deepseek-r1:latest"
        self.deepseek_v3_model = "deepseek-v3.1:671b-cloud"  # ✅ DEEPSEEK CLOUD ACTIVÉ (PAYÉ)
        self.qwen_model = "qwen2.5:3b"  # Version 3b installée
        self.timeout = 60  # 60 secondes pour DeepSeek cloud
        self.deepseek_timeout = 120  # 2 minutes pour DeepSeek cloud
        self.use_deepseek = True  # ✅ ACTIVER DEEPSEEK
    
    def analyze_with_deepseek(self, market_data: Dict, indicators: Dict, 
                               x_sentiment: Optional[Dict] = None,
                               grok_context: Optional[Dict] = None) -> Dict:
        """
        Analyse le marché avec DeepSeek-R1 (raisonnement avancé)
        """
        try:
            prompt = self._build_prompt(market_data, indicators, x_sentiment, grok_context, "DeepSeek-R1")
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.deepseek_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "top_p": 0.9,
                        "num_predict": 200  # Limiter la réponse
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_response(result.get('response', ''), "DeepSeek")
            else:
                print(f"⚠️  DeepSeek erreur: {response.status_code}")
                return self._empty_analysis("DeepSeek")
                
        except Exception as e:
            print(f"⚠️  Erreur DeepSeek: {e}")
            return self._empty_analysis("DeepSeek")
    
    def analyze_with_qwen(self, market_data: Dict, indicators: Dict, 
                          x_sentiment: Optional[Dict] = None,
                          grok_context: Optional[Dict] = None,
                          deepseek_hourly: Optional[Dict] = None) -> Dict:
        """
        Analyse le marché avec DeepSeek-v3.1 cloud (remplace Qwen, plus puissant)
        """
        try:
            prompt = self._build_prompt(market_data, indicators, x_sentiment, grok_context, "DeepSeek-v3.1", deepseek_hourly)
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.deepseek_v3_model,  # DeepSeek-v3.1 cloud via Ollama
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,  # Légèrement plus créatif
                        "top_p": 0.9,
                        "num_predict": 150  # Réponse un peu plus longue
                    }
                },
                timeout=self.timeout  # 60 secondes
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_response(result.get('response', ''), "DeepSeek-v3.1")
            else:
                print(f"⚠️  DeepSeek-v3.1 erreur: {response.status_code}")
                return self._empty_analysis("DeepSeek-v3.1")
                
        except Exception as e:
            print(f"⚠️  Erreur DeepSeek-v3.1: {e}")
            return self._empty_analysis("DeepSeek-v3.1")
    
    def _build_prompt(self, market_data: Dict, indicators: Dict, 
                      x_sentiment: Optional[Dict], grok_context: Optional[Dict], model_name: str,
                      deepseek_hourly: Optional[Dict] = None) -> str:
        """Construit le prompt pour l'analyse avec contexte Grok et DeepSeek hourly"""
        
        price = float(market_data.get('lastPrice', 0))
        volume = float(market_data.get('volume', 0))
        
        # Construire section Grok
        grok_section = ""
        if grok_context and grok_context.get('confidence', 0) > 0:
            grok_section = f"""
CONTEXTE GROK AI (Informations fraîches du marché):
- Recommandation: {grok_context.get('action', 'HOLD').upper()}
- Niveau de confiance: {grok_context.get('confidence', 0):.0f}%
- Analyse: {grok_context.get('reason', 'N/A')[:150]}
"""
        
        # Construire section DeepSeek hourly
        deepseek_section = ""
        if deepseek_hourly:
            market_ctx = deepseek_hourly.get('market_context', 'range').upper()
            strategy = deepseek_hourly.get('scalping_strategy', 'N/A')
            deepseek_section = f"""
DeepSeek (horaire): Marché {market_ctx} - {strategy}
"""
        
        # Prompt MINIMALISTE pour Qwen (ultra-rapide pour scalping 30s)
        rsi = indicators.get('rsi', 50)
        ema9 = indicators.get('ema_9', 0)
        trend_signal = "HAUSSE" if price > ema9 else "BAISSE"
        rsi_signal = "SURACHETÉ" if rsi > 70 else "SURVENDU" if rsi < 30 else "NEUTRE"
        
        # Extraire la paire du market_data (symbol)
        symbol = market_data.get('symbol', 'ASTERUSDT')
        pair = symbol.replace('USDT', '/USDT')
        
        prompt = f"""SCALPING {pair}
Prix: ${price:.4f}
RSI: {rsi:.0f} ({rsi_signal})
Tendance: {trend_signal} (EMA9)
Volume: {indicators.get('volume_ratio', 1):.1f}x
{deepseek_section}{grok_section}
Décision rapide buy/sell/hold pour scalping 1%.
JSON: {{"action":"","confidence":0,"reason":"","risk_level":""}}"""
        
        return prompt
    
    def _parse_response(self, response_text: str, model_name: str) -> Dict:
        """Parse la réponse JSON du modèle"""
        try:
            # Trouver le JSON dans la réponse
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            
            if start != -1 and end > start:
                json_str = response_text[start:end]
                data = json.loads(json_str)
                
                # Normaliser les données
                result = {
                    'model': model_name,
                    'action': data.get('action', 'hold').lower(),
                    'confidence': float(data.get('confidence', 0)),
                    'opportunity_score': float(data.get('opportunity_score', 0)),  # ✅ AJOUTÉ
                    'reason': data.get('reason', 'N/A'),
                    'risk_level': data.get('risk_level', 'medium'),
                    'risk': data.get('risk', data.get('risk_level', 'medium')).upper()  # Normaliser risk
                }
                
                # ✅ Ajouter TP/SL si présents
                if 'take_profit' in data and data['take_profit'] is not None:
                    result['take_profit'] = float(data['take_profit'])
                if 'stop_loss' in data and data['stop_loss'] is not None:
                    result['stop_loss'] = float(data['stop_loss'])
                
                return result
            else:
                # Fallback: analyser le texte brut
                text_lower = response_text.lower()
                
                if 'buy' in text_lower or 'long' in text_lower or 'achat' in text_lower:
                    action = 'buy'
                elif 'sell' in text_lower or 'short' in text_lower or 'vente' in text_lower:
                    action = 'sell'
                else:
                    action = 'hold'
                
                return {
                    'model': model_name,
                    'action': action,
                    'confidence': 50,
                    'opportunity_score': 50 if action != 'hold' else 0,  # ✅ AJOUTÉ
                    'reason': response_text[:200],
                    'risk_level': 'medium',
                    'risk': 'MEDIUM'
                }
                
        except Exception as e:
            print(f"⚠️  Erreur parsing {model_name}: {e}")
            return self._empty_analysis(model_name)
    
    def _empty_analysis(self, model_name: str) -> Dict:
        """Retourne une analyse vide en cas d'erreur"""
        return {
            'model': model_name,
            'action': 'hold',
            'confidence': 0,
            'opportunity_score': 0,  # ✅ AJOUTÉ
            'reason': 'Erreur de communication avec le modèle',
            'risk_level': 'high',
            'risk': 'HIGH'
        }
    
    def analyze_opportunity(self, pair: str, market_data: Dict, indicators: Dict, tech_signal: Dict) -> Dict:
        """
        Analyse une paire pour détecter une opportunité de trading
        Retourne un score d'opportunité de 0 à 100
        """
        try:
            # Construire un prompt optimisé pour la détection d'opportunités
            prompt = f"""Tu es un expert en trading de cryptomonnaies. Analyse cette paire et donne un SCORE D'OPPORTUNITÉ de 0 à 100.

PAIRE: {pair}
PRIX ACTUEL: ${market_data['current_price']:.6f}
VARIATION 24H: {market_data['price_change_24h']:.2f}%
VOLUME 24H: ${market_data['volume_24h']:.2f}

INDICATEURS TECHNIQUES:
- RSI: {indicators.get('rsi', 50):.2f}
- MACD: {indicators.get('macd', 0):.6f}
- EMA9: {indicators.get('ema_9', 0):.6f}
- Prix vs EMA9: {"AU-DESSUS (hausse)" if market_data['current_price'] > indicators.get('ema_9', 0) else "EN-DESSOUS (baisse)"}
- Signal technique: {tech_signal.get('action', 'HOLD')} (force: {tech_signal.get('strength', 0):.0f}%)

CRITÈRES D'OPPORTUNITÉ:
1. VOLATILITÉ: Plus de volatilité = meilleur score (scalping)
2. MOMENTUM: RSI extrême (< 30 ou > 70) + MACD qui confirme = bon score
3. TENDANCE: Prix aligné avec EMA9 = bon score
4. SIGNAL TECHNIQUE: Signal fort = bon score

RÉPONDS UNIQUEMENT EN JSON:
{{
  "action": "BUY" ou "SELL" ou "HOLD",
  "confidence": 0-100,
  "opportunity_score": 0-100,
  "reason": "Raison courte (max 80 caractères)",
  "risk": "LOW" ou "MEDIUM" ou "HIGH"
}}

Score d'opportunité:
- 90-100: EXCELLENTE opportunité (RSI extrême + MACD fort + tendance claire)
- 70-89: BONNE opportunité (2 critères sur 3)
- 50-69: Opportunité MOYENNE (1 critère fort)
- 0-49: PAS d'opportunité (HOLD)"""

            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.deepseek_v3_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,  # Plus déterministe
                        "num_predict": 100   # Réponse courte
                    }
                },
                timeout=15  # Timeout court pour scan rapide
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = self._parse_response(result.get('response', ''), "OpportunityHunter")
                
                # Assurer que opportunity_score existe
                if 'opportunity_score' not in analysis:
                    # Calculer un score basé sur la confiance et l'action
                    if analysis.get('action', 'hold').upper() == 'HOLD':
                        analysis['opportunity_score'] = 0
                    else:
                        analysis['opportunity_score'] = analysis.get('confidence', 50)
                
                return analysis
            else:
                return {'action': 'HOLD', 'confidence': 0, 'opportunity_score': 0, 'reason': 'API error', 'risk': 'UNKNOWN'}
                
        except requests.exceptions.Timeout:
            print(f"⏱️  Timeout")
            return {'action': 'HOLD', 'confidence': 0, 'opportunity_score': 0, 'reason': 'Timeout', 'risk': 'UNKNOWN'}
        except Exception as e:
            print(f"⚠️  Erreur: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'opportunity_score': 0, 'reason': str(e)[:50], 'risk': 'UNKNOWN'}
    
    def combine_analyses(self, grok: Dict, deepseek: Dict, qwen: Dict) -> Dict:
        """
        Combine les 3 avis (Grok + DeepSeek + Qwen) pour une décision finale
        
        Système de vote avec pondération:
        - Grok: 40% (cloud, très performant)
        - DeepSeek: 35% (raisonnement avancé)
        - Qwen: 25% (rapide, local)
        """
        
        # Scores par action
        buy_score = 0
        sell_score = 0
        hold_score = 0
        
        # Grok (40%)
        if grok['action'] == 'buy':
            buy_score += grok['confidence'] * 0.4
        elif grok['action'] == 'sell':
            sell_score += grok['confidence'] * 0.4
        else:
            hold_score += grok['confidence'] * 0.4
        
        # DeepSeek (35%)
        if deepseek['action'] == 'buy':
            buy_score += deepseek['confidence'] * 0.35
        elif deepseek['action'] == 'sell':
            sell_score += deepseek['confidence'] * 0.35
        else:
            hold_score += deepseek['confidence'] * 0.35
        
        # Qwen (25%)
        if qwen['action'] == 'buy':
            buy_score += qwen['confidence'] * 0.25
        elif qwen['action'] == 'sell':
            sell_score += qwen['confidence'] * 0.25
        else:
            hold_score += qwen['confidence'] * 0.25
        
        # Déterminer l'action finale
        max_score = max(buy_score, sell_score, hold_score)
        
        if max_score == buy_score:
            final_action = 'buy'
            final_confidence = buy_score
        elif max_score == sell_score:
            final_action = 'sell'
            final_confidence = sell_score
        else:
            final_action = 'hold'
            final_confidence = hold_score
        
        # Construire la raison combinée
        votes = []
        if grok['action'] != 'hold':
            votes.append(f"Grok: {grok['action'].upper()} ({grok['confidence']:.0f}%)")
        if deepseek['action'] != 'hold':
            votes.append(f"DeepSeek: {deepseek['action'].upper()} ({deepseek['confidence']:.0f}%)")
        if qwen['action'] != 'hold':
            votes.append(f"Qwen: {qwen['action'].upper()} ({qwen['confidence']:.0f}%)")
        
        reason = f"Vote multi-AI: {' | '.join(votes) if votes else 'Aucun consensus clair'}"
        
        return {
            'action': final_action,
            'confidence': final_confidence,
            'reason': reason,
            'grok_vote': f"{grok['action']} ({grok['confidence']:.0f}%)",
            'deepseek_vote': f"{deepseek['action']} ({deepseek['confidence']:.0f}%)",
            'qwen_vote': f"{qwen['action']} ({qwen['confidence']:.0f}%)",
            'consensus': buy_score == sell_score == hold_score  # Pas de consensus
        }
    
    def deepseek_hourly_market_analysis(self, multi_pair_data: Dict) -> Dict:
        """
        Analyse horaire du marché global avec DeepSeek-v3.1 (gros modèle cloud)
        Fournit un résumé stratégique pour guider Qwen sur plusieurs paires
        
        Args:
            multi_pair_data: Dict contenant les données de plusieurs paires
                {
                    'ASTER/USDT': {indicators, market_data, ...},
                    'BTC/USDT': {indicators, market_data, ...},
                    'SOL/USDT': {indicators, market_data, ...},
                    'ETH/USDT': {indicators, market_data, ...}
                }
        
        Returns:
            Dict avec le résumé stratégique horaire
        """
        try:
            # Construire un prompt stratégique pour DeepSeek-v3.1
            prompt = self._build_hourly_analysis_prompt(multi_pair_data)
            
            print(f"🧠 Consultation DeepSeek-v3.1 (analyse horaire globale)...")
            
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.deepseek_v3_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.4,  # Équilibré
                        "top_p": 0.9,
                        "num_predict": 500  # Résumé détaillé mais pas trop long
                    }
                },
                timeout=self.deepseek_timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result.get('response', '')
                
                # Parser le résumé JSON de DeepSeek
                parsed = self._parse_deepseek_hourly_response(response_text)
                print(f"  ✅ DeepSeek-v3.1: Analyse horaire complétée")
                return parsed
            else:
                print(f"  ⚠️  DeepSeek-v3.1 erreur HTTP: {response.status_code}")
                return self._empty_hourly_analysis()
                
        except Exception as e:
            print(f"  ⚠️  Erreur DeepSeek-v3.1: {e}")
            return self._empty_hourly_analysis()
    
    def _build_hourly_analysis_prompt(self, multi_pair_data: Dict) -> str:
        """Construit le prompt d'analyse horaire pour DeepSeek-v3.1"""
        
        # Résumer les données de chaque paire
        pairs_summary = []
        for pair, data in multi_pair_data.items():
            market = data.get('market_data', {})
            indicators = data.get('indicators', {})
            
            price = float(market.get('lastPrice', 0))
            volume_24h = float(market.get('volume', 0))
            rsi = indicators.get('rsi', 50)
            trend = indicators.get('trend', 'neutral')
            
            pairs_summary.append(f"""
{pair}:
  Prix: ${price:.6f}
  Volume 24h: ${volume_24h:,.0f}
  RSI: {rsi:.0f} ({'SURACHETÉ' if rsi > 70 else 'SURVENDU' if rsi < 30 else 'NEUTRE'})
  Tendance: {trend.upper()}""")
        
        prompt = f"""🌍 EXPERT ANALYSE CRYPTO - RÉSUMÉ HORAIRE MULTI-PAIRES

Tu es un expert trader crypto. Analyse l'état global du marché pour du SCALPING agressif.

📊 DONNÉES DES PAIRES:
{''.join(pairs_summary)}

🎯 MISSION:
Fournis un résumé stratégique CONCIS pour guider un bot de scalping sur ces paires.
Identifie:
1. La paire LA PLUS PROMETTEUSE pour scalper maintenant
2. Les indicateurs clés à surveiller pour chaque paire
3. Le contexte macro du marché crypto (bull/bear/range)
4. Les risques majeurs actuels

Réponds UNIQUEMENT en JSON (pas de texte avant ou après):
{{
  "market_context": "bull|bear|range",
  "best_pair": "ASTER/USDT|BTC/USDT|SOL/USDT|ETH/USDT",
  "best_pair_reason": "raison courte",
  "key_indicators": {{
    "ASTER/USDT": "conseil court",
    "BTC/USDT": "conseil court",
    "SOL/USDT": "conseil court",
    "ETH/USDT": "conseil court"
  }},
  "major_risks": ["risque1", "risque2"],
  "scalping_strategy": "stratégie globale courte"
}}"""
        
        return prompt
    
    def _parse_deepseek_hourly_response(self, response_text: str) -> Dict:
        """Parse la réponse JSON de DeepSeek-v3.1 pour l'analyse horaire"""
        try:
            # Extraire le JSON (parfois avec du texte autour)
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response_text[json_start:json_end]
                data = json.loads(json_str)
                
                return {
                    'market_context': data.get('market_context', 'range'),
                    'best_pair': data.get('best_pair', 'ASTER/USDT'),
                    'best_pair_reason': data.get('best_pair_reason', ''),
                    'key_indicators': data.get('key_indicators', {}),
                    'major_risks': data.get('major_risks', []),
                    'scalping_strategy': data.get('scalping_strategy', 'Scalping prudent sur tous les signaux clairs'),
                    'timestamp': None  # Sera ajouté par le bot
                }
            else:
                raise ValueError("Pas de JSON trouvé dans la réponse")
                
        except Exception as e:
            print(f"    ⚠️  Erreur parsing DeepSeek: {e}")
            return self._empty_hourly_analysis()
    
    def _empty_hourly_analysis(self) -> Dict:
        """Retourne une analyse horaire vide si DeepSeek échoue"""
        return {
            'market_context': 'range',
            'best_pair': 'ASTER/USDT',
            'best_pair_reason': 'Analyse non disponible',
            'key_indicators': {
                'ASTER/USDT': 'Suivre RSI et volume',
                'BTC/USDT': 'Suivre RSI et volume',
                'SOL/USDT': 'Suivre RSI et volume',
                'ETH/USDT': 'Suivre RSI et volume'
            },
            'major_risks': ['Volatilité élevée'],
            'scalping_strategy': 'Scalping prudent sur signaux techniques clairs',
            'timestamp': None
        }
    
    def analyze_aggressive_trade(self, pair: str, market_data: Dict, indicators: Dict, 
                                 tech_signal: Dict, position_info: Optional[Dict] = None,
                                 daily_context: Optional[Dict] = None) -> Dict:
        """
        Analyse AGRESSIVE pour décision rapide (30s)
        DeepSeek décide: OUVRIR / FERMER / TENIR avec SL/TP dynamiques
        """
        try:
            # Construire prompt détaillé pour DeepSeek cloud
            rsi = indicators.get('rsi', 50)
            price = market_data.get('current_price', 0)
            change_24h = market_data.get('price_change_24h', 0)
            
            prompt = f"""Trading +3%/jour (objectif réaliste). {pair}: ${price:.4f} ({change_24h:+.1f}%)
RSI={rsi:.0f} MACD={indicators.get('macd', 0):.4f} Signal={tech_signal.get('action', 'HOLD')}
P&L jour: {market_data.get('daily_pnl', 0):+.1f} USDT Objectif: +{market_data.get('daily_target', 0.03)*100}%"""

            if position_info:
                prompt += f"""
Position {position_info['side']} entrée ${position_info['entry_price']:.4f} P&L={position_info['pnl_percent']:+.1f}%"""

            prompt += """

Réponds JSON strict:
{"action":"BUY/SELL/CLOSE/HOLD","confidence":80,"opportunity_score":75,"reason":"courte","risk":"MEDIUM","take_profit":null,"stop_loss":null}"""

            # Appeler DeepSeek-v3.1
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.deepseek_v3_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,  # Plus créatif pour agressivité
                        "top_p": 0.9,
                        "num_predict": 150
                    }
                },
                timeout=30  # Max 30s
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._parse_response(result.get('response', ''), "DeepSeek-Aggressive")
            else:
                print(f"⚠️  DeepSeek erreur: {response.status_code}")
                return {'action': 'HOLD', 'confidence': 0, 'opportunity_score': 0, 'reason': 'Erreur API', 'risk': 'HIGH'}
        
        except Exception as e:
            print(f"⚠️  Erreur DeepSeek agressif: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'opportunity_score': 0, 'reason': 'Erreur analyse', 'risk': 'HIGH'}

