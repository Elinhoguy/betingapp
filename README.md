# BankConv Pro – Convertisseur de Relevés Bancaires Intelligent

> **Version** : 1.0  
> **Date** : Mai 2026  
> **Objectif** : Reproduire et améliorer BankConv avec intégrations comptables, OCR intelligent, analytics et white-label

## 📖 Table des Matières

- [Vue d'ensemble](./docs/overview.md)
- [Architecture](./docs/architecture.md)
- [Installation](./docs/installation.md)
- [API Reference](./docs/api-reference.md)
- [Conformité & Sécurité](./docs/compliance.md)

## 🚀 Démarrage Rapide

```bash
# Backend
cd backend
pip install -r requirements.txt
python -m app.main

# Frontend
cd frontend
npm install
npm run dev
```

## 📦 Structure du Projet

```
bankconv-pro/
├── backend/          # FastAPI + Python
│   ├── app/
│   │   ├── api/      # Endpoints REST
│   │   ├── core/     # Config, sécurité
│   │   ├── models/   # Modèles SQLAlchemy
│   │   ├── services/ # Parsing, OCR, intégrations
│   │   └── utils/    # Helpers
│   ├── tests/
│   └── requirements.txt
├── frontend/         # Next.js 14 + TypeScript
│   ├── app/          # App Router
│   ├── components/   # UI components
│   ├── lib/          # Utils, API client
│   └── public/
├── docs/             # Documentation technique
├── scripts/          # Scripts DevOps, migrations
└── tests/            # Tests E2E
```

## 🎯 Fonctionnalités Clés

- ✅ Conversion PDF bancaire → CSV/Excel/OFX
- ✅ OCR intelligent avec catégorisation automatique
- ✅ Intégrations QuickBooks, Xero, Pennylane
- ✅ Dashboard analytics (dépenses récurrentes, prévisions)
- ✅ Version white-label pour experts-comptables
- ✅ Conformité RGPD + PSD2

## 📊 Roadmap

- [x] Phase 1 : MVP Core (Semaines 1-4)
- [ ] Phase 2 : Intelligence & Intégrations (Semaines 5-8)
- [ ] Phase 3 : White-Label & Scale (Semaines 9-12)
- [ ] Phase 4 : Optimisation & Growth (M+4+)

## 📄 License

MIT
