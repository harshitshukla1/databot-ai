-- Pipeline runs track karne ke liye
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id SERIAL PRIMARY KEY,
    pipeline_name VARCHAR(100),
    status VARCHAR(20),
    records_processed INT DEFAULT 0,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Schema changes track karne ke liye
CREATE TABLE IF NOT EXISTS schema_changes (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100),
    change_type VARCHAR(50),
    column_name VARCHAR(100),
    old_type VARCHAR(50),
    new_type VARCHAR(50),
    approved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- AI conversation history
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    user_message TEXT,
    ai_response TEXT,
    agent_used VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

-- RAG documents store
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(200),
    content TEXT,
    embedding TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Sample data
CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    city VARCHAR(50),
    revenue FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);
