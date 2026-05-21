# Architecture Technique - BankConv Pro

## Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Next.js)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Upload  │  │Dashboard │  │Analytics │  │ Settings │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ REST API
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   Auth   │  │ Documents│  │Transactions│ │Integrations│  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│  ┌──────────┐  ┌──────────┐                                 │
│  │   OCR    │  │ Analytics│                                 │
│  └──────────┘  └──────────┘                                 │
└─────────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┼───────────────┐
            │               │               │
            ▼               ▼               ▼
     ┌──────────┐   ┌──────────┐   ┌──────────┐
     │PostgreSQL│   │  Redis   │   │  S3/R2   │
     │          │   │  Cache   │   │ Storage  │
     └──────────┘   └──────────┘   └──────────┘
```

## Composants Principaux

### Backend (FastAPI + Python)

#### Structure des Dossiers
```
backend/
├── app/
│   ├── api/           # Endpoints REST
│   │   ├── auth.py       # Authentification
│   │   ├── documents.py  # Gestion documents
│   │   └── schemas.py    # Schémas Pydantic
│   ├── core/          # Configuration
│   │   ├── config.py     # Variables d'env
│   │   ├── database.py   # Connexion DB
│   │   └── security.py   # Auth & crypto
│   ├── models/        # Modèles SQLAlchemy
│   ├── services/      # Logique métier
│   │   ├── pdf_parser.py   # Parsing PDF+OCR
│   │   └── storage.py      # Stockage S3
│   └── utils/         # Helpers
└── tests/
```

#### Flux de Parsing PDF

1. **Upload** → Fichier stocké sur S3
2. **Détection** → Digital vs Scanné
3. **Extraction** :
   - Digital : `pdfplumber` pour texte natif
   - Scanné : OCR via Tesseract/Google Vision
4. **Classification** → Détection banque (ML classifier)
5. **Parsing** → Template-specific extraction
6. **Enrichissement** → Catégorisation NLP
7. **Stockage** → PostgreSQL

### Frontend (Next.js 14)

À implémenter avec :
- **App Router** pour le routing
- **Server Components** pour les données
- **Tailwind CSS** + **shadcn/ui** pour l'UI
- **React Query** pour le caching
- **Zustand** pour le state global

## Base de Données

### Schéma Principal

Voir `backend/app/models/user.py` pour les modèles complets.

**Tables principales :**
- `users` : Utilisateurs et authentification
- `organizations` : Multi-tenant & white-label
- `documents` : Fichiers uploadés
- `transactions` : Données extraites
- `accounting_integrations` : Connexions externes
- `user_analytics` : Agrégats pour dashboard
- `audit_logs` : Traçabilité RGPD

## Sécurité

### Mesures Implémentées

| Couche | Protection |
|--------|-----------|
| Transport | TLS 1.3 obligatoire |
| Auth | JWT + refresh tokens, MFA optionnel |
| Passwords | Bcrypt avec salt |
| Tokens API | Chiffrement Fernet (AES) |
| Files | URLs signées, expiry auto |
| DB | Prepared statements (SQLAlchemy) |

### Conformité RGPD

- ✅ Auto-delete après 24h (configurable)
- ✅ Droit à l'oubli (endpoint DELETE /users/{id})
- ✅ Portabilité (export JSON/CSV)
- ✅ Audit logs complets
- ✅ Consent management à implémenter

## Performance

### Optimisations

1. **Cache Redis** :
   - Tokens JWT blacklistés
   - Résultats de parsing (par hash)
   - Sessions utilisateur

2. **Background Tasks** :
   - Parsing PDF asynchrone
   - Exports CSV/Excel
   - Sync comptable

3. **Database** :
   - Index sur `user_id`, `transaction_date`
   - Connection pooling (10 connexions)
   - TimescaleDB pour time-series (optionnel)

## Monitoring

### Stack Recommandée

- **Sentry** : Error tracking
- **Prometheus + Grafana** : Metrics
- **Logtail** : Logs centralisés
- **Health checks** : `/health` endpoint

### Métriques Clés

- Temps de parsing moyen (cible: <60s)
- Taux de succès OCR (cible: >90%)
- Précision catégorisation (cible: >85%)
- Uptime API (cible: 99.9%)

## Scalabilité

### Architecture Horizontal

```
Load Balancer
     │
     ├─→ Backend 1 ─┐
     ├─→ Backend 2 ─┼─→ PostgreSQL (replica)
     ├─→ Backend 3 ─┤
     └─→ Backend N ─┘
     
Redis Cluster (session & cache)
S3 (storage illimité)
```

### Limits Actuelles

| Resource | Limite | Extensible |
|----------|--------|------------|
| File size | 50 MB | Oui |
| Requests/min | 100 | Oui |
| PDF pages | 100 | Oui |
| Storage | Illimité (S3) | N/A |
