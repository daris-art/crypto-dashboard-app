# main.py
import sys
from PyQt6.QtWidgets import QApplication
from model import CryptoModel
from view import CryptoView
from controller import CryptoController

def main():
    """
    Point d'entrée principal de l'application.
    Initialise et connecte les composants MVC.
    """
    app = QApplication(sys.argv)
    
    # Appliquer un style pour un look plus moderne
    app.setStyle("Fusion")

    # Création des composants MVC
    model = CryptoModel()
    view = CryptoView()
    controller = CryptoController(model, view)

    # Lancer l'application
    view.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
