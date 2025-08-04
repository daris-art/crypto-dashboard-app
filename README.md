# Crypto Dashboard Pro

Application de bureau en Python et PyQt6 pour suivre les cryptomonnaies en temps réel.

## Fonctionnalités
- Suivi des prix en direct pour plusieurs cryptomonnaies.
- Graphiques historiques sur plusieurs périodes (1J, 7J, 1M, 1A).
- Analyse et actualités générées par l'IA de Google (Gemini).

## Installation
1. Clonez le dépôt.
2. Installez les dépendances : `pip install PyQt6 pyqtgraph requests google-generativeai`
3. Créez un fichier `config.py` et ajoutez votre clé API Google : `GOOGLE_API_KEY = "VOTRE_CLE_API"`
4. Lancez l'application : `python main.py`
