import os
import sqlite3
import hmac
from functools import wraps

from flask import Flask, jsonify, request


# AI-assisted: reviewed and tested by me.

app = Flask(__name__)

# 1. APPLICATION CONFIGURATION

API_KEY = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")

ALLOWED_CATEGORIES = {
    "tamil": "Tamil",
    "fiction": "Fiction",
    "biography": "Biography",
    "science": "Science"
}


# 2. DATABASE CONNECTION

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


# 3. DATABASE INITIALIZATION

def init_db():
    db = get_db()

    try:
        with open("schema.sql", "r", encoding="utf-8") as file:
            db.executescript(file.read())

        with open("seed.sql", "r", encoding="utf-8") as file:
            db.executescript(file.read())

        db.commit()

    finally:
        db.close()


# 4. API KEY SECURITY

# AI-assisted: API key verification.
def require_api_key():
    supplied_key = request.headers.get("X-API-Key")

    if not supplied_key or not hmac.compare_digest(
        supplied_key,
        API_KEY
    ):
        return jsonify({
            "error": "Invalid or missing API key"
        }), 401

    return None


def protected_endpoint(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        error = require_api_key()

        if error is not None:
            return error

        return function(*args, **kwargs)

    return wrapper


# 5. INPUT VALIDATION

# AI-assisted: validates book input before database operations.
def validate_book_data(data):

    errors = {}
    cleaned_data = {}

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        errors["title"] = "Title is required"

    elif len(title.strip()) > 200:
        errors["title"] = "Title must not exceed 200 characters"

    else:
        cleaned_data["title"] = title.strip()

    author = data.get("author")

    if not isinstance(author, str) or not author.strip():
        errors["author"] = "Author is required"

    elif len(author.strip()) > 200:
        errors["author"] = "Author must not exceed 200 characters"

    else:
        cleaned_data["author"] = author.strip()

    category = data.get("category")

    if not isinstance(category, str):
        errors["category"] = "Invalid category"

    else:
        normalized_category = category.strip().lower()

        if normalized_category not in ALLOWED_CATEGORIES:
            errors["category"] = "Invalid category"

        else:
            cleaned_data["category"] = ALLOWED_CATEGORIES[
                normalized_category
            ]

    copies = data.get("copies")

    if type(copies) is not int or not 0 <= copies <= 50:
        errors["copies"] = (
            "Copies must be an integer between 0 and 50"
        )

    else:
        cleaned_data["copies"] = copies

    return errors, cleaned_data


# 6. JSON REQUEST VALIDATION

def get_json_body():

    if not request.is_json:
        return None, jsonify({
            "error": "Request body must be JSON"
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return None, jsonify({
            "error": "Request body must be JSON"
        }), 400

    return data, None, None


# 7. BOOK RESPONSE WITH AVAILABLE COPIES

def get_book(book_id):

    db = get_db()

    try:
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

        return dict(book) if book else None

    finally:
        db.close()


# 8. HOME ENDPOINT

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Kalvi Reading Room API is running"
    }), 200


# 9. HEALTH ENDPOINT

@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "status": "ok"
    }), 200


# 10. GET ALL BOOKS WITH FILTERS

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

    try:
        books = db.execute(sql, parameters).fetchall()

        result = [dict(book) for book in books]

        return jsonify({
            "count": len(result),
            "books": result
        }), 200

    finally:
        db.close()


# 11. GET ONE BOOK

@app.route("/books/<int:book_id>", methods=["GET"])
def get_single_book(book_id):

    book = get_book(book_id)

    if book is None:
        return jsonify({
            "error": "Book not found"
        }), 404

    return jsonify(book), 200


# 12. CREATE A BOOK

