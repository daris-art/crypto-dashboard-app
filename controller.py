# controller.py
from PyQt6.QtCore import QTimer

class CryptoController:
    """
    Fait le lien entre le Modèle et la Vue.
    """
    def __init__(self, model, view):
        self.model = model
        self.view = view
        
        # Connecter les signaux de la vue aux méthodes du contrôleur
        self.view.crypto_selector.currentIndexChanged.connect(self.on_selection_change)
        self.view.timeframe_selector.currentIndexChanged.connect(self.on_selection_change)
        
        # Initialiser l'application
        self.initial_load()
        
        # Mettre en place un timer pour rafraîchir les prix toutes les 30 secondes
        self.price_timer = QTimer()
        self.price_timer.timeout.connect(self.update_live_prices)
        self.price_timer.start(30000) # 30,000 ms = 30 secondes

    def initial_load(self):
        """Charge les données initiales au lancement."""
        # Remplir le sélecteur de cryptos
        crypto_names = [crypto.name for crypto in self.model.cryptos.values()]
        self.view.populate_crypto_selector(crypto_names)
        
        # Mettre à jour les prix et le graphique
        self.update_live_prices()
        self.update_chart_and_analysis()

    def update_live_prices(self):
        """Met à jour la table des prix."""
        prices = self.model.get_crypto_prices()
        if prices:
            self.view.update_price_table(prices)

    def on_selection_change(self):
        """Appelé quand l'utilisateur change la crypto ou la période."""
        self.update_chart_and_analysis()

    def update_chart_and_analysis(self):
        """Met à jour le graphique et l'analyse IA."""
        crypto_name = self.view.get_selected_crypto_name()
        timeframe = self.view.get_selected_timeframe()
        
        # Trouver le symbole correspondant au nom
        symbol = None
        for s, c in self.model.cryptos.items():
            if c.name == crypto_name:
                symbol = s
                break
        
        if not symbol:
            return

        # Mettre à jour le graphique
        historical_data = self.model.get_historical_data(symbol, timeframe)
        self.view.plot_historical_data(historical_data)
        
        # Mettre à jour l'analyse IA
        self.view.update_ai_analysis("<i>Génération de l'analyse en cours...</i>")
        analysis = self.model.get_ai_analysis(crypto_name)
        self.view.update_ai_analysis(analysis)

