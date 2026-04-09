CREATE TABLE IF NOT EXISTS leituras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    temperatura REAL NOT NULL,
    umidade REAL NOT NULL,
    pressao REAL,
    localizacao TEXT DEFAULT 'Laboratorio de Automacao',
    fonte TEXT DEFAULT 'simulacao',
    timestamp DATETIME DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_leituras_timestamp
ON leituras(timestamp DESC);
