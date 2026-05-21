-- Script d'initialisation de la base de données BankConv Pro
-- PostgreSQL 15+

-- Extensions requises
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Tables (créées via SQLAlchemy/Alembic en production)
-- Ce script est pour référence et tests locaux seulement

-- Index pour performance
CREATE INDEX IF NOT EXISTS idx_transactions_user_date 
ON transactions USING btree (user_id, transaction_date);

CREATE INDEX IF NOT EXISTS idx_transactions_category 
ON transactions USING btree (category);

CREATE INDEX IF NOT EXISTS idx_documents_user_status 
ON documents USING btree (user_id, processing_status);

-- Vue pour analytics rapides
CREATE OR REPLACE VIEW user_transaction_summary AS
SELECT 
    d.user_id,
    COUNT(t.id) as total_transactions,
    SUM(CASE WHEN t.debit_credit = 'C' THEN t.amount_cents ELSE 0 END) as total_income_cents,
    SUM(CASE WHEN t.debit_credit = 'D' THEN t.amount_cents ELSE 0 END) as total_expenses_cents,
    COUNT(DISTINCT t.merchant_name) as unique_merchants,
    MAX(t.transaction_date) as last_transaction_date
FROM documents d
JOIN transactions t ON d.id = t.document_id
GROUP BY d.user_id;

-- Fonction pour auto-delete des fichiers expirés (RGPD)
CREATE OR REPLACE FUNCTION cleanup_expired_documents()
RETURNS void AS $$
BEGIN
    DELETE FROM documents
    WHERE expires_at < NOW();
    
    RAISE NOTICE 'Cleaned up expired documents';
END;
$$ LANGUAGE plpgsql;

-- Trigger pour mettre à jour updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
