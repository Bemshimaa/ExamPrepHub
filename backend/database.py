import sqlite3

# ─────────────────────────────────────────────────────────────
# get_db() — opens a connection to our SQLite database file.
# sqlite3.Row makes results behave like dictionaries,
# so we can do row["name"] instead of row[1].
# ─────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect("examprep.db")
    conn.row_factory = sqlite3.Row
    return conn


# ─────────────────────────────────────────────────────────────
# init_db() — creates our two tables if they don't exist yet.
#
# TABLE 1: topics
#   - id: auto-incrementing integer, our primary key
#   - name: the topic name (e.g. "JavaScript Array Methods")
#   - status: tracks progress — not_started / in_progress / done
#   - created_at: automatically set to the current time
#
# TABLE 2: quiz_scores
#   - linked to topics via topic_id (this is the FOREIGN KEY)
#   - score: the quiz score out of 100
#   - taken_at: when the quiz was taken
#
# FOREIGN KEY means: every score BELONGS TO a topic.
# This is the relationship that makes JOIN queries possible.
# ─────────────────────────────────────────────────────────────
def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT DEFAULT 'not_started',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            taken_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialised successfully.")
