import os
import sqlite3

from flask import Flask, jsonify, request


# AI-assisted reviewed and tested by me.

app = Flask(__name__)

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


# --------------------------------------------------
# 2. DATABASE INITIALIZATION
# --------------------------------------------------

def init_db():
    db = get_db()

    with open("schema.sql", "r", encoding="utf-8") as file:
        db.executescript(file.read())

    with open("seed.sql", "r", encoding="utf-8") as file:
        db.executescript(file.read())

    db.close()


# --------------------------------------------------
# 3. BOOK RESPONSE WITH AVAILABLE COPIES
# --------------------------------------------------

def get_book(book_id):
    db = get_db()

    book = db.execute(
        """
        SELECT
            b.id,
            b.title,
            b.author,
            b.category,
            b.copies,
            b.copies - COUNT(l.id) AS available
        FROM books AS b
        LEFT JOIN loans AS l
            ON b.id = l.book_id
            AND l.returned_on IS NULL
        WHERE b.id = ?
        GROUP BY b.id
        """,
        (book_id,)
    ).fetchone()

    db.close()

    return dict(book) if book else None


# --------------------------------------------------
# 4. HEALTH ENDPOINT
# --------------------------------------------------

# Home route
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Kalvi Reading Room API is running"
    }), 200


# Health route
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200



# --------------------------------------------------
# 5. GET ALL BOOKS WITH FILTERS
# --------------------------------------------------

@app.route("/books", methods=["GET"])
def get_books():

    category = request.args.get("category")
    search = request.args.get("search")

    sql = """
        SELECT
            b.id,
            b.title,
            b.author,
            b.category,
            b.copies,
            b.copies - COUNT(l.id) AS available
        FROM books AS b
        LEFT JOIN loans AS l
            ON b.id = l.book_id
            AND l.returned_on IS NULL
    """

    conditions = []
    parameters = []

    if category:
        conditions.append("LOWER(b.category) = LOWER(?)")
        parameters.append(category)

    if search:
        conditions.append("LOWER(b.title) LIKE LOWER(?)")
        parameters.append(f"%{search}%")

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " GROUP BY b.id ORDER BY b.id"

    db = get_db()

    books = db.execute(sql, parameters).fetchall()

    db.close()

    result = [dict(book) for book in books]

    return jsonify({
        "count": len(result),
        "books": result
    }), 200


# --------------------------------------------------
# 6. GET ONE BOOK
# --------------------------------------------------

@app.route("/books/<int:book_id>", methods=["GET"])
def get_single_book(book_id):

    book = get_book(book_id)

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book), 200


# --------------------------------------------------
# 7. CREATE A BOOK
# --------------------------------------------------

@app.route("/books", methods=["POST"])
def create_book():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    required_fields = ["title", "author", "category", "copies"]

    if any(field not in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO books (title, author, category, copies)
        VALUES (?, ?, ?, ?)
        """,
        (
            data["title"],
            data["author"],
            data["category"],
            data["copies"]
        )
    )

    db.commit()

    book_id = cursor.lastrowid

    db.close()

    book = get_book(book_id)

    return jsonify(book), 201


# --------------------------------------------------
# 8. UPDATE A BOOK
# --------------------------------------------------

@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    required_fields = ["title", "author", "category", "copies"]

    if any(field not in data for field in required_fields):
        return jsonify({"error": "Missing required fields"}), 400

    db = get_db()

    existing = db.execute(
        "SELECT id FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    if existing is None:
        db.close()
        return jsonify({"error": "Book not found"}), 404

    db.execute(
        """
        UPDATE books
        SET title = ?, author = ?, category = ?, copies = ?
        WHERE id = ?
        """,
        (
            data["title"],
            data["author"],
            data["category"],
            data["copies"],
            book_id
        )
    )

    db.commit()
    db.close()

    book = get_book(book_id)

    return jsonify(book), 200


# --------------------------------------------------
# 9. DELETE A BOOK
# --------------------------------------------------

@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    db = get_db()

    existing = db.execute(
        "SELECT id FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    if existing is None:
        db.close()
        return jsonify({"error": "Book not found"}), 404

    loan = db.execute(
        "SELECT id FROM loans WHERE book_id = ? LIMIT 1",
        (book_id,)
    ).fetchone()

    if loan is not None:
        db.close()

        return jsonify({
            "error": "Book cannot be deleted because it has loans"
        }), 409

    db.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,)
    )

    db.commit()
    db.close()

    return "", 204


# --------------------------------------------------
# 10. START APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    if not os.path.exists(DB_PATH):
        init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )