from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_db, init_db

# ─────────────────────────────────────────────────────────────
# Create our Flask app.
# CORS() allows our React Native app (different IP/port)
# to make requests to this server — without it the browser/app
# blocks the request for security reasons.
# ─────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

# Create tables when the server starts
init_db()


# ═════════════════════════════════════════════════════════════
# TOPICS ENDPOINTS
# ═════════════════════════════════════════════════════════════

# ─── GET /topics ─────────────────────────────────────────────
# Returns ALL study topics as a JSON array.
# GET = retrieve data, don't change anything.
# ─────────────────────────────────────────────────────────────
@app.route("/topics", methods=["GET"])
def get_topics():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM topics ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    # Convert each row to a dictionary, then wrap in a list
    return jsonify([dict(row) for row in rows])


# ─── POST /topics ─────────────────────────────────────────────
# Creates a new study topic.
# POST = send data to the server to create something new.
# The topic name comes from the request BODY as JSON.
# ─────────────────────────────────────────────────────────────
@app.route("/topics", methods=["POST"])
def create_topic():
    data = request.get_json()    # parse the JSON body
    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Topic name is required"}), 400

    conn = get_db()
    conn.execute("INSERT INTO topics (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Topic created successfully"}), 201
    # 201 = Created (more specific than 200 OK)


# ─── PATCH /topics/<id> ───────────────────────────────────────
# Updates ONLY the status of a topic (not the whole record).
# PATCH = partial update. PUT would replace the whole record.
# The <int:id> captures the topic ID from the URL.
# ─────────────────────────────────────────────────────────────
@app.route("/topics/<int:id>", methods=["PATCH"])
def update_topic(id):
    data = request.get_json()
    status = data.get("status")

    allowed = ["not_started", "in_progress", "done"]
    if status not in allowed:
        return jsonify({"error": f"Status must be one of {allowed}"}), 400

    conn = get_db()
    conn.execute(
        "UPDATE topics SET status = ? WHERE id = ?",
        (status, id)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Topic updated"})


# ─── DELETE /topics/<id> ──────────────────────────────────────
# Permanently removes a topic.
# Because of ON DELETE CASCADE in the database, any quiz scores
# linked to this topic are also deleted automatically.
# ─────────────────────────────────────────────────────────────
@app.route("/topics/<int:id>", methods=["DELETE"])
def delete_topic(id):
    conn = get_db()
    conn.execute("DELETE FROM topics WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Topic deleted"})


# ═════════════════════════════════════════════════════════════
# QUIZ SCORES ENDPOINTS
# ═════════════════════════════════════════════════════════════

# ─── POST /scores ─────────────────────────────────────────────
# Save a quiz score for a specific topic.
# ─────────────────────────────────────────────────────────────
@app.route("/scores", methods=["POST"])
def add_score():
    data = request.get_json()
    topic_id = data.get("topic_id")
    score = data.get("score")

    if topic_id is None or score is None:
        return jsonify({"error": "topic_id and score are required"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO quiz_scores (topic_id, score) VALUES (?, ?)",
        (topic_id, score)
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Score saved"}), 201


# ─── GET /stats ───────────────────────────────────────────────
# Returns statistics per topic using a JOIN + GROUP BY.
#
# LEFT JOIN: shows ALL topics, even ones with no quiz scores yet.
# INNER JOIN would hide topics that haven't been quizzed.
#
# GROUP BY topics.id: collapses multiple score rows into one
# row per topic, so we can use AVG() and COUNT().
# ─────────────────────────────────────────────────────────────
@app.route("/stats", methods=["GET"])
def get_stats():
    conn = get_db()
    rows = conn.execute("""
        SELECT
            topics.id,
            topics.name,
            topics.status,
            COUNT(quiz_scores.id)   AS attempts,
            AVG(quiz_scores.score)  AS avg_score
        FROM topics
        LEFT JOIN quiz_scores ON quiz_scores.topic_id = topics.id
        GROUP BY topics.id
        ORDER BY topics.created_at DESC
    """).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


# ─────────────────────────────────────────────────────────────
# Run the server.
# host="0.0.0.0" makes it accessible from other devices
# on the same Wi-Fi (needed for your phone to connect).
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
