# ⚽ Sports Betting AI Platform

Une plateforme web intelligente de prédiction de résultats sportifs avec deep learning et détection de value bets.

## 🎯 Fonctionnalités Principales

### 1. Prédiction de Matchs (1X2, Over/Under, BTTS)
- **Modèle Deep Learning** : Réseau de neurones multi-couches (MLP)
- **Sorties** :
  - Résultat du match (Victoire domicile / Nul / Victoire extérieur)
  - Probabilités Over/Under 2.5 buts
  - Probabilités Both Teams To Score (BTTS)

### 2. Détection de Value Bets
- Compare les probabilités du modèle avec les cotes bookmakers
- Identifie les écarts positifs (edge > 5%)
- Niveaux de confiance : High (>15%), Medium (>10%), Low (>5%)

### 3. Apprentissage Continu
- Réentraînement par lots (batch retraining)
- Buffer de nouveaux matchs pour mise à jour
- Adaptation aux nouvelles tendances

### 4. Interface Web Interactive (Streamlit)
- Dashboard avec statistiques en temps réel
- Analyseur de matchs individuel
- Détecteur de value bets filtrable
- Performance tracking (ROI, accuracy, bankroll)

## 📁 Architecture du Projet

```
/workspace
├── data/
│   ├── generate_data.py          # Générateur de données historiques
│   └── historical_matches.csv    # Données d'entraînement
├── models/
│   ├── model.py                  # Modèle Deep Learning + ValueBetDetector
│   └── prediction_model.joblib   # Modèle entraîné sauvegardé
├── utils/
│   └── online_learning.py        # Module d'apprentissage continu
├── app/
│   └── streamlit_app.py          # Application web Streamlit
├── requirements.txt              # Dépendances Python
└── README.md                     # Ce fichier
```

## 🚀 Installation et Démarrage

### Prérequis
- Python 3.8+
- pip

### 1. Installer les dépendances

```bash
pip install pandas numpy scikit-learn joblib streamlit
```

### 2. Générer les données d'entraînement

```bash
cd /workspace
python data/generate_data.py
```

Cela génère 5000 matchs historiques synthétiques avec :
- Statistiques de match (xG, tirs, possession)
- Cotes bookmakers
- Features de forme (5 derniers matchs)

### 3. Entraîner le modèle

Le modèle s'entraîne automatiquement lors de la première utilisation, ou manuellement :

```bash
python models/model.py
```

### 4. Lancer l'application web

```bash
streamlit run app/streamlit_app.py
```

L'application sera accessible à `http://localhost:8501`

## 🧠 Architecture du Modèle

### Réseau de Neurones (MLP)

```
Input Layer (16 features)
        ↓
Dense Layer (128 neurons, ReLU)
        ↓
Dropout (0.3)
        ↓
Dense Layer (64 neurons, ReLU)
        ↓
Dropout (0.2)
        ↓
Dense Layer (32 neurons, ReLU)
        ↓
Output Layer (Softmax: 3 classes)
```

### Features Utilisées

| Feature | Description |
|---------|-------------|
| home_xg, away_xg | Expected goals domicile/extérieur |
| home_shots, away_shots | Nombre de tirs |
| home_shots_on_target | Tirs cadrés |
| home_possession, away_possession | Possession de balle (%) |
| form_home_last5, form_away_last5 | Forme récente (points/match) |
| home_goal_diff_avg | Différence de buts moyenne |
| home_attacking_strength | Force offensive |
| home_defensive_strength | Force défensive |

### Métriques d'Évaluation

- **Accuracy** : Pourcentage de prédictions correctes
- **Log Loss** : Qualité des probabilités (plus bas = mieux)
- **Brier Score** : Calibration des probabilités

## 💰 Détection de Value Bets

### Formule

```
Value = P_modèle - P_implicite_bookmaker
où P_implicite = 1 / cote
```

### Règles de Décision

| Edge | Confiance | Action |
|------|-----------|--------|
| > 15% | Haute | Pari fort |
| > 10% | Moyenne | Pari recommandé |
| > 5%  | Basse | Pari optionnel |

## 📊 Pages de l'Application

### 🏠 Dashboard
- Statistiques globales
- Matchs récents avec prédictions
- Taux de victoires domicile/extérieur

### 📊 Match Analyzer
- Sélection de deux équipes
- Historique H2H
- Prédictions détaillées avec probabilités
- Estimations Over/Under et BTTS

### 💰 Value Bets
- Liste des opportunités détectées
- Filtres par confiance et type de pari
- Téléchargement CSV

### 📈 Model Performance
- Accuracy globale et par type de résultat
- Simulation ROI avec historique de bankroll
- Calibration des probabilités

## 🔁 Apprentissage Continu

### Utilisation du Module Online Learning

```python
from utils.online_learning import OnlineLearner

# Initialiser
learner = OnlineLearner()
learner.load_model()

# Ajouter un nouveau match
learner.add_new_match({
    'match_id': 5001,
    'home_team': 'Team_1',
    'away_team': 'Team_2',
    'result': 0,
    # ... autres features
})

# Réentraîner après accumulation
learner.retrain_model(force=True)
```

### Stratégie Recommandée

1. Collecter les résultats de matchs réels
2. Ajouter au buffer (minimum 100 matchs)
3. Réentraîner le modèle hebdomadairement
4. Surveiller la dérive des performances

## 📉 Limitations et Avertissements

⚠️ **Important** :
- Les données générées sont **synthétiques** (pour démonstration)
- Pour une utilisation réelle, utilisez des données sportives réelles
- Les paris sportifs comportent des risques financiers
- Aucun modèle ne garantit des gains systématiques
- Le marché des paris est efficient - les opportunités de value sont rares

## 🛠 Stack Technique

| Composant | Technologie |
|-----------|-------------|
| Backend ML | Python, scikit-learn |
| Deep Learning | MLPClassifier (ou TensorFlow optionnel) |
| Data Processing | Pandas, NumPy |
| Frontend | Streamlit |
| Model Storage | joblib |
| Data Storage | CSV (PostgreSQL possible) |

## 📈 Évolutions Futures

### Phase 2
- [ ] Intégration TensorFlow/Keras complet
- [ ] LSTM pour séries temporelles
- [ ] Scraping automatique de données réelles
- [ ] API REST pour intégrations externes

### Phase 3
- [ ] Gestion de bankroll optimisée (Kelly Criterion)
- [ ] Système de détection "sharp money"
- [ ] Multi-league support
- [ ] Containerisation Docker

## 📄 License

Ce projet est fourni à titre éducatif et de démonstration.

---

**Développé avec ❤️ pour la communauté Data Science**
