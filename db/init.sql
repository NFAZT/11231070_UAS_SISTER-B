CREATE TABLE IF NOT EXISTS processed_events (
    id SERIAL PRIMARY KEY,
    topic VARCHAR(120) NOT NULL,
    event_id VARCHAR(200) NOT NULL,
    timestamp TEXT NOT NULL,
    source VARCHAR(120) NOT NULL,
    payload_json TEXT NOT NULL,
    ingested_at TEXT NOT NULL,
    CONSTRAINT uq_processed_topic_event UNIQUE (topic, event_id)
);

CREATE TABLE IF NOT EXISTS stats (
    key VARCHAR(64) PRIMARY KEY,
    val BIGINT NOT NULL DEFAULT 0
);

INSERT INTO stats(key, val) VALUES
    ('received', 0),
    ('unique_processed', 0),
    ('duplicate_dropped', 0)
ON CONFLICT (key) DO NOTHING;