@app.route("/books", methods=["POST"])
@protected_endpoint
def create_book():

    data, error_response, status_code = get_json_body()

    if error_response:
        return error_response, status_code

    errors, cleaned_data = validate_book_data(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    db = get_db()

    try:
        cursor = db.execute(
            """
            INSERT INTO books (title, author, category, copies)
            VALUES (?, ?, ?, ?)
            """,
            (
                cleaned_data["title"],
                cleaned_data["author"],
                cleaned_data["category"],
                cleaned_data["copies"]
            )
        )

        db.commit()

        book_id = cursor.lastrowid

    finally:
        db.close()

    book = get_book(book_id)

    return jsonify(book), 201


# 13. UPDATE A BOOK

@app.route("/books/<int:book_id>", methods=["PUT"])
@protected_endpoint
def update_book(book_id):

    data, error_response, status_code = get_json_body()

    if error_response:
        return error_response, status_code

    errors, cleaned_data = validate_book_data(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    db = get_db()

    try:
        existing = db.execute(
            "SELECT id FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if existing is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        db.execute(
            """
            UPDATE books
            SET title = ?, author = ?, category = ?, copies = ?
            WHERE id = ?
            """,
            (
                cleaned_data["title"],
                cleaned_data["author"],
                cleaned_data["category"],
                cleaned_data["copies"],
                book_id
            )
        )

        db.commit()

    finally:
        db.close()

    book = get_book(book_id)

    return jsonify(book), 200


# 14. DELETE A BOOK

@app.route("/books/<int:book_id>", methods=["DELETE"])
@protected_endpoint
def delete_book(book_id):

    db = get_db()

    try:
        existing = db.execute(
            "SELECT id FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if existing is None:
            return jsonify({
                "error": "Book not found"
            }), 404

        loan = db.execute(
            "SELECT id FROM loans WHERE book_id = ? LIMIT 1",
            (book_id,)
        ).fetchone()

        if loan is not None:
            return jsonify({
                "error": "Book cannot be deleted because it has loans"
            }), 409

        db.execute(
            "DELETE FROM books WHERE id = ?",
            (book_id,)
        )

        db.commit()

    finally:
        db.close()

    return "", 204


# 15. JSON ERROR HANDLERS

# 15. LOAN ENDPOINTS

from datetime import date
import loans


@app.route("/loans", methods=["POST"])
@protected_endpoint
def create_loan():

    data, error_response, status_code = get_json_body()

    if error_response:
        return error_response, status_code

    book_id = data.get("book_id")
    member_id = data.get("member_id")
    borrowed_on = data.get("borrowed_on", date.today().isoformat())

    if type(book_id) is not int or type(member_id) is not int:
        return jsonify({"error": "Invalid book_id or member_id"}), 400

    try:
        date.fromisoformat(borrowed_on)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid borrowed_on date"}), 400

    db = get_db()

    try:
        member = db.execute(
            "SELECT id FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        book = db.execute(
            "SELECT id, copies FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        active_loans = db.execute(
            """
            SELECT COUNT(*) AS total
            FROM loans
            WHERE member_id = ? AND returned_on IS NULL
            """,
            (member_id,)
        ).fetchone()["total"]

        if not loans.can_borrow(active_loans):
            return jsonify({
                "error": "Member already has 3 books on loan"
            }), 409

        borrowed_copies = db.execute(
            """
            SELECT COUNT(*) AS total
            FROM loans
            WHERE book_id = ? AND returned_on IS NULL
            """,
            (book_id,)
        ).fetchone()["total"]

        if borrowed_copies >= book["copies"]:
            return jsonify({"error": "No copies available"}), 409

        due_on = loans.due_date(borrowed_on)

        cursor = db.execute(
            """
            INSERT INTO loans
            (book_id, member_id, borrowed_on, due_on, fine)
            VALUES (?, ?, ?, ?, 0)
            """,
            (book_id, member_id, borrowed_on, due_on)
        )

        db.commit()
        loan_id = cursor.lastrowid

        result = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,)
        ).fetchone()

        return jsonify(dict(result)), 201

    finally:
        db.close()


@app.route("/loans/<int:loan_id>/return", methods=["POST"])
@protected_endpoint
def return_loan(loan_id):

    data, error_response, status_code = get_json_body()

    if error_response:
        return error_response, status_code

    returned_on = data.get("returned_on", date.today().isoformat())

    try:
        date.fromisoformat(returned_on)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid returned_on date"}), 400

    db = get_db()

    try:
        loan = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,)
        ).fetchone()

        if loan is None:
            return jsonify({"error": "Loan not found"}), 404

        if loan["returned_on"] is not None:
            return jsonify({"error": "Loan already returned"}), 409

        fine = loans.calculate_fine(
            loan["due_on"],
            returned_on
        )

        db.execute(
            """
            UPDATE loans
            SET returned_on = ?, fine = ?
            WHERE id = ?
            """,
            (returned_on, fine, loan_id)
        )

        db.commit()

        updated_loan = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,)
        ).fetchone()

        return jsonify(dict(updated_loan)), 200

    finally:
        db.close()


@app.route("/members/<int:member_id>/summary", methods=["GET"])
def get_member_summary(member_id):

    today = request.args.get("today", date.today().isoformat())

    try:
        date.fromisoformat(today)
    except ValueError:
        return jsonify({"error": "Invalid today date"}), 400

    db = get_db()

    try:
        member = db.execute(
            "SELECT id, name FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        member_loans = db.execute(
            """
            SELECT due_on, returned_on, fine
            FROM loans
            WHERE member_id = ?
            """,
            (member_id,)
        ).fetchall()

        summary = loans.member_summary(
            [dict(row) for row in member_loans],
            today
        )

        return jsonify({
            "member_id": member["id"],
            "name": member["name"],
            **summary
        }), 200

    finally:
        db.close()

@app.errorhandler(400)
def bad_request(error):

    return jsonify({
        "error": "Bad request"
    }), 400


@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "error": "Not found"
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):

    return jsonify({
        "error": "Method not allowed"
    }), 405


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "error": "Internal server error"
    }), 500


# 16. START APPLICATION

if __name__ == "__main__":

    if not os.path.exists(DB_PATH):
        init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )