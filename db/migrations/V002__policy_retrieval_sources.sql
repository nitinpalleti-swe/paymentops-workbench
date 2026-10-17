CREATE TABLE policy_source_releases (
    release_id text PRIMARY KEY,
    checksum text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE policy_embedding_cache (
    content_hash char(64) NOT NULL,
    embedding_model text NOT NULL,
    embedding_dimensions integer NOT NULL CHECK (embedding_dimensions > 0),
    embedding vector NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (content_hash, embedding_model),
    CHECK (vector_dims(embedding) = embedding_dimensions)
);

CREATE TABLE policy_sections (
    policy_id text NOT NULL,
    policy_version integer NOT NULL,
    section_id text NOT NULL,
    effective_date date NOT NULL,
    tenant_scope text NOT NULL,
    source_release_id text NOT NULL REFERENCES policy_source_releases(release_id),
    source_path text NOT NULL,
    content_hash char(64) NOT NULL,
    chunk_text text NOT NULL,
    embedding_model text NOT NULL,
    embedding_dimensions integer NOT NULL CHECK (embedding_dimensions > 0),
    ingested_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (policy_id, policy_version, section_id),
    FOREIGN KEY (content_hash, embedding_model)
        REFERENCES policy_embedding_cache(content_hash, embedding_model),
    CHECK (tenant_scope IN ('ALL', 'TENANT-ALPHA', 'TENANT-BETA'))
);

CREATE INDEX policy_sections_effective_scope_idx
    ON policy_sections (tenant_scope, effective_date DESC, policy_id, policy_version);
