CREATE TABLE daily_logs (
id INTEGER PRIMARY KEY AUTOINCREMENT,
user_id INTEGER NOT NULL,
date TEXT NOT NULL DEFAULT (date('now', '+8 hours')),
steps INTEGER,
step_score INTEGER,
calories REAL,
protein_g REAL,
carbs_g REAL,
fat_g REAL,
bedtime TEXT,
wake_time TEXT,
sleep_score INTEGER,
UNIQUE (user_id, date),
FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE TABLE sqlite_sequence(name,seq);
CREATE TABLE goal_macro_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', '+8 hours')),
    maintenance REAL NOT NULL,
    calories REAL NOT NULL,
    protein REAL NOT NULL,
    fats REAL NOT NULL,
    carbs REAL NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    sex TEXT,
    weight REAL,
    height REAL,
    age INTEGER,
    activity_level TEXT,
    aim TEXT
);
