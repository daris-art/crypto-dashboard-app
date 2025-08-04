# view.py
import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QComboBox, QLabel, QTextEdit, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
import pyqtgraph as pg

class CryptoView(QMainWindow):
    """
    Gère l'interface graphique de l'application.
    Ne contient aucune logique métier.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Crypto Dashboard Pro")
        self.setGeometry(100, 100, 1200, 800)

        # Widget central et layout principal
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        # --- Colonne de Gauche (Prix et Contrôles) ---
        left_column_layout = QVBoxLayout()
        
        # Tableau des prix
        self.price_table = QTableWidget()
        self.price_table.setColumnCount(3)
        self.price_table.setHorizontalHeaderLabels(["Nom", "Prix (USD)", "Changement 24h"])
        self.price_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.price_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.price_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.price_table.verticalHeader().setVisible(False)
        self.price_table.setStyleSheet("""
            QTableWidget {
                font-size: 14px;
                alternate-background-color: #f0f0f0;
            }
            QHeaderView::section {
                background-color: #4a4a4a;
                color: white;
                font-weight: bold;
                padding: 4px;
            }
        """)
        
        # --- Colonne de Droite (Graphiques et Analyse) ---
        right_column_layout = QVBoxLayout()
        
        # Controles du graphique
        graph_controls_layout = QHBoxLayout()
        self.crypto_selector = QComboBox()
        self.timeframe_selector = QComboBox()
        self.timeframe_selector.addItems(["1 Jour", "7 Jours", "1 Mois", "1 An"])
        
        graph_controls_layout.addWidget(QLabel("Actif:"))
        graph_controls_layout.addWidget(self.crypto_selector)
        graph_controls_layout.addWidget(QLabel("Période:"))
        graph_controls_layout.addWidget(self.timeframe_selector)
        
        # Widget du graphique
        pg.setConfigOption('background', 'w')
        pg.setConfigOption('foreground', 'k')
        self.graph_widget = pg.PlotWidget()
        self.graph_widget.showGrid(x=True, y=True, alpha=0.3)
        self.graph_widget.getAxis('bottom').setLabel('Date')
        self.graph_widget.getAxis('left').setLabel('Prix (USD)')
        
        # Zone d'analyse IA
        self.ai_analysis_label = QLabel("Analyse et Actualités par IA")
        self.ai_analysis_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 10px;")
        self.ai_analysis_text = QTextEdit()
        self.ai_analysis_text.setReadOnly(True)
        self.ai_analysis_text.setStyleSheet("font-size: 14px; background-color: #f8f8f8;")
        self.ai_analysis_text.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        # Assemblage des layouts
        left_column_layout.addWidget(QLabel("Cours en direct"))
        left_column_layout.addWidget(self.price_table)
        
        right_column_layout.addLayout(graph_controls_layout)
        right_column_layout.addWidget(self.graph_widget, stretch=3) # Donne plus de place au graphique
        right_column_layout.addWidget(self.ai_analysis_label)
        right_column_layout.addWidget(self.ai_analysis_text, stretch=1)

        self.main_layout.addLayout(left_column_layout, stretch=1)
        self.main_layout.addLayout(right_column_layout, stretch=2)

    def update_price_table(self, cryptos: list):
        """Met à jour le tableau des prix avec les nouvelles données."""
        self.price_table.setRowCount(len(cryptos))
        for row, crypto in enumerate(cryptos):
            # Nom
            self.price_table.setItem(row, 0, QTableWidgetItem(crypto.name))
            # Prix
            self.price_table.setItem(row, 1, QTableWidgetItem(f"${crypto.price:,.2f}"))
            # Changement 24h
            change_item = QTableWidgetItem(f"{crypto.change_24h:+.2f}%")
            change_item.setForeground(QColor('green') if crypto.change_24h >= 0 else QColor('red'))
            self.price_table.setItem(row, 2, change_item)
            
            # Centrer le texte
            for col in range(3):
                self.price_table.item(row, col).setTextAlignment(Qt.AlignmentFlag.AlignCenter)

    def populate_crypto_selector(self, crypto_names: list):
        """Remplit le sélecteur de cryptomonnaies."""
        self.crypto_selector.addItems(crypto_names)

    def plot_historical_data(self, data: list):
        """Affiche les données historiques sur le graphique."""
        self.graph_widget.clear()
        if not data:
            return
            
        # Les données de Gemini sont [timestamp, open, high, low, close, volume]
        # pyqtgraph utilise un format spécifique pour les chandeliers
        candlestick_data = []
        for i, row in enumerate(data):
            candlestick_data.append({'x': i, 'o': row[1], 'h': row[2], 'l': row[3], 'c': row[4]})
            
        item = pg.CandlestickItem(candlestick_data)
        self.graph_widget.addItem(item)
        
        # Mettre à jour les labels de l'axe X pour afficher les dates
        timestamps = [row[0] / 1000 for row in data] # Convertir ms en s
        ticks = []
        if len(timestamps) > 1:
            step = max(1, len(timestamps) // 5) # Afficher environ 5 labels
            for i in range(0, len(timestamps), step):
                from datetime import datetime
                dt_object = datetime.fromtimestamp(timestamps[i])
                ticks.append((i, dt_object.strftime('%d/%m/%Y')))
        
        axis = self.graph_widget.getAxis('bottom')
        axis.setTicks([ticks])

    def update_ai_analysis(self, text: str):
        """Met à jour la zone de texte avec l'analyse de l'IA."""
        self.ai_analysis_text.setMarkdown(text)

    def get_selected_crypto_name(self) -> str:
        """Retourne le nom de la crypto sélectionnée."""
        return self.crypto_selector.currentText()

    def get_selected_timeframe(self) -> str:
        """Retourne la période sélectionnée."""
        return self.timeframe_selector.currentText()
