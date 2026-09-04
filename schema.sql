CREATE TABLE IF NOT EXISTS devices (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    location    TEXT,
    status      TEXT,
    created_at  TEXT
);

CREATE TABLE IF NOT EXISTS attributes (
    id          SERIAL PRIMARY KEY,
    device_id   TEXT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    key         TEXT NOT NULL,
    value       TEXT
);

CREATE TABLE IF NOT EXISTS telemetry (
    id          SERIAL PRIMARY KEY,
    device_id   TEXT NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    type        TEXT,
    value       TEXT,
    timestamp   TEXT
);

CREATE INDEX IF NOT EXISTS idx_attr_device ON attributes(device_id);
CREATE INDEX IF NOT EXISTS idx_tel_device ON telemetry(device_id);
