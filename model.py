# model.py
import requests
from dataclasses import dataclass
from typing import List, Dict, Optional
import google.generativeai as genai
from config import GOOGLE_API_KEY

# Configuration du modèle de langage Google
try:
    genai.configure(api_key=GOOGLE_API_KEY)
    text_generation_model = genai.GenerativeModel('gemini-pro')
except Exception as e:
    print(f"Erreur de configuration de l'API Google: {e}")
    text_generation_model = None

@dataclass
class Crypto:
    symbol: str
    name: str
    price: float = 0.0
    change_24h: float = 0.0

class CryptoModel:
    """
    Gère toutes les données et les interactions avec les API externes.
    Ne connaît rien de l'interface graphique.
    """
    def __init__(self):
        self.base_url_gemini = "https://api.gemini.com/v2"
        self.cryptos: Dict[str, Crypto] = {
            "btcusd": Crypto(symbol="btcusd", name="Bitcoin"),
            "ethusd": Crypto(symbol="ethusd", name="Ethereum"),
            "dogeusd": Crypto(symbol="dogeusd", name="Dogecoin"),
            "solusd": Crypto(symbol="solusd", name="Solana"),
            "xrpusd": Crypto(symbol="xrpusd", name="XRP"),
        }
        self.timeframes = {
            "1 Jour": "15m",
            "7 Jours": "1hr",
            "1 Mois": "6hr",
            "1 An": "1day"
        }

    def get_crypto_prices(self) -> Optional[List[Crypto]]:
        """Récupère les prix actuels depuis l'API Gemini."""
        try:
            response = requests.get(f"{self.base_url_gemini}/ticker/all")
            response.raise_for_status()
            data = response.json()

            for item in data:
                symbol = item.get('symbol', '').lower()
                if symbol in self.cryptos:
                    self.cryptos[symbol].price = float(item.get('close', 0.0))
                    # Calcul du changement sur 24h
                    open_price = float(item.get('open', 0.0))
                    if open_price > 0:
                        self.cryptos[symbol].change_24h = ((self.cryptos[symbol].price - open_price) / open_price) * 100
            
            return list(self.cryptos.values())
        except requests.RequestException as e:
            print(f"Erreur API (prix): {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str) -> Optional[List[list]]:
        """
        Récupère les données historiques (OHLCV) pour une crypto et une période.
        Format de retour: [[timestamp, open, high, low, close, volume], ...]
        """
        if symbol not in self.cryptos or timeframe not in self.timeframes:
            return None
            
        api_timeframe = self.timeframes[timeframe]
        try:
            url = f"{self.base_url_gemini}/candles/{symbol}/{api_timeframe}"
            response = requests.get(url)
            response.raise_for_status()
            # Les données sont retournées dans l'ordre chronologique, parfait pour les graphiques
            return response.json()
        except requests.RequestException as e:
            print(f"Erreur API (historique): {e}")
            return None

    def get_ai_analysis(self, crypto_name: str) -> str:
        """
        Interroge le modèle Gemini pour une analyse et les actualités.
        """
        if not text_generation_model:
            return "Le modèle d'IA n'est pas configuré. Vérifiez votre clé API dans config.py."
            
        prompt = (
            f"Agis comme un analyste financier spécialisé en cryptomonnaies. "
            f"Fournis une analyse concise pour {crypto_name} en 3 parties :\n"
            f"1. **Prévision à court terme** : Donne une prévision réaliste (haussière, baissière, neutre) pour les prochains jours, en te basant sur les tendances actuelles du marché. Justifie en une phrase.\n"
            f"2. **Actualités Clés** : Résume en 2 ou 3 points les actualités les plus importantes et récentes qui pourraient impacter le prix de {crypto_name}.\n"
            f"3. **Conseil Pratique** : Donne un conseil simple et actionnable pour un investisseur débutant intéressé par {crypto_name}.\n"
            f"Utilise un ton neutre et informatif. Formate ta réponse en Markdown."
        )
        
        try:
            response = text_generation_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Erreur lors de la génération de l'analyse IA : {e}"

