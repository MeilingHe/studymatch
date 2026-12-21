CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS knowledge_chunks (
    chunk_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL,

    program_id INTEGER NOT NULL
        REFERENCES programs(id)
        ON DELETE CASCADE,

    university TEXT NOT NULL,
    program_name TEXT NOT NULL,
    document_type TEXT NOT NULL,
    title TEXT NOT NULL,
    source_url TEXT NOT NULL,
    last_checked DATE NOT NULL,
    language TEXT NOT NULL,

    chunk_index INTEGER NOT NULL
        CHECK (chunk_index >= 0),

    token_count INTEGER NOT NULL
        CHECK (token_count > 0),

    text TEXT NOT NULL,

    embedding_model TEXT NOT NULL,

    embedding VECTOR(1536) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_program_id
ON knowledge_chunks (program_id);

CREATE INDEX IF NOT EXISTS idx_knowledge_chunks_document_id
ON knowledge_chunks (document_id);