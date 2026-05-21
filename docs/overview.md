# Vue d'Ensemble - BankConv Pro

## 🎯 Qu'est-ce que BankConv Pro ?

BankConv Pro est un convertisseur intelligent de relevés bancaires PDF vers des formats exploitables (CSV, Excel, OFX) avec :

- **OCR intelligent** pour les PDF scannés
- **Catégorisation automatique** des transactions par IA
- **Intégrations natives** vers QuickBooks, Xero, Pennylane
- **Dashboard analytics** avec prévisions de trésorerie
- **Version white-label** pour experts-comptables

## 💰 Modèle Économique

Inspiration : BankConv (~$595 MRR) avec améliorations significatives.

### Objectifs Business

| KPI | Cible M+3 | Cible M+12 |
|-----|-----------|------------|
| MRR | $2,500 | $15,000 |
| Taux de conversion free→payant | 8% | 15% |
| Churn mensuel | <4% | <3% |
| NPS | >45 | >60 |

### Plans Tarifaires (à implémenter)

```
FREE        PRO          BUSINESS      WHITE-LABEL
$0/mois     $19/mois     $49/mois      Sur devis
├─ 5 PDF/mois           ├─ 50 PDF/mois    └─ Illimité
├─ Export CSV           ├─ + Excel/OFX    └─ API dédiée
└─                        ├─ Intégrations   └─ Marque blanche
                          └─ Analytics      └─ Support prioritaire
```

## 🔧 Stack Technique

### Backend
- **Framework** : FastAPI (Python 3.11+)
- **Base de données** : PostgreSQL 15+
- **Cache** : Redis 7+
- **Storage** : S3-compatible (AWS S3 ou Cloudflare R2)
- **OCR** : Tesseract + Google Vision API (fallback)
- **Parsing PDF** : pdfplumber + PyMuPDF

### Frontend
- **Framework** : Next.js 14 (App Router)
- **Langage** : TypeScript
- **UI** : Tailwind CSS + shadcn/ui
- **State** : Zustand + React Query
- **Charts** : Recharts

### Infrastructure
- **Hosting** : Vercel (frontend) + Render/Fly.io (backend)
- **CI/CD** : GitHub Actions
- **Monitoring** : Sentry + Prometheus/Grafana
- **Sécurité** : Vault (secrets), TLS 1.3, AES-256

## 📊 Fonctionnalités Principales

### 1. Conversion PDF → Données Structurées

```
Upload PDF → Détection format → Extraction texte → OCR si nécessaire
→ Parsing selon template banque → Catégorisation IA → Export CSV/Excel/OFX
```

**Banques supportées (MVP)** :
- Chase, BNP Paribas, Revolut (parsing spécifique)
- Toutes autres banques (parsing générique)

### 2. Intégrations Comptables

| Provider | Statut | Auth | Endpoints |
|----------|--------|------|-----------|
| QuickBooks Online | Phase 2 | OAuth 2.0 | `/v3/company/{id}/bankaccount` |
| Xero | Phase 3 | OAuth 2.0 | `/api.xro/2.0/BankTransactions` |
| Pennylane | Phase 3 | OAuth | `/v1/bank_transactions` |

### 3. Dashboard Analytics

- **Dépenses récurrentes** : Détection automatique (Netflix, Uber, etc.)
- **Prévision trésorerie** : Projection à 30 jours
- **Catégories de dépenses** : Répartition visuelle
- **Export personnalisé** : Filtres par date, catégorie, montant

### 4. White-Label pour Experts-Comptables

- **Branding custom** : Logo, couleurs, domaine personnalisé
- **Portail client** : Upload sans compte pour les clients du cabinet
- **Règles de catégorisation** : Overrides par client
- **Sync groupée** : Push vers le logiciel comptable du cabinet

## 🔐 Sécurité & Conformité

### RGPD

- ✅ Auto-delete des fichiers après 24h (configurable)
- ✅ Droit à l'oubli (suppression complète des données)
- ✅ Portabilité (export JSON/CSV complet)
- ✅ Audit logs complets
- ⚠️ Consent management (à implémenter)

### PSD2 (Optionnel)

Si accès bancaire direct implémenté :
- Enregistrement TPP auprès de l'ACPR
- Certificats eIDAS pour authentification forte
- Consentement granulaire par accès

### Mesures de Sécurité

| Couche | Protection |
|--------|-----------|
| Transit | TLS 1.3 obligatoire |
| Repos | AES-256 (fichiers), pgcrypto (DB) |
| Auth | JWT + refresh tokens, MFA optionnel |
| Secrets | Hashicorp Vault ou AWS Secrets Manager |

## 📈 Roadmap

### Phase 1 : MVP Core (Semaines 1-4) ✅
- [x] Setup projet Next.js + FastAPI + PostgreSQL
- [x] Upload PDF + parsing basique
- [x] Export CSV/Excel simple
- [x] Auth utilisateur
- [ ] Déploiement staging

### Phase 2 : Intelligence & Intégrations (Semaines 5-8)
- [ ] Module OCR avec Tesseract + fallback Google Vision
- [ ] Détection automatique de banque
- [ ] Catégorisation IA des transactions
- [ ] Intégration QuickBooks Online
- [ ] Dashboard analytics : dépenses récurrentes
- [ ] Système de facturation Stripe

### Phase 3 : White-Label & Scale (Semaines 9-12)
- [ ] Configuration white-label
- [ ] Portail client pour experts-comptables
- [ ] Intégrations Xero + Pennylane
- [ ] Prévision de trésorerie
- [ ] API publique
- [ ] Monitoring complet

### Phase 4 : Optimisation & Growth (M+4+)
- [ ] Modèle ML amélioré
- [ ] Détection de fraude
- [ ] Mobile app React Native
- [ ] Intégrations Sage, Cegid, EBP
- [ ] Marketplace de templates

## 🎯 Critères d'Acceptation

Le produit est considéré comme "livrable" quand :

- ✅ Parsing : >95% de précision sur 20 banques test
- ✅ OCR : >90% de précision sur PDF scannés à 300 DPI
- ✅ Intégrations : Push fonctionnel vers QuickBooks, Xero, Pennylane
- ✅ Performance : Conversion <60s pour un PDF de 10 pages (P95)
- ✅ Sécurité : Audit externe passé sans critique majeure
- ✅ RGPD : DPO a validé les flux de données
- ✅ UX : Score Lighthouse >90 sur mobile

---

**Prochaine étape** : Voir [docs/installation.md](./installation.md) pour démarrer.
