CREATE SCHEMA IF NOT EXISTS system;

CREATE TABLE IF NOT EXISTS system.datasets (
    dataset_id BIGSERIAL PRIMARY KEY,
    dataset_name TEXT NOT NULL,
    source_type TEXT NOT NULL,
    source_name TEXT,
    status TEXT NOT NULL DEFAULT 'READY',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS system.dataset_tables (
    table_id BIGSERIAL PRIMARY KEY,
    dataset_id BIGINT NOT NULL REFERENCES system.datasets(dataset_id) ON DELETE CASCADE,
    table_name TEXT NOT NULL,
    row_count BIGINT NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS system.dataset_columns (
    column_id BIGSERIAL PRIMARY KEY,
    table_id BIGINT NOT NULL REFERENCES system.dataset_tables(table_id) ON DELETE CASCADE,
    column_name TEXT NOT NULL,
    data_type TEXT NOT NULL,
    ordinal_position INTEGER NOT NULL,
    nullable BOOLEAN NOT NULL DEFAULT TRUE,
    description TEXT,
    sample_values JSONB
);

CREATE TABLE IF NOT EXISTS system.dataset_relationships (
    relationship_id BIGSERIAL PRIMARY KEY,
    dataset_id BIGINT NOT NULL REFERENCES system.datasets(dataset_id) ON DELETE CASCADE,
    source_table_id BIGINT NOT NULL REFERENCES system.dataset_tables(table_id) ON DELETE CASCADE,
    source_column_id BIGINT NOT NULL REFERENCES system.dataset_columns(column_id) ON DELETE CASCADE,
    target_table_id BIGINT NOT NULL REFERENCES system.dataset_tables(table_id) ON DELETE CASCADE,
    target_column_id BIGINT NOT NULL REFERENCES system.dataset_columns(column_id) ON DELETE CASCADE,
    relationship_type TEXT NOT NULL,
    confidence DOUBLE PRECISION,
    CONSTRAINT dataset_relationship_columns_unique UNIQUE (source_column_id, target_column_id)
);

CREATE TABLE IF NOT EXISTS system.conversations (
    conversation_id TEXT PRIMARY KEY,
    dataset_id BIGINT NOT NULL REFERENCES system.datasets(dataset_id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
