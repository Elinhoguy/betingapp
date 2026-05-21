# Guide d'Installation - BankConv Pro

## Prérequis

- Python 3.11+
- Node.js 18+ (pour le frontend)
- PostgreSQL 15+
- Redis 7+
- Tesseract OCR

## Installation Rapide avec Docker (Recommandé)

```bash
# Cloner le repository
git clone https://github.com/votre-org/bankconv-pro.git
cd bankconv-pro

# Lancer tous les services
docker-compose up -d

# Vérifier que tout fonctionne
curl http://localhost:8000/health
```

Accédez à :
- API Docs : http://localhost:8000/api/docs
- Frontend : http://localhost:3000

## Installation Manuelle

### Backend

```bash
cd backend

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou .\venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Installer Tesseract OCR
# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-fra

# macOS
brew install tesseract

# Configurer l'environnement
cp .env.example .env
# Éditer .env avec vos paramètres

# Initialiser la base de données
python -m alembic upgrade head

# Lancer le serveur
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend

# Installer les dépendances
npm install

# Configurer l'environnement
cp .env.example .env.local

# Lancer en développement
npm run dev
```

## Configuration

### Variables d'Environnement Critiques

| Variable | Description | Défaut |
|----------|-------------|--------|
| `DATABASE_URL` | URL de connexion PostgreSQL | postgresql://localhost:5432/bankconv_pro |
| `SECRET_KEY` | Clé secrète pour JWT | **À changer en prod** |
| `S3_BUCKET_NAME` | Bucket pour stockage fichiers | bankconv-documents |
| `GOOGLE_VISION_API_KEY` | Clé API Google Vision (optionnel) | - |

### Intégrations Comptables

Pour activer les intégrations, configurez les variables suivantes :

```bash
# QuickBooks
QUICKBOOKS_CLIENT_ID=votre_client_id
QUICKBOOKS_CLIENT_SECRET=votre_secret

# Xero
XERO_CLIENT_ID=votre_client_id
XERO_CLIENT_SECRET=votre_secret

# Pennylane
PENNYLANE_API_KEY=votre_api_key
```

## Tests

```bash
# Backend
cd backend
pytest tests/ -v

# Frontend
cd frontend
npm test
```

## Déploiement

Voir [docs/deployment.md](./deployment.md) pour les guides de déploiement sur :
- Vercel (Frontend)
- Render/Fly.io (Backend)
- AWS/GCP (Infrastructure complète)
